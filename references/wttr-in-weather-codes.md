# wttr.in 天气代码映射参考

## 问题背景

wttr.in 使用的天气代码体系与 OpenWeatherMap 完全不同。原代码使用 OpenWeatherMap 代码（1000-1282），导致天气映射全部错误。

**2026-05-28 修复**：重写 `_map_weather_code()` 和新增 `_get_weather_desc_cn()` 函数。

## wttr.in 代码体系（0-395）

### 晴天
| 代码 | 天气 | condition | 图标 |
|------|------|-----------|------|
| 113 | 晴 | sunny | ☀️ |

### 多云
| 代码 | 天气 | condition | 图标 |
|------|------|-----------|------|
| 116 | 局部多云 | cloudy | ⛅ |
| 119 | 多云 | cloudy | ⛅ |
| 122 | 阴天 | cloudy | ⛅ |

### 雾
| 代码 | 天气 | condition | 图标 |
|------|------|-----------|------|
| 143 | 雾 | foggy | 🌫️ |
| 248 | 雾 | foggy | 🌫️ |
| 260 | 冻雾 | foggy | 🌫️ |

### 雨
| 代码 | 天气 | condition | 图标 |
|------|------|-----------|------|
| 176 | 小雨 | rainy | 🌧️ |
| 263 | 小雨 | rainy | 🌧️ |
| 266 | 小雨 | rainy | 🌧️ |
| 281 | 冻雨 | rainy | 🌧️ |
| 284 | 冻雨 | rainy | 🌧️ |
| 293 | 小雨 | rainy | 🌧️ |
| 296 | 小雨 | rainy | 🌧️ |
| 299 | 中雨 | rainy | 🌧️ |
| 302 | 中雨 | rainy | 🌧️ |
| 305 | 大雨 | rainy | 🌧️ |
| 308 | 暴雨 | rainy | 🌧️ |
| 311 | 冻雨 | rainy | 🌧️ |
| 314 | 冻雨 | rainy | 🌧️ |
| 353 | 阵雨 | rainy | 🌧️ |
| 356 | 大阵雨 | rainy | 🌧️ |
| 359 | 特大暴雨 | rainy | 🌧️ |

### 雪
| 代码 | 天气 | condition | 图标 |
|------|------|-----------|------|
| 179 | 小雪 | snowy | ❄️ |
| 227 | 吹雪 | snowy | ❄️ |
| 230 | 暴风雪 | snowy | ❄️ |
| 317 | 雨夹雪 | snowy | ❄️ |
| 320 | 雨夹雪 | snowy | ❄️ |
| 323 | 小雪 | snowy | ❄️ |
| 326 | 小雪 | snowy | ❄️ |
| 329 | 中雪 | snowy | ❄️ |
| 332 | 中雪 | snowy | ❄️ |
| 335 | 大雪 | snowy | ❄️ |
| 338 | 暴雪 | snowy | ❄️ |
| 350 | 冰粒 | snowy | ❄️ |
| 362 | 雨夹雪 | snowy | ❄️ |
| 365 | 雨夹雪 | snowy | ❄️ |
| 368 | 小雪 | snowy | ❄️ |
| 371 | 大雪 | snowy | ❄️ |
| 374 | 冰粒 | snowy | ❄️ |
| 377 | 冰粒 | snowy | ❄️ |

### 雷暴
| 代码 | 天气 | condition | 图标 |
|------|------|-----------|------|
| 200 | 雷阵雨 | stormy | ⛈️ |
| 386 | 雷阵雨 | stormy | ⛈️ |
| 389 | 雷暴大雨 | stormy | ⛈️ |
| 392 | 雷阵雪 | stormy | ⛈️ |
| 395 | 雷暴大雪 | stormy | ⛈️ |

## ⚠️ API中文翻译不可靠

