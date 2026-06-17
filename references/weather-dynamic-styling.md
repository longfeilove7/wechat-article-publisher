# 天气+时间动态配色系统

## 概述

每天的文章配色随天气和时间自动变化，让读者感觉每篇都不一样。

## 技术架构

### 数据源
- **天气API**: wttr.in（免费，无需API key）
- **IP定位**: ip-api.com（免费，比ipinfo.io更准确，返回实际位置而非ISP注册地）
- **时间**: 系统时间 `datetime.now().hour`
- **城市**: 通过IP自动定位（`auto_location.py`模块），可手动覆盖（`--city`参数）
- **⚠️ 不要用ipinfo.io**：返回ISP注册地（如移动网络用户在沈阳，ipinfo.io显示嘉兴），ip-api.com更准确

### 配色算法
1. 获取当前天气条件（晴/阴/雨/雪/雾/雷）
2. 获取当前时间段（早课/午课/晚课/夜间）
3. 查表获取基础配色方案（6×4=24种）
4. 根据温度微调冷暖度（>30°C偏暖，<10°C偏冷）

### 配色表

#### 晴天
| 时间 | 配色名 | 主色 | 强调色 | 渐变 |
|------|--------|------|--------|------|
| 早课 | 晨光金 | #ff9500 | #ffd700 | #ff9500 → #ffd700 → #ff6b00 |
| 午课 | 烈日橙 | #ff6b35 | #ff9f1c | #ff6b35 → #ff9f1c → #ffd700 |
| 晚课 | 夕阳红 | #ff4500 | #ff6b6b | #ff4500 → #ff6b6b → #ffd700 |
| 夜间 | 星空金 | #ffd700 | #ffec8b | #ffd700 → #ffec8b → #ffa500 |

#### 阴天
| 时间 | 配色名 | 主色 | 强调色 | 渐变 |
|------|--------|------|--------|------|
| 早课 | 薄雾蓝 | #5b9bd5 | #87ceeb | #5b9bd5 → #87ceeb → #b0c4de |
| 午课 | 云层银 | #708090 | #b0c4de | #708090 → #b0c4de → #c0c0c0 |
| 晚课 | 暮色紫 | #9370db | #ba55d3 | #9370db → #ba55d3 → #dda0dd |
| 夜间 | 夜空灰 | #6a5acd | #9370db | #6a5acd → #9370db → #b19cd9 |

#### 雨天
| 时间 | 配色名 | 主色 | 强调色 | 渐变 |
|------|--------|------|--------|------|
| 早课 | 春雨青 | #00bcd4 | #4dd0e1 | #00bcd4 → #4dd0e1 → #80deea |
| 午课 | 雨幕蓝 | #0288d1 | #29b6f6 | #0288d1 → #29b6f6 → #4fc3f7 |
| 晚课 | 夜雨蓝 | #1565c0 | #42a5f5 | #1565c0 → #42a5f5 → #64b5f6 |
| 夜间 | 深海蓝 | #0d47a1 | #1976d2 | #0d47a1 → #1976d2 → #42a5f5 |

#### 雪天
| 时间 | 配色名 | 主色 | 强调色 | 渐变 |
|------|--------|------|--------|------|
| 早课 | 初雪白 | #e0e0e0 | #ffffff | #e0e0e0 → #f5f5f5 → #ffffff |
| 午课 | 冰晶蓝 | #b3e5fc | #e1f5fe | #b3e5fc → #e1f5fe → #ffffff |
| 晚课 | 暮雪紫 | #ce93d8 | #e1bee7 | #ce93d8 → #e1bee7 → #f3e5f5 |
| 夜间 | 极光绿 | #69f0ae | #b9f6ca | #69f0ae → #b9f6ca → #e8f5e9 |

#### 雾天
| 时间 | 配色名 | 主色 | 强调色 | 渐变 |
|------|--------|------|--------|------|
| 早课 | 晨雾灰 | #90a4ae | #b0bec5 | #90a4ae → #b0bec5 → #cfd8dc |
| 午课 | 迷雾银 | #78909c | #a0b0b8 | #78909c → #a0b0b8 → #c0c8cc |
| 晚课 | 暮雾紫 | #7e57c2 | #9575cd | #7e57c2 → #9575cd → #b39ddb |
| 夜间 | 夜雾蓝 | #5c6bc0 | #7986cb | #5c6bc0 → #7986cb → #9fa8da |

