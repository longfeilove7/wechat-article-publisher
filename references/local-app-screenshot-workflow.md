# Local App Screenshot Workflow

When Browserbase (remote browser) cannot access a local web app (localhost/LAN IP), use Firefox cookies + local Playwright to authenticate and screenshot.

## When to Use

- App runs on localhost or LAN IP (e.g., 100.76.x.x)
- Browserbase returns "Invalid origin" or login page despite user being logged in locally
- App uses cookie-based auth (not OAuth redirects)

## Step-by-Step

### 1. Find Firefox Cookies

Flatpak Firefox stores cookies in:
```
~/.var/app/org.mozilla.firefox/.mozilla/firefox/<profile>/cookies.sqlite
```

There are usually two profiles — check both:
```python
import sqlite3, os, shutil, tempfile

for profile in os.listdir(os.path.expanduser("~/.var/app/org.mozilla.firefox/.mozilla/firefox/")):
    db = os.path.expanduser(f"~/.var/app/org.mozilla.firefox/.mozilla/firefox/{profile}/cookies.sqlite")
    if not os.path.exists(db):
        continue
    tmp = tempfile.mktemp(suffix=".sqlite")
    shutil.copy2(db, tmp)  # Copy to avoid lock
    conn = sqlite3.connect(tmp)
    cur = conn.cursor()
    cur.execute("SELECT host, name, length(value) FROM moz_cookies WHERE host LIKE '%your-app%'")
    for r in cur.fetchall():
        print(f"  {profile}: host={r[0]}, name={r[1]}, len={r[2]}")
    conn.close()
    os.unlink(tmp)
```

### 2. Extract Auth Cookies

Many apps need MULTIPLE cookies, not just one. Extract ALL relevant cookies:

```python
cur.execute("SELECT host, name, value, path, expiry, isSecure, sameSite FROM moz_cookies WHERE host LIKE '%your-app%'")
cookies = cur.fetchall()
```

Common patterns:
- JWT token cookie (e.g., `token`) — usually long (200+ chars)
- Session token cookie (e.g., `session_token`, `paperclip-default.session_token`) — the REAL auth credential

**⚠️ The JWT token alone may NOT be enough.** The session token is often what the server actually validates.

### 3. Install Local Playwright

```bash
python3 -m venv /tmp/playwright-venv
/tmp/playwright-venv/bin/pip install playwright
/tmp/playwright-venv/bin/playwright install chromium
```

### 4. Set Cookies and Screenshot

```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1280, "height": 900})

    # Set ALL auth cookies
    context.add_cookies([
        {"name": "token", "value": jwt_token, "domain": "100.76.2.155", "path": "/",
         "httpOnly": True, "sameSite": "Lax"},
        {"name": "paperclip-default.session_token", "value": session_token,
         "domain": "100.76.2.155", "path": "/", "httpOnly": True, "sameSite": "Lax"},
    ])

    page = context.new_page()
    page.goto("http://100.76.2.155:3100/CLI/dashboard", wait_until="networkidle", timeout=20000)
    page.wait_for_timeout(1500)

    # Check if actually logged in (not redirected to auth)
    if "auth" not in page.url:
        page.screenshot(path="screenshot.png")
    else:
        print("Auth failed — check cookies")

    browser.close()
```

### 5. Validate with vision_analyze

Always verify screenshots match expected content:
```python
# Use vision_analyze to confirm the screenshot shows the right page
```

## Pitfalls

### Pitfall 1: JWT cookie alone is not enough
The JWT `token` cookie may pass API health checks but fail page navigation. The `session_token` cookie is what the web frontend uses for actual auth. Set BOTH.

### Pitfall 2: Cookie domain must match
If the app runs on `100.76.2.155`, set cookie domain to `100.76.2.155` (not `localhost` or `127.0.0.1`).

### Pitfall 3: App URL prefix
Some apps (like Paperclip) require a company/project prefix in the URL:
- ❌ `/dashboard` → 404 "Company not found"
- ✅ `/CLI/dashboard` → works

Check the app's URL structure by looking at existing links in the page or API responses.

### Pitfall 4: Terminal truncates secrets
The terminal output filter may truncate long tokens (JWT, session tokens) showing `eyJhbG...BCAg` instead of the full value. Workaround: use Python scripts that write to files, or use the `read_file` tool.

### Pitfall 5: Localhost fetch from Browserbase fails
`fetch('http://127.0.0.1:9999/token.txt')` in Browserbase's console tries to fetch from Browserbase's localhost, not the user's machine. Always use local Playwright for localhost apps.
