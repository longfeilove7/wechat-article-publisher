# 教训与踩坑记录

> 从实际发布中的问题和用户纠正中提取的教训，按类别整理。

---

## 一、颜色对比度

### 字体颜色必须与背景色有足够对比度（用户明确要求）
**原则**：修改任何文字颜色时，先确认该文字所在的容器背景色。
- 正文文字 ≥ 4.5:1（WCAG AA）
- 大字/标签 ≥ 3.0:1
- 辅助函数：`_ensure_contrast(fg, bg, min_ratio)` 自动加深直到达标

### CHAPTER 标签白色不可见（2026-05-28）
**问题**：CHAPTER 标签用 `color:rgba(255,255,255,0.7)`（半透明白），在白底上完全看不见。
**根因**：之前在深色背景上设计，改成浅色背景后忘记同步改文字颜色。
**修复**：改用 `_ensure_contrast(_darken(primary, 0.1), "#ffffff", 3.0)`。

### 推荐阅读黑色矩形框（2026-05-28）
**问题**：`_style_key_value_pairs()` 对任何含 `<strong>` 的列表套 `#1e1e1e` 深色背景，"推荐阅读"的书名恰好加粗被误伤。
**修复**：函数改为 no-op。

### 文末互动引导深色（2026-05-28）
**问题**：standard 模板文末引导用 `#2c2c2c` 深色背景，与其他浅色元素不协调。
**修复**：改为 `#f5f8ff` 浅色背景 + 深色文字。

---

## 二、天气动态配色集成

### palette 默认对所有模板生效（2026-05-28）
**之前**：palette 只在 `template == "dark"` 时获取和使用。
**现在**：所有模板默认获取天气 palette，`--no-weather` 可禁用。
**影响的组件**：h2 标题、引导语、引用块左边框、文末图标、infocard。

### palette 颜色不能直接用 text_accent（2026-05-28）
**问题**：palette 的 `text_accent` 是为深色背景设计的（如 `#e67e00`），在白底上对比度可能不足。
**解决**：用 `_ensure_contrast()` 自动保障，不够深就自动加深。

### 代码块是唯一保持深色的元素（2026-05-28 用户确认）
文末引导、流程总结、推荐阅读等都改为浅色，只有代码块（`#1e1e1e`）保持深色编辑器风格。

---

## 三、标题与字符限制

### 公众号标题 emoji 被禁（2026-05-18）
**禁用范围**：`\u2600-\u27BF`、`\u2B00-2BFF`、`\uD83C\uD83D` 开头。
**可用符号**：`✅ ❤ ⭐ 🔥 ★ ● ◆ ■ ▲ ► ▸ → ※ ① ——`
**安全方案**：纯文字前缀 + 中文破折号（`DayXX——早课 主题名`）

### 标题长度
- 17 字以内（手机端不截断）

---

## 四、排版与样式

### CSS border-image + border-radius 冲突（2026-05-28）
用 background 双层技巧（padding-box + border-box + border:transparent）绕过。

### 删除独立 `<hr>` 分割线（2026-05-28）
删除所有独立分割线，保留 CHAPTER 标题旁边的分割线。

### 样式版本回退陷阱（2026-05-28）
每次修改样式后必须截图对比验证，不能只看代码逻辑。CSS 在微信端与本地可能不同。

### PDCA 设计迭代原则
修改一个元素后立即验证，确认无误再改下一个。不要一次性改多个。

### h2 标题样式（standard）
浅蓝底 `#f5f8ff` + 左边框（天气 primary 色），不是暗色。

### border-left 顺序
CSS 中 `border-left` 必须写在 `border` 后面，否则被覆盖。

---

## 五、图片与配图

### 图片统一圆角矩形框（2026-05-28）
所有正文图片样式：`border-radius:12px;border:1px solid #e2e8f0;box-shadow:0 2px 8px rgba(0,0,0,0.08)`

### 流程图统一 light 主题（2026-05-28）
不再根据模板切换深浅色，统一使用浅色主题。

### 图片格式限制（2026-05-27）
微信不支持 webp 格式。支持：jpg, jpeg, png, gif。

### Pexels 搜索被封（2026-05-08）
可靠方式：直接使用 `images.unsplash.com/photo-XXXXX?w=800` CDN 直链。

### 图片去重陷阱（2026-05-08）
每个关键词必须有独立的 photo ID，文章必须有 `##` 章节标题。

---

## 六、发布流程

### Error 45166 "invalid content"（2026-05-25）
HTML 标签错误或内容过大（>44KB）。

### WordPress 发布必须先转 HTML（2026-05-21）
用 `md_to_wp_html.py` 转换后再发。`wp-post` 用位置参数。