#### 雷暴
| 时间 | 配色名 | 主色 | 强调色 | 渐变 |
|------|--------|------|--------|------|
| 早课 | 雷暴橙 | #ff6f00 | #ff8f00 | #ff6f00 → #ff8f00 → #ffa000 |
| 午课 | 闪电黄 | #ffd600 | #ffea00 | #ffd600 → #ffea00 → #ffff00 |
| 晚课 | 雷云紫 | #7c4dff | #b388ff | #7c4dff → #b388ff → #d1c4e9 |
| 夜间 | 暗夜雷 | #6200ea | #7c4dff | #6200ea → #7c4dff → #b388ff |

## wttr.in 天气代码映射（⚠️ 2026-05-28 关键修复）

**问题**：wttr.in 的天气代码与 OpenWeatherMap 完全不同！原代码使用 OpenWeatherMap 代码（1000-1282），导致天气映射全部错误。

**wttr.in 代码体系**（0-395）：

| 代码 | 天气 | condition | 图标 |
|------|------|-----------|------|
| 113 | 晴 | sunny | ☀️ |
| 116 | 局部多云 | cloudy | ⛅ |
| 119 | 多云 | cloudy | ⛅ |
| 122 | 阴天 | cloudy | ⛅ |
| 143, 248, 260 | 雾 | foggy | 🌫️ |
| 176, 263, 266, 281, 284, 293, 296, 299, 302, 305, 308, 311, 314, 353, 356, 359 | 雨 | rainy | 🌧️ |
| 179, 227, 230, 317, 320, 323, 326, 329, 332, 335, 338, 350, 362, 365, 368, 371, 374, 377 | 雪 | snowy | ❄️ |
| 200, 386, 389, 392, 395 | 雷暴 | stormy | ⛈️ |

**⚠️ API中文翻译不可靠**：wttr.in 返回的 `lang_zh` 字段可能不准确（如 116 被翻译为"晴"而非"局部多云"）。必须用 `_get_weather_desc_cn(code)` 自行映射。

**实现**：
- `_map_weather_code(code)` — 将 wttr.in 代码映射到 condition
- `_get_weather_desc_cn(code)` — 根据代码返回准确中文描述
- `_get_weather_icon(condition)` — 根据 condition 返回 emoji
- `get_weather(city)` — 完整天气数据获取（默认自动定位，详见 `references/auto-location.md`）
  - 返回 `temp`（当前温度）、`temp_min`（最低温）、`temp_max`（最高温）

## ⚠️ 中文城市URL编码坑（2026-06-02 修复）

**问题**：`get_weather("沈阳")` 始终返回默认值（temp=22, min=18, max=26），不是真实天气数据。

**根因**：URL `https://wttr.in/沈阳?format=j1` 中文字符导致 `UnicodeEncodeError: 'ascii' codec can't encode characters`。异常被 try-except 捕获，静默返回默认值。

**修复**：
```python
import urllib.parse
encoded_city = urllib.parse.quote(city, safe='')
url = f"https://wttr.in/{encoded_city}?format=j1"
```

**如何发现**：用户对比其他天气预报发现温度偏差很大（显示 18°C~26°C，实际应为 19°C~33°C）。

**验证方法**：
```python
from weather import get_weather
w = get_weather('沈阳')
# 如果 temp==22 且 temp_min==18 且 temp_max==26，说明走了默认值，URL编码有问题
```

## 天气温度范围显示（2026-06-02 新增）

**用户要求**：天气预报应显示温度范围（最低温~最高温），不是单个温度。

**实现**：
- `get_weather()` 返回 `temp_min` 和 `temp_max`（来自 wttr.in forecast 数据 `mintempC`/`maxtempC`）
- `generate_weather_banner()` 显示 `{temp_min}°C ~ {temp_max}°C`（如 "19°C ~ 33°C"）
- `cover_gen.py` 封面图同样显示温度范围
- 当 `temp_min == temp_max` 时退化为单温度显示

**详见**：`references/wttr-in-weather-codes.md`

## 天气预报卡片

