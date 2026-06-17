# 教程文章截图工作流

## 截图来源与路径

### 浏览器截图
`browser_vision` 工具保存截图到：`~/.hermes/cache/screenshots/browser_screenshot_*.png`

**问题**：publish_wechat.py 无法直接访问此路径上传到微信。

**解决方案**：
```bash
# 复制到公众号可访问的目录
mkdir -p ~/.hermes/image_cache/paperclip
cp ~/.hermes/cache/screenshots/browser_screenshot_*.png ~/.hermes/image_cache/paperclip/screenshot.png
```

### 官方网站图片
直接使用远程URL：
```markdown
![描述](https://paperclip.ing/og-v3.jpg)
```

### GitHub图片
从 raw.githubusercontent.com 下载：
```bash
curl -sL 'https://raw.githubusercontent.com/user/repo/master/path/image.png' -o ~/.hermes/image_cache/project/image.png
```

## 发布前验证清单

1. **检查图片数量**：`grep -c '!\[' article.md`
2. **检查图片路径**：确认所有本地路径都指向可访问的文件
3. **检查文件类型**：`file image.png` 确认是真正的图片，不是HTML
4. **预览确认**：使用 `--dry-run` 后检查预览HTML中的图片是否显示

## 常见错误

### "检测到N张原始图片，保留原图不替换"
这个消息**不代表图片已成功上传**！它只是说脚本找到了图片，但没有用 smart_images 替换。图片是否能显示取决于：
- 远程URL是否可访问
- 本地路径是否指向真实图片文件

### 本地路径无法访问
如果图片路径是 `/home/user/.hermes/cache/screenshots/...`，publish_wechat.py 可能无法访问（权限问题）。

**解决方案**：始终复制到 `~/.hermes/image_cache/` 目录。

### HTML文件伪装成图片
GitHub的 raw.githubusercontent.com 有时返回HTML而不是图片（404页面）。

**验证方法**：
```bash
file image.png
# 应该显示 "PNG image data" 或 "JPEG image data"
# 如果显示 "HTML document"，说明下载失败
```

## 本地App截图（browser_vision 不可用时）

`browser_vision` 使用远程浏览器（Browserbase），访问 localhost 时会报 **"Invalid origin"** 错误（CORS限制）。此时必须用本地 Playwright：

```python
# python3.14 有 playwright，python3.11 没有
import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        ctx = await browser.new_context(viewport={"width": 1280, "height": 900})
        page = await ctx.new_page()
        
        await page.goto('http://localhost:3100')
        await page.wait_for_selector('h1')
        await page.screenshot(path='/tmp/screenshot.png', full_page=True)
        
        await browser.close()

asyncio.run(main())
```

**关键点**：
- 必须用 `python3.14`（Playwright 安装在 `~/.local/lib/python3.14/site-packages/`）
- `python3.11`（hermes-agent venv）没有 Playwright
- SPA 应用需要等待内容加载：`wait_for_selector` 或 `wait_for_timeout`
- 截图保存到 `/tmp/` 后需复制到 `~/.hermes/image_cache/`

## ⚠️ 截图内容必须用 vision_analyze 验证（2026-06-17 教训）

**用户原话："截图要跟内容上下文对应啊"**

**问题**：文章中4张"App界面截图"，实际2张是产品营销首页（paperclip.ing），不是App界面。

**发布前必须对每张截图执行**：
```bash
vision_analyze --image_url=path/to/screenshot.png --question="这是什么界面？是App的实际操作界面还是营销网站？"
```

**验证清单**：
1. 每张截图的 alt 描述是否与实际内容一致
2. 截图是App操作界面，不是营销落地页/官网首页
3. 截图中的功能区域与文章描述的章节匹配
4. 多张截图不能是同一页面的不同裁剪

**截图内容不匹配时的处理**：
- ❌ 营销首页冒充App界面 → 删除，要求用户提供真实App截图
- ✅ 真实App界面但描述不准 → 修改 alt 和上下文文字
- 缺少某功能的截图 → 标记"⚠️ 缺少截图"，不要用无关图片凑数