wttr.in 返回的 `lang_zh` 字段可能不准确。例如：
- 代码 116（Partly Cloudy）被翻译为"晴"而非"局部多云"
- 代码 119（Cloudy）可能被翻译为"多云"或"阴"

**解决方案**：使用 `_get_weather_desc_cn(code)` 函数自行映射，不依赖 API 翻译。

## 实现代码

```python
def _map_weather_code(code: int) -> str:
    """将 wttr.in 天气代码映射到通用条件"""
    # 晴天
    if code in (113,):
        return "sunny"
    # 多云（包括局部多云、多云、阴天）
    elif code in (116, 119, 122):
        return "cloudy"
    # 雾
    elif code in (143, 248, 260):
        return "foggy"
    # 雨
    elif code in (176, 263, 266, 281, 284, 293, 296, 299, 302, 305, 308, 311, 314, 353, 356, 359):
        return "rainy"
    # 雪
    elif code in (179, 227, 230, 317, 320, 323, 326, 329, 332, 335, 338, 350, 362, 365, 368, 371, 374, 377):
        return "snowy"
    # 雷暴
    elif code in (200, 386, 389, 392, 395):
        return "stormy"
    # 其他（默认多云）
    else:
        return "cloudy"


def _get_weather_desc_cn(code: int) -> str:
    """根据天气代码返回准确的中文描述"""
    desc_map = {
        113: "晴",
        116: "局部多云",
        119: "多云",
        122: "阴天",
        143: "雾",
        176: "小雨",
        200: "雷阵雨",
        227: "吹雪",
        230: "暴风雪",
        248: "雾",
        260: "冻雾",
        263: "小雨",
        266: "小雨",
        281: "冻雨",
        284: "冻雨",
        293: "小雨",
        296: "小雨",
        299: "中雨",
        302: "中雨",
        305: "大雨",
        308: "暴雨",
        311: "冻雨",
        314: "冻雨",
        317: "雨夹雪",
        320: "雨夹雪",
        323: "小雪",
        326: "小雪",
        329: "中雪",
        332: "中雪",
        335: "大雪",
        338: "暴雪",
        350: "冰粒",
        353: "阵雨",
        356: "大阵雨",
        359: "特大暴雨",
        362: "雨夹雪",
        365: "雨夹雪",
        368: "小雪",
        371: "大雪",
        374: "冰粒",
        377: "冰粒",
        386: "雷阵雨",
        389: "雷暴大雨",
        392: "雷阵雪",
        395: "雷暴大雪",
    }
    return desc_map.get(code, "多云")
```

## 使用示例

```python
from weather import get_weather

# 自动定位获取天气（默认）
weather = get_weather()
print(weather)
# 输出: {'condition': 'cloudy', 'temp': 25, 'description': '局部多云', 'icon': '⛅'}

# 指定城市
weather = get_weather('Beijing')
print(weather)
```

> ⚠️ 默认使用 `auto_location.py` 自动定位（基于 ip-api.com）。详见 `references/auto-location.md`。

## 调试技巧

```python
# 直接查看天气代码
import urllib.request
import json

city = 'Jiaxing'
url = f'https://wttr.in/{city}?format=j1'
req = urllib.request.Request(url, headers={'User-Agent': 'curl/7.68.0'})
with urllib.request.urlopen(req, timeout=10) as resp:
    data = json.loads(resp.read().decode())

current = data.get('current_condition', [{}])[0]
weather_code = int(current.get('weatherCode', 1000))
print(f'天气代码: {weather_code}')
print(f'天气描述: {current.get("weatherDesc", [{}])[0].get("value")}')
print(f'温度: {current.get("temp_C")}°C')
```

## 相关函数

- `get_weather(city=None)` — 获取完整天气数据（默认自动定位）
- `get_dynamic_palette(city=None)` — 获取天气+时间配色方案（默认自动定位）
- `generate_weather_banner(weather, palette)` — 生成天气 banner HTML
- `generate_weather_card(weather, palette)` — 生成天气卡片 HTML