### 卡片结构（2026-05-28 更新：引导文字在顶部，2026-06-02 更新：温度范围显示）
```
┌─────────────────────────────────────────┐
│  👆 点击上方蓝字关注我，获取更多干货      │ ← 引导文字（顶部, 居中, border-bottom）
├─────────────────────────────────────────┤
│ ☀️  沈阳 · 晴天                         │
│     19°C ~ 33°C                         │ ← 温度范围（最低~最高）
│     🎨 今日配色：星空金        ●         │ ← 装饰圆球
└─────────────────────────────────────────┘
```

### 卡片样式
- 外层：`overflow:hidden; border-radius:16px; border:1px solid {primary}33`
- 引导文字区：`padding:10px 20px; background:linear-gradient; text-align:center; border-bottom`
- 天气信息区：`padding:20px 24px; {weather-specific gradient background}`
- 右侧装饰圆球：48×48px 静态渐变 + box-shadow 发光

## 天气 Banner 图标映射（⚠️ 必须用 `_get_weather_icon(condition)`）

**2026-05-28 修复**：`generate_weather_banner` 中图标获取必须从 `condition` 推导，不能从 `weather.get("icon")` 获取（测试数据通常不含 icon 字段，默认会变成太阳）。

```python
# ❌ 错误（所有天气都会显示太阳）
icon = weather.get("icon", "☀️")

# ✅ 正确（根据天气condition推导图标）
condition = weather.get("condition", "sunny")
icon = _get_weather_icon(condition)
```

| 天气 condition | 图标（emoji） | 配色方案 |
|---------------|------|----------|
| sunny | ☀️ | 星空金 #ffd700 |
| rainy | 🌧️ | 深海蓝 #0d47a1 |
| snowy | ❄️ | 极光绿 #69f0ae |
| cloudy | ⛅ | 夜空灰 #6a5acd |
| foggy | 🌫️ | 夜雾蓝 #5c6bc0 |
| stormy | ⛈️ | 暗夜雷 #6200ea |

⚠️ **图标用emoji，不用CSS绘制**（CSS在微信中兼容性差，base64图片不显示）。用 `_get_weather_icon(condition)` 获取emoji字符串，包裹在 `<span style="font-size:40px">` 中。

## 测试不同天气（--weather-override）

使用 `--weather-override` 参数强制指定天气条件，用于预览不同天气效果：

```bash
# 6种天气批量测试（标题带天气名称方便区分）
for w in sunny rainy snowy cloudy foggy stormy; do
    cp article.md /tmp/test_${w}.md
    sed -i "1s/.*/# 原标题【${w}·配色名】/" /tmp/test_${w}.md
    python3 publish_wechat.py /tmp/test_${w}.md --template standard --cover-image assets/generated_cover.jpg --weather-override $w
done
```

参数值：`sunny` / `rainy` / `snowy` / `cloudy` / `foggy` / `stormy`

⚠️ `--weather-override` 内部调用 `generate_palette(weather, hour)` 生成配色，`_get_weather_icon(condition)` 获取图标，不调用天气API。

**⚠️ 已知坑**：
1. `datetime` 作用域问题：try 块内需 `from datetime import datetime as dt`，不能直接用 `datetime.now()`
2. 测试时标题必须带天气名称，否则后台无法区分哪个是哪种天气

## 封面图动态配色（✅ 2026-05-28 新增）

根据天气+时间自动生成带配色的封面图，深色背景+赛博风。

### 文件
- `scripts/cover_gen.py` — 封面图生成器
- `assets/cover_preview/` — 24种配色预览HTML目录

### 设计特点
- 深色背景（#0a0a1a → #1a1a2e 渐变）
- 天气纹理背景（6种天气×不同纹理模式）
- 赛博网格线装饰
- 四角边框装饰
- 渐变色标题高亮（primary→accent渐变）
- 右上角天气徽章（实时天气+温度+时间段）
- 底部渐变色条

### 使用方法
```bash
# 自动生成封面（IP定位城市）
python3 scripts/cover_gen.py "Day11——早课 思维链" "2026年5月28日" /tmp/cover.png

# 指定城市
python3 scripts/cover_gen.py "标题" "副标题" /tmp/cover.png Beijing

# 预览所有24种配色方案
python3 ~/Documents/Hermes/cover_gen.py --preview-all
```