### SSH 必须用域名 climbing.top（2026-05-25）
裸 IP 被 Tirith 安全扫描阻止。

### `--template standard` 必须显式指定（2026-05-25）
默认是 `viral` 模板。

### 没有 `--draft` 参数（2026-05-28）
默认行为就是创建草稿。加 `--publish` 才提交发布。不存在 `--draft` 参数。

### generate_cover_image UnboundLocalError（2026-05-28）
**问题**：`from cover_gen import generate_cover_image` 在 try 块失败后遮蔽了同名本地函数。
**修复**：改用 `import cover_gen as _cover_gen_mod`，调用 `_cover_gen_mod.generate_cover_image()`。

---

## 七、内容质量

### 作者简介规范（2026-05-24）
有辨识度和专业感，用"全栈实战派"、"日拱一卒"等个性表述。

### 对比/综述类文章必须包含所有讨论过的产品（2026-05-24）

### 平台迁移不能机械替换（2026-05-20）
必须完全重写操作步骤。

### 技术选型原则（2026-05-20）
首选开源，国内替代仅作备选。

### AI 文章质量检查（MANDATORY）
LLM 生成的教程常有严重错误，详见 `ai-article-quality-checklist.md`。

### 晚课策略：避免与早课重复（2026-05-25）
早课=概念型，晚课=实战型。

---

## 八、新闻转发

### 直接行动，不是选择题（2026-05-27）
起 1 个标题 + 直接发送，不要问用户选。

### 必须保留原始截图（2026-05-27）

### 发布前确认正确新闻（2026-05-27）

---

## 九、微信平台限制

### 合集不支持 API（2026-05-18）
只能在公众号后台手动创建。

### 不支持外部图片 URL
脚本自动通过 `media/uploadimg` API 上传替换。

---

## 十、环境与工具

### ⚠️ config.json 重构时被清空（2026-05-28 教训）
**问题**：重构 SKILL.md 时，config.json（含 app_id/app_secret）被意外清空，导致所有发布失败。
**根因**：skill_manage 写文件操作可能波及同目录其他文件，或手动操作时误覆盖。
**防护**：重构 SKILL.md 前，**先备份 config.json**。重构后立即验证配置完整性。
**恢复路径**：
1. OpenClaw workspace 备份：`~/.openclaw/workspace/skills/wechat-article-publisher/config.json`
2. 手动重建：config.json 格式：`{"wechat": {"app_id": "wx...", "app_secret": "...", "author": "攀岩者"}}`
3. 查看 app_secret：微信公众平台 → 设置与开发 → 基本配置 → 开发者密码（需管理员扫码）
**详见**：`references/config-recovery.md`

### ⚠️ 发布前检查是否已有同文章草稿（2026-05-28 教训）
**问题**：同一会话中发了两次相同文章的草稿（天气 banner 集成后发了一次，用户说"发布一个草稿"又发了一次）。
**根因**：没有检查当前会话是否已发布过同标题文章。
**防护**：发布前先检查会话上下文，确认用户是要重新发布还是首次发布。如有疑问，先问用户。

### Python 环境
- **推荐**：`python3`（hermes-agent venv，Python 3.11）— 需先 `ensurepip --upgrade` 再 `pip install beautifulsoup4`
- `python3.14`（系统级）— PEP 668 阻止 `--break-system-packages`，不适合直接装包
- `execute_code` sandbox 也没有 publish 依赖，需用 `terminal` + `python3`
- ⚠️ **hermes-agent venv 没有 Pillow**：`pip3 install Pillow` 可装但超时频繁。封面图生成需要 Pillow，无 Pillow 时报 `无法获取封面素材`。解决：用 `--cover-image` 指定已有图片

### Playwright
`pip install playwright && playwright install chromium`，用于天气封面图生成。

---

## 十一、天气 Banner 系统（2026-05-28 新增）

### 6 种天气 banner 生成
`generate_weather_banner(weather, palette)` 在 `weather.py` 中，生成纯 CSS 的天气主题 banner。
- 微信不支持 `::before`/`::after` 伪元素和 `@keyframes` 动画
- 用实际 `<span>` 元素 + Unicode 字符实现雨滴/雪花效果
- 用 `radial-gradient` 实现太阳光晕
- 用 `border-radius:20px` 的 `<div>` 实现云层形状
- standard 模板用 banner，dark 模板用 weather_card

### `from X import Y` 遮蔽同名本地函数（2026-05-28）
`from cover_gen import generate_cover_image` 在 try 块失败后，Python 认为该变量是局部的但未赋值，导致后续调用 `generate_cover_image()` 报 `UnboundLocalError`。
**修复**：改用 `import cover_gen as _cover_gen_mod` + `_cover_gen_mod.generate_cover_image()`。

