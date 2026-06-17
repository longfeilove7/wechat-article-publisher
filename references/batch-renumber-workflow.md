# Batch Article Renumber Workflow

When the entire series numbering is wrong (off by N days, wrong article numbers), use this workflow to fix everything atomically.

## Root Causes Found (2026-05-23)
1. **LLM self-calculates numbers** without reading existing files → wrong article sequence numbers
2. **Day counter in state file** can drift from actual calendar date if cron misses runs → wrong day numbers in titles

## 5-Step Fix Workflow

### Step 1: Verify what's wrong
```python
import re, os, json
from datetime import datetime

articles_dir = os.path.expanduser("~/Documents/Hermes/ai-learning/articles/")
COURSE_START = datetime(2026, 5, 18)  # Day01 date

# Check article numbers
for name in sorted(os.listdir(articles_dir)):
    if not name.startswith("day") or not name.endswith(".md"):
        continue
    with open(os.path.join(articles_dir, name)) as f:
        content = f.read()
    m = re.search(r'第(\d+)篇', content)
    num = int(m.group(1)) if m else 0
    dm = re.search(r'day(\d+)_(morning|evening)', name)
    day, period = int(dm.group(1)), dm.group(2)
    expected = (day - 1) * 2 + (1 if period == "morning" else 2)
    print(f"  {name:22s} 第{num:>2d}篇 {'✓' if num == expected else f'✗ 应为#{expected}'}")
```

### Step 2: Rename files and fix content
```python
# For each file that needs renaming:
# 1. Read content
# 2. Replace DayXX references (old→new)
# 3. Replace article numbers (第N篇)
# 4. Write to new filename
# 5. Delete old file
transforms = [
    ("day7_morning.md", "day6_morning.md", 7, 6, 13, 11),
    # ... (old_name, new_name, old_day, new_day, old_art_num, new_art_num)
]
```

### Step 3: Fix internal cross-references
Articles often reference future days in "下篇预告" sections. After renumbering, these references are stale:
```python
# day5_morning.md originally said "明天早课 Day07" → should be "明天早课 Day06"
fixes = [
    ("day5_morning.md", [("Day07", "Day06")]),
    ("day5_evening.md", [("Day07", "Day06")]),
]
```

### Step 4: Delete old WeChat drafts + create new ones
```python
# Via WeChat API
import json, urllib.request

# Get access token
token_url = f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={appid}&secret={secret}"
access_token = json.loads(urllib.request.urlopen(token_url).read())["access_token"]

# Delete old draft
delete_url = f"https://api.weixin.qq.com/cgi-bin/draft/delete?access_token={access_token}"
body = json.dumps({"media_id": old_media_id}).encode("utf-8")
req = urllib.request.Request(delete_url, data=body, headers={"Content-Type": "application/json"})
urllib.request.urlopen(req)
```

Then republish with `publish_wechat.py`.

### Step 5: Update WordPress posts
```bash
# For each affected post:
python3.14 ~/.hermes/skills/social-media/wordpress-publisher/scripts/md_to_wp_html.py input.md /tmp/output.html
ssh ubuntu@49.232.220.234 "cat > /tmp/output.html" < /tmp/output.html
ssh ubuntu@49.232.220.234 "wp post update <POST_ID> /tmp/output.html --path=/var/www/html/wordpress"
```

### Step 6: Update state file
Update `current_day`, `total_lessons_published`, all history entries (day, title, file, wechat_media_id), and `last_published`.

## Pitfalls
- Always rename files AFTER reading content (not before) to avoid reading non-existent files
- Delete old WeChat drafts BEFORE creating new ones to avoid confusion
- The "下篇预告" and "上篇回顾" sections contain DayXX references that must also be updated
- WordPress post IDs don't change, only the content is updated
- State file history must be re-sorted by timestamp after changes