### Python集成
```python
from cover_gen import generate_cover_image
cover_path = generate_cover_image(
    title="Day11——早课 思维链",
    subtitle="2026年5月28日 · AI零基础学习",
    output_path="/tmp/cover.png"
)
```

### 注意事项
- 需要 playwright 截图生成PNG（`pip install playwright && playwright install chromium`）
- 无 playwright 时仅生成HTML，需用浏览器手动截图
- 封面尺寸 900×500（深色风格封面）
- HTML预览文件可在浏览器中直接打开查看效果

### 集成到发布流程（--weather-cover 参数）

publish_wechat.py 支持 `--weather-cover` 参数自动生成天气动态配色封面：

```bash
# 使用天气封面发布
python3.14 scripts/publish_wechat.py --weather-cover article.md

# 指定城市
python3.14 scripts/publish_wechat.py --weather-cover --city Beijing article.md
```

**集成逻辑**（publish_wechat.py 第1734-1764行）：
1. 检查 `args.weather_cover` 标志
2. 导入 `cover_gen.generate_cover_image` 和 `weather.get_weather`
3. 自动IP定位城市（或使用 `--city` 参数）
4. 生成封面图HTML → 保存到 `assets/weather_cover.png`
5. 上传到微信素材库作为 thumb_media_id
6. 如果失败，回退到默认封面生成逻辑（Pexels搜索→渐变背景）

**⚠️ 已知限制**：当前环境没有playwright，封面图只能生成HTML不能自动截图。需要安装playwright或手动用浏览器截图。

## 全组件动态配色（✅ 2026-05-28 已实现）

所有组件都支持动态配色，palette 通过函数参数传递：

| 组件 | 函数 | palette 使用方式 |
|------|------|-----------------|
| 章节标题 h2 | `optimize_for_wechat_html(content, template, palette)` | gradient → border-box 渐变左边框 |
| 引用块 blockquote | 同上 | gradient → border-left 实色 |
| 文章概览 infocard | `generate_infocard(title, points, color_scheme)` | primary/accent → 边框+头部渐变 |
| 关注引导 | 内嵌到天气 banner 顶部（不再单独调用 `generate_follow_card`） | — |
| 本章要点 | `generate_key_points_card(num, title, points, color_scheme)` | primary → 左边框+顶部边框 |
| 互动引导 | `generate_interaction_section(color_scheme)` | primary/accent → 渐变按钮 |
| 作者简介 | `generate_author_bio(color_scheme)` | primary → 左边框 |
| 天气卡片 | `generate_weather_card(style)` | 完整 style 对象 |

## CLI 参数（publish_wechat.py）

```
--weather          启用天气动态配色（默认开启）
--no-weather       禁用天气动态配色
--weather-cover    使用天气动态配色封面图（深色科技风，根据天气+时间自动变色）
--city NAME        天气查询城市（默认：嘉兴，用户所在城市）
```

## 天气卡片（微信兼容版，2026-05-28 更新）

**⚠️ 微信会strip所有CSS动画！** 最初用 `@keyframes` 实现的天气卡片在微信中完全不生效，必须改为纯静态设计。

### 微信兼容设计

每种天气用不同的**渐变背景纹理**区分，无任何CSS动画：

| 天气 | 背景效果 | 实现方式 |
|------|---------|---------|
| ☀️ 晴天 | 右上角径向渐变光晕 | `radial-gradient(circle at 80% 20%, ...)` |
| ⛅ 多云 | 135度线性渐变 | `linear-gradient(135deg, ...)` |
| 🌧️ 雨天 | 180度垂直渐变（模拟雨幕） | `linear-gradient(180deg, ...)` |
| ❄️ 雪天 | 中心径向渐变（模拟飘雪） | `radial-gradient(circle at 50% 30%, ...)` |
| 🌫️ 雾霾 | 180度渐变（模拟雾气层） | `linear-gradient(180deg, ...)` |
| ⛈️ 雷暴 | 135度深色渐变（模拟乌云） | `linear-gradient(135deg, ...)` |

右侧装饰圆球（48×48px）：静态渐变 + `box-shadow` 发光效果。

### 微信CSS兼容性规则

为微信公众号设计HTML组件时，**只能使用以下CSS属性**：

