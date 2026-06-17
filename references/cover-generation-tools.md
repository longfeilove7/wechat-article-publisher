# 封面图生成与配色预览工具

## 文件位置

| 文件 | 路径 | 用途 |
|------|------|------|
| cover_gen.py | `~/Documents/Hermes/cover_gen.py` | 动态配色封面图生成器 |
| color_preview.html | `~/Documents/Hermes/color_preview.html` | 24种配色方案网页预览 |
| cover_preview/ | `~/Documents/Hermes/cover_preview/` | 24种配色预览HTML文件 |
| weather.py | `~/Documents/Hermes/weather.py` | 天气获取+配色选择模块 |
| weather_config.json | `~/Documents/Hermes/weather_config.json` | 24种配色方案配置 |

**⚠️ skill/scripts/weather.py 与用户目录版本不同步！** skill内的副本是旧版（用urllib+天气代码），用户目录的版本是新版（用requests+文本匹配+IP定位+中文映射+微信兼容卡片）。以 `~/Documents/Hermes/weather.py` 为准。

## 封面图生成器 (cover_gen.py)

### 用法

```bash
# 自动生成（IP定位城市）
python3 ~/Documents/Hermes/cover_gen.py "Day11——早课 思维链" "2026年5月28日" /tmp/cover.png

# 指定城市
python3 ~/Documents/Hermes/cover_gen.py "标题" "副标题" /tmp/cover.png Beijing

# 预览所有24种配色方案
python3 ~/Documents/Hermes/cover_gen.py --preview-all
```

### 集成到发布流程

```bash
# 使用 --weather-cover 参数
python3.14 scripts/publish_wechat.py --weather-cover article.md
python3.14 scripts/publish_wechat.py --weather-cover --city Beijing article.md
```

### 封面设计特点

- 深色背景（#0a0a1a → #1a1a2e）
- 天气纹理背景（6种天气×不同纹理）
- 赛博网格线装饰
- 四角边框装饰
- 渐变色标题高亮
- 右上角天气徽章（实时天气+温度+时间段）
- 底部渐变色条
- 尺寸：900×500px

### 注意事项

- 需要 playwright 截图生成PNG，未安装时只生成HTML
- 用浏览器 `browser_navigate` + `browser_vision` 可预览HTML效果
- 天气通过 wttr.in 获取，城市通过 ipinfo.io IP定位

## 配色方案预览工具 (color_preview.html)

### 功能

- 网页版查看所有24种配色方案（6天气×4时段）
- 按天气分类筛选（晴/多云/雨/雪/雾/雷暴）
- 当前时段自动高亮（青色边框+「当前」标记）
- 点击卡片复制单个配色JSON
- 「📋 复制全部」按钮一键复制所有24种配色
- 悬停动画效果

### 使用

浏览器打开即可：`file:///home/climbing/Documents/Hermes/color_preview.html`

或用 `python3 cover_gen.py --preview-all` 生成所有预览HTML到 `cover_preview/` 目录。

## 微信CSS兼容性（重要）

微信公众号会strip以下CSS属性，设计组件时必须避免：

- ❌ `@keyframes`、`animation` — 完全不生效
- ❌ `transition` — 不生效
- ❌ `backdrop-filter` — 不生效
- ❌ `position: sticky` — 不生效
- ⚠️ `border-image` + `border-radius` 互斥 — 边框会消失

只能使用：`background`(含gradient)、`border`、`border-radius`、`box-shadow`、`color`、`font-*`、`padding`、`margin`