### 天气代码与中文描述可能不一致
wttr.in API 返回的 `weatherCode` 和 `lang_zh.value` 可能不匹配（如 code 映射到 cloudy 但描述是"晴"）。banner 以 code 映射为准。

### `add_wechat_lead_and_tail` 的 `skip_lead` 参数（2026-05-28）
天气 banner 底部已含"👆 点击上方蓝字关注我"引导文字，独立引导卡片多余。
**用法**：有天气 banner 时传 `skip_lead=True`，跳过独立引导卡片。banner 通过 `min-height:140px` 标识，删除逻辑会跳过它。

### Banner 插入顺序（2026-05-28）
**坑**：先 `insert(0, banner)` 再 `insert(0, infocard)` → infocard 跑到 banner 上面。
**正确**：先插入 infocard，再插入 banner（也用 `insert(0, ...)`），banner 才在最顶部。

### CHAPTER 标题去掉所有编号（2026-05-28 用户要求）
- `chapter_label.string = "CHAPTER"` 而非 `f"CHAPTER {chapter_num:02d}"`
- 副标题 `"PRACTICE"` 而非 `"PRACTICE 01"`
- 大数字视觉元素（01、02、03...）保留在标题左侧，48px半透明色
- 用户明确要求：CHAPTER 后面不要再加章节号，副标题后面也不要加编号

### CHAPTER 大数字手机端换行（2026-05-28 修复）
**问题**：用户反馈"03"等章节号在手机端换行。
**根因**：旧版HTML中"CHAPTER 03"在单个`<span style="display:block">`内，`letter-spacing:3px`导致窄屏下文字变宽换行。新版已将"CHAPTER"和大数字分离到不同元素。
**修复**：
1. "CHAPTER"标签单独一行，加 `white-space:nowrap`
2. 大数字在独立span中，加 `min-width:50px`
3. title_row 加 `flex-wrap:nowrap` 防止数字和标题换行
**教训**：修改代码后必须重新生成HTML才能看到效果，旧的preview文件不会自动更新。

### 作者简介圆角矩形框（2026-05-28 新增功能）
`_style_author_bio(soup, template, primary)` 函数：
- 自动检测含"作者"/"攀岩者"/"技术总监"的段落
- 取最后一个作者段落 + 下一个兄弟段落（简介通常分两段）
- 跳过"下篇预告"/"明天"等非简介段落
- 包裹在 `border-radius:12px` 浅色圆角框中
- 去掉 `<em>` 斜体标签，用正常字体
- 在 `optimize_for_wechat_html()` 末尾调用

### 脚本文件三副本不同步（2026-05-28 教训）
**问题**：SKILL.md 重构后，`~/Documents/Hermes/` 下的辅助模块（weather.py, infocard.py, section_cards.py）变成旧版本，缺少 `generate_weather_banner()`、`add_infocard()` 等函数。
**根因**：`.hermes/skills/` 目录是 Hermes skill 的真实存储位置，`~/skills/` 是工作副本，`~/Documents/Hermes/` 是运行时导入路径。重构时只更新了 `.hermes/skills/`，没有同步到其他位置。
**修复**：
1. 从 `.hermes/skills/wechat-article-publisher/scripts/` 复制到 `~/Documents/Hermes/`
2. `publish_wechat.py` 顶部必须有 `sys.path.insert(0, HERMES_DIR)` 才能导入
**防护**：重构后立即验证所有三个位置的文件一致性。

---

## 十二、脚本调用路径

### 绝对路径 vs 相对路径
- 脚本位置：`~/.hermes/skills/wechat-article-publisher/scripts/publish_wechat.py`
- Cron job 必须用绝对路径
- `cd ~/.hermes/skills/wechat-article-publisher && python3 scripts/publish_wechat.py ...` 也行（config.json 在上层目录）
- config.json 默认在 skill 根目录：`~/.hermes/skills/wechat-article-publisher/config.json`

### 脚本输出 JSON
成功时 stdout 为 JSON，包含 `draft_media_id` 或 `publish_id`。失败时也输出 JSON `{"success": false, "error": "..."}`。

### PYTHONPATH 必须包含 Documents/Hermes（2026-05-28 教训）
**问题**：从 skill 目录运行 `python3 publish_wechat.py` 时报 `No module named 'smart_images'` 和 `No module named 'diagram_gen'`。
**根因**：辅助模块在 `~/Documents/Hermes/`，不在 skill 目录。
**修复**：运行时加 `PYTHONPATH=/home/climbing/Documents/Hermes:$PYTHONPATH`。