**✅ 安全属性**：
- `background`（含 linear-gradient, radial-gradient）
- `border`, `border-radius`, `box-shadow`
- `color`, `font-*`, `padding`, `margin`
- `display`, `flex`, `text-align`, `line-height`

**❌ 禁止属性**（微信会strip或不支持）：
- `@keyframes`, `animation` — 完全不生效
- `transition` — 不生效
- `backdrop-filter` — 不生效（glassmorphism不可用）
- `position: sticky` — 不生效

**⚠️ 互斥属性**：
- `border-image` + `border-radius` 不能同时使用（边框会消失）
- 统一用 `background` padding-box/border-box 双层技巧替代

### 实现方式

```python
def generate_weather_card(style: dict[str, Any]) -> str:
    bg_effects = {
        "sunny": f"background:radial-gradient(circle at 80% 20%, {cs['primary']}22 0%, transparent 50%), linear-gradient(135deg, {cs['primary']}15, {cs['accent']}10);",
        "cloudy": f"background:linear-gradient(135deg, {cs['primary']}12, {cs['accent']}08);",
        "rainy": f"background:linear-gradient(180deg, {cs['primary']}18 0%, {cs['accent']}08 100%);",
        # ... 每种天气不同
    }
    accent_ball = f'<div style="width:48px;height:48px;border-radius:50%;background:linear-gradient(135deg,{cs["primary"]},{cs["accent"]});box-shadow:0 0 20px {cs["primary"]}44;"></div>'
    # 结构：外层div → 引导文字div(顶部) → 天气信息div(底部)
    return f'''<div style="margin:0 0 24px;overflow:hidden;border-radius:16px;border:1px solid {cs["primary"]}33;">
  <div style="padding:10px 20px;background:...;text-align:center;border-bottom:1px solid {cs["primary"]}22;">
    <p style="...">👆 点击上方蓝字关注我，获取更多干货</p>
  </div>
  <div style="padding:20px 24px;{bg_effect}">
    <div style="display:flex;align-items:center;gap:16px;">
      ...天气信息+装饰圆球...
    </div>
  </div>
</div>'''
```

## 中文化（2026-05-28 新增，2026-05-30 更新）

天气描述和城市名称自动转为中文：

| 英文（API返回） | 中文（显示） |
|----------------|-------------|
| Light Rain Shower | 小雨 |
| Partly Cloudy | 局部多云 |
| Clear | 晴 |

**城市名**：ip-api.com 使用 `lang=zh-CN` 直接返回中文城市名（如"沈阳"），无需额外翻译。

**实现**：
- `_get_weather_desc_cn(code)` — 根据天气代码返回准确中文（优先级高于API翻译）
- `WEATHER_NAMES` 字典：天气类型→中文名（sunny→晴, rainy→小雨等）
- 天气卡片HTML中直接使用中文显示

## ⚠️ 文件位置（2026-05-30 统一后）

**所有模块统一在 skill 的 `scripts/` 目录下，单一副本。**

`publish_wechat.py` 通过 `sys.path.insert(0, Path(__file__).parent.resolve())` 导入同目录模块。

| 文件 | 位置 |
|------|------|
| publish_wechat.py | `scripts/publish_wechat.py` |
| weather.py | `scripts/weather.py` |
| auto_location.py | `scripts/auto_location.py` |
| cover_bg_gen.py | `scripts/cover_bg_gen.py` |
| cover_gen.py | `scripts/cover_gen.py` |
| infocard.py | `scripts/infocard.py` |
| section_cards.py | `scripts/section_cards.py` |
| diagram_gen.py | `scripts/diagram_gen.py` |
| smart_images.py | `scripts/smart_images.py` |

**绝对禁止**：在 `~/Documents/Hermes/` 或其他外部目录放模块副本。Python 优先加载当前目录的模块，两份副本会导致修改不生效。

## ⚠️ 微信CSS动画陷阱（2026-05-28 教训）

**问题**：最初天气卡片使用 `@keyframes` + `animation` 实现脉动、漂浮、闪烁等动画效果，在浏览器预览中效果很好，但在微信公众号中完全不生效（被strip）。

**根因**：微信公众号编辑器会过滤掉 `<style>` 标签中的 `@keyframes` 规则和元素上的 `animation` 属性。