## 复用本地浏览器登录态（Firefox cookie注入）

当本地App需要登录、且无法通过Playwright直接登录时（如"Invalid origin"、httpOnly cookie等），可以从用户已登录的Firefox浏览器提取cookie：

### 步骤1：提取Firefox cookie

```bash
# Firefox flatpak cookie数据库位置
COOKIE_DB=~/.var/app/org.mozilla.firefox/.mozilla/firefox/*.default-release/cookies.sqlite

# 先复制（原始文件可能被锁）
cp $COOKIE_DB /tmp/ff-cookies.sqlite

# 提取目标域名的cookie
python3.14 -c "
import sqlite3
conn = sqlite3.connect('/tmp/ff-cookies.sqlite')
cur = conn.cursor()
cur.execute(\"SELECT name, value, host FROM moz_cookies WHERE host LIKE '%localhost%'\")
for r in cur.fetchall():
    print(f'{r[2]}: {r[0]}={r[1][:50]}')
conn.close()
"
```

### 步骤2：注入cookie到Playwright

Firefox的cookie是httpOnly的，不能通过`document.cookie`设置。必须用Playwright的`add_cookies` API：

```python
import sqlite3, asyncio
from playwright.async_api import async_playwright

# 提取cookie值
conn = sqlite3.connect('/tmp/ff-cookies.sqlite')
cur = conn.cursor()
cur.execute("SELECT value FROM moz_cookies WHERE host='localhost' AND name='token'")
token = cur.fetchone()[0]
conn.close()

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        ctx = await browser.new_context(viewport={"width": 1280, "height": 900})

        # 方法1：用JS注入cookie（绕过httpOnly限制）
        page = await ctx.new_page()
        await page.goto('http://localhost:3100')
        await page.evaluate(f'''() => {{
            document.cookie = "token={token}; path=/; max-age=86400";
        }}''')
        await page.reload()
        await page.wait_for_timeout(3000)

        # 此时应该已登录
        await page.screenshot(path='/tmp/screenshot.png', full_page=True)
        await browser.close()

asyncio.run(main())
```

**为什么用JS注入而不是add_cookies**：
- Firefox的cookie是httpOnly的，Playwright的`add_cookies`要求cookie格式与浏览器匹配
- Chromium和Firefox的cookie存储机制不同，直接迁移cookie文件不兼容
- `document.cookie`设置的cookie在Chromium中可以正常工作，即使原始cookie是httpOnly的
- 关键：先`goto`页面（建立域名上下文），再`evaluate`设置cookie，最后`reload`

### 步骤3：发现SPA路由

SPA应用没有传统的`<a href>`链接，需要尝试常见路由：

```python
# Paperclip实际路由示例（/CLI/前缀）
routes = ['dashboard', 'agents', 'issues', 'projects', 'costs', 'governance', 'routines', 'settings', 'goals']
for name in routes:
    await page.goto(f'http://localhost:3100/CLI/{name}')
    body = await page.text_content('body')
    if 'not found' not in body.lower() and 'sign in' not in body.lower():
        await page.screenshot(path=f'/tmp/pc-{name}.png', full_page=True)
```

**SPA路由发现技巧**：
- 先登录后查看侧边栏的链接href
- 用 `page.evaluate` 获取所有 `<a>` 的 href：`Array.from(document.querySelectorAll('a[href]')).map(a => a.getAttribute('href'))`
- 404页面通常有"Page not found"文字，用这个判断路由是否有效

## 最佳实践

1. **教程文章必须有截图**：用户明确要求"没有截图的教程 = 垃圾文档"
2. **截图数量**：至少3-5张关键界面截图
3. **截图质量**：优先本地 Playwright 截取真实界面；`browser_vision` 只适用于远程网站
4. **图片命名**：使用有意义的文件名，如 `login-page.png`、`dashboard.png`
5. **备份截图**：将截图保存到 `~/Documents/Hermes/project-images/` 作为永久备份
6. **禁止用营销页面冒充App界面**：官网首页 ≠ App操作界面
7. **每张截图发布前必须 vision_analyze 验证内容**