### 封面图必须提供（2026-05-28 教训）
**问题**：脚本报错 `无法获取封面素材，请提供 --cover-image`。
**修复**：始终提供 `--cover-image` 参数，或确保正文有图片 URL。默认封面：`assets/generated_cover.jpg`。

---

### 天气图标bug：所有天气都显示太阳（2026-05-28）
**问题**：`generate_weather_banner` 中用 `icon = weather.get("icon", "☀️")` 获取图标，但测试数据和API返回数据不含 `icon` 字段，导致默认值☀️生效，所有天气都显示太阳。
**修复**：改用 `_get_weather_icon(condition)` 从天气condition推导图标。
**教训**：默认值不应覆盖业务逻辑。当默认值看起来"正常"但实际错误时，很难被发现。

### wttr.in 天气代码映射错误（2026-05-28 关键修复）
**问题**：用户反馈"天气晴但图标显示多云"。天气代码 116（Partly Cloudy）被映射为"cloudy"，但 API 中文描述返回"晴"。
**根因**：
1. `_map_weather_code()` 使用 OpenWeatherMap 代码（1000-1282），但 wttr.in 使用完全不同的代码体系（0-395）
2. wttr.in 的 `lang_zh` 中文翻译不可靠（116 被翻译为"晴"而非"局部多云"）
**修复**：
1. 重写 `_map_weather_code()` 支持 wttr.in 代码（113=晴, 116=局部多云, 119=多云, 122=阴天等）
2. 新增 `_get_weather_desc_cn(code)` 函数，根据天气代码返回准确中文描述
3. 更新默认城市从"成都"→"嘉兴"（用户所在城市）
**教训**：
- 不同天气 API 的代码体系完全不同，不能混用
- API 返回的翻译字段可能不准确，重要显示内容应自行映射
- 用户说"天气晴"可能是基于 API 显示的中文描述，而非实际天气代码
**详见**：`references/wttr-in-weather-codes.md`

### ⚠️ 中文城市名URL编码导致天气数据全是默认值（2026-06-02 关键修复）
**问题**：`get_weather("沈阳")` 始终返回默认值（temp=22, min=18, max=26），不是真实天气数据。banner显示"18°C ~ 26°C"，与实际天气（19°C ~ 33°C）偏差很大。
**根因**：URL `https://wttr.in/沈阳?format=j1` 中文字符导致 `UnicodeEncodeError: 'ascii' codec can't encode characters`。异常被 try-except 静默捕获，返回默认值。
**修复**：
```python
import urllib.parse
encoded_city = urllib.parse.quote(city, safe='')
url = f"https://wttr.in/{encoded_city}?format=j1"
```
**如何发现**：用户对比其他天气预报发现温度偏差很大。默认值（22/18/26）看起来"合理"但完全错误，非常难发现。
**教训**：
- 默认值不应与真实数据在同一量级——如果默认值是0或-999，这个bug早就被发现了
- try-except 捕获所有异常并返回默认值，会隐藏真正的错误
- 涉及非ASCII字符的URL必须显式编码

### ⚠️ Cron子代理自行添加 --no-weather 导致天气banner缺失（2026-06-02）
**问题**：Cron子代理调用 `publish_wechat.py` 时自行添加 `--no-weather` 参数，导致文章没有天气banner。
**根因**：Cron prompt的"发布规范"中没有提到天气，子代理为了"简化流程"主动跳过了天气。
**修复**：在所有cron prompt的"发布规范"中明确添加：
```
- 必须包含天气banner（禁止使用 --no-weather 参数，天气会自动根据IP定位获取）
```
**涉及的cron任务**：早课(b22df12633a9)、午课速报(e0efa65f8b19)、晚课(044461162c48)。
**教训**：子代理会自行"优化"流程，省略它认为不必要的步骤。对于必须包含的功能，必须在prompt中显式声明"禁止"。隐含约定对子代理无效。

### 不要在用户想看效果时用 `--no-weather`（2026-05-28）
**问题**：用户要求"发个草稿看看效果"，我用了 `--no-weather` 参数，导致天气卡片没显示。用户说"天气卡片呢？你怎么老是乱改"。
**教训**：用户说"看效果"时，默认启用所有功能。`--no-weather` 只在用户明确要求禁用时使用。

### datetime import 缺失（2026-05-28）
**问题**：`publish_wechat.py` 顶部没有 `from datetime import datetime`，新增的 weather-override 分支中使用 `datetime.now().hour` 报错 `cannot access local variable 'datetime'`。
**修复**：在文件顶部添加 `from datetime import datetime`。
**教训**：新增代码引用已有import时，先确认import存在于当前作用域。