**修复**：移除所有CSS动画，改用静态渐变背景纹理区分不同天气类型。视觉效果通过 `background`（多层gradient）、`box-shadow`（发光效果）、`border`（边框装饰）实现。

**通用教训**：为微信设计HTML组件时，先确认目标CSS属性在微信中是否受支持。不确定时用 `background` + `box-shadow` + `border` 组合，这是最可靠的方案。

如果文件丢失，需要从 DESIGN.md 的 v4 规范重建：
1. `weather.py` — 天气获取+IP定位+配色选择（依赖 wttr.in + ipinfo.io）
2. `weather_config.json` — 24种配色方案配置
3. `infocard.py` — 文章概览+关注引导卡片
4. `section_cards.py` — 章节要点+互动引导+作者简介

## IP自动定位实现（2026-05-28 新增）

```python
def get_location_by_ip() -> str:
    """通过IP自动检测所在城市（中文名，用于wttr.in和显示）"""
    url = "http://ip-api.com/json/?lang=zh-CN"
    req = urllib.request.Request(url, headers={"User-Agent": "curl/7.68.0"})
    with urllib.request.urlopen(req, timeout=5) as resp:
        data = json.loads(resp.read().decode())
        return data.get("city", "")
```

**⚠️ 2026-05-30 重要更新**：
- **ipinfo.io 不准确**：返回ISP注册地（如移动网络用户在沈阳，ipinfo.io显示嘉兴）
- **ip-api.com 更准确**：返回实际位置
- **必须用 `lang=zh-CN`**：获取中文城市名（如"沈阳"而非"Shenyang"），wttr.in 支持中文城市名
- **缓存机制**：`auto_location.py` 模块实现文件缓存（`~/.hermes/weather_city_cache.json`），避免每次请求
- **⚠️ 缓存语言切换后需手动清除**：从英文切中文后旧缓存 "Shenyang" 需更新为 "沈阳"

**auto_location.py 模块**（`scripts/auto_location.py`）：
- `get_auto_city(override=None)` — 获取城市（优先级：手动指定 > 缓存 > IP定位 > 默认）
- `get_location_by_ip()` — 通过IP定位获取城市（中文名）
- `get_cached_city()` / `cache_city(city)` — 缓存读写
- 默认城市：沈阳（用户当前所在城市）

## ⚠️ 天气 Banner 文字对比度问题（2026-05-30 修复）

**问题**：`generate_weather_banner()` 中，sunny 背景是浅蓝渐变（#87ceeb→#f0f8ff），却用了白色文字，完全看不见。rainy 底部渐变到浅灰 #cbd5e0 后白色文字也对比不足。foggy 的标语 #888 偏弱，stormy 标语 rgba(255,255,255,0.6) 在底部中灰色背景上也看不清。

**修复后的 banner 文字颜色**（注意：这与下方的天气卡片 card 是不同的组件）：

| 天气 | 背景 | 天气描述 | 标语 | 关注引导 |
|------|------|----------|------|----------|
| sunny | 浅蓝 #87ceeb→#f0f8ff | #2c5282 深蓝 | #4a7ab5 中蓝 | #1a365d 深蓝 |
| rainy | 暗灰→浅灰 #4a5568→#cbd5e0 | #e2e8f0 浅灰白 | rgba(255,255,255,0.85) | #fff 纯白 |
| snowy | 淡蓝白 #e8f0fe→#f0f4fa | #4a5568 深灰 | #718096 中灰 | #3a3a5a 深灰 |
| cloudy | 灰蓝 #b0c4de→#ecf0f5 | #4a5568 深灰 | #718096 中灰 | #3a3a5a 深灰 |
| foggy | 浅灰 #d5d5d5→#f8f8f8 | #555 灰 | #666 中灰 | #3a3a5a 深灰 |
| stormy | 暗色 #1a1a2e→#6b6b7b | rgba(255,255,255,0.9) | rgba(255,255,255,0.8) | rgba(255,255,255,0.95) |

**核心规则**：浅色背景用深色文字，深色背景用白色/浅色文字。

## ⚠️ 天气 Banner 城市显示（2026-05-30 新增）

`generate_weather_banner()` 新增 `city` 参数。天气描述行从 `{desc} · {temp}°C` 改为 `{city_label}{desc} · {temp}°C`，其中 `city_label = f"{city} · " if city else ""`。

城市来源优先级：
1. `city` 参数（显式传入，如 `--city 沈阳`）
2. `weather["city"]`（`get_weather()` 返回值中自动包含）
3. 空（不显示城市）

`get_weather()` 返回值新增 `"city"` 字段。

`publish_wechat.py` 调用方式：`generate_weather_banner(weather, palette, city=args.city or weather.get("city", ""))`

## ⚠️ 天气卡片文字对比度问题（2026-05-28 修复）

**问题**：晴天、多云、雾天的天气卡片背景是浅色（浅蓝、灰蓝、浅灰），但文字使用白色（rgba(255,255,255,...)），导致文字看不清。

**修复**：根据背景亮度使用不同文字颜色：

| 天气 | 背景色 | 引导文字 | 温度文字 | 标语文字 | 说明 |
|------|--------|----------|----------|----------|------|
| sunny | 浅蓝 #87ceeb→#f0f8ff | #1a5276 | #2c3e50 | #5d6d7e | 浅蓝背景用深色文字 |
| cloudy | 灰蓝 #b0c4de→#ecf0f5 | #2c3e50 | #34495e | #5d6d7e | 灰蓝背景用深色文字 |
| foggy | 浅灰 #d5d5d5→#f8f8f8 | #2c3e50 | #34495e | #5d6d7e | 浅灰背景用深色文字 |
| rainy | 深灰 #4a5568→#cbd5e0 | rgba(255,255,255,0.95) | rgba(255,255,255,0.95) | rgba(255,255,255,0.85) | 深色背景用白色，标语降低透明度 |
| snowy | 淡蓝白 #e8f0fe→#f0f4fa | #2c3e50 | #34495e | #5d6d7e | 浅色背景用深色文字 |
| stormy | 深色 #1a1a2e→#6b6b7b | rgba(255,255,255,0.95) | rgba(255,255,255,0.95) | rgba(255,255,255,0.75) | 深色背景用白色，标语降低透明度 |

**规则**：
- 背景亮度 > 128（浅色）→ 使用深色文字（#2c3e50, #34495e, #5d6d7e）
- 背景亮度 < 128（深色）→ 使用白色文字，透明度分层：
  - 引导文字：rgba(255,255,255,0.95) — 最重要，最高对比度
  - 温度文字：rgba(255,255,255,0.95) — 重要信息
  - 标语文字：rgba(255,255,255,0.75-0.85) — 装饰性，可降低
- 对比度标准：正文 ≥ 4.5:1，大字/标签 ≥ 3.0:1

**z-index 层级策略**（2026-05-28 新增）：

天气卡片中云朵装饰和内容元素可能重叠，必须明确z-index层级：

| 层级 | 元素 | 说明 |
|------|------|------|
| z-index:0 | 云朵装饰div | 背景装饰层 |
| z-index:1 | 天气图标、温度、标语 | 内容层 |
| z-index:2 | 引导文字"👆 点击上方蓝字关注我" | 最顶层，确保始终可见 |

```html
<!-- 云朵装饰：z-index:0 -->
<div style="position:absolute;top:20px;left:8%;...;z-index:0;"></div>

<!-- 天气图标：z-index:1 -->
<div style="margin:0 auto 10px;position:relative;z-index:1;">{icon_html}</div>

<!-- 引导文字：z-index:2 -->
<p style="...;position:relative;z-index:2;">👆 点击上方蓝字关注我</p>
```

**实现位置**：`weather.py` 的 `generate_weather_banner()` 函数，每个天气分支的文字颜色已更新。

## 相关文件

所有文件在 skill 的 `scripts/` 目录下：

- `scripts/weather.py` — 天气获取+动态配色+banner+卡片+get_weather
- `scripts/auto_location.py` — IP自动定位（ip-api.com, lang=zh-CN）
- `scripts/cover_bg_gen.py` — SVG背景纹理生成器
- `scripts/cover_gen.py` — 封面图动态配色生成器
- `scripts/infocard.py` — 文章概览卡片组件
- `scripts/section_cards.py` — 本章要点+互动引导+作者简介组件
- `scripts/publish_wechat.py` — 主发布脚本
