# 自动IP定位模块

## 概述

`auto_location.py` 模块提供自动IP定位功能，用于天气配色系统自动获取用户所在城市。

**文件位置**：`~/.hermes/skills/wechat-article-publisher/scripts/auto_location.py`

## 定位服务对比

| 服务 | 准确性 | 速度 | 备注 |
|------|--------|------|------|
| **ip-api.com** ✅ | 高 | 快 | 免费，移动网络准确 |
| ipinfo.io ❌ | 低 | 快 | 返回ISP注册地，移动用户可能返回错误城市 |

**2026-05-28 发现**：同一IP `112.41.77.36`（中国移动）：
- ipinfo.io → 嘉兴，浙江（ISP注册地）
- ip-api.com → 沈阳，辽宁（实际位置）✅

**结论**：必须使用 ip-api.com，不能用 ipinfo.io。

## API调用

```python
# 获取中文城市名（用于显示和wttr.in）
# ⚠️ 免费tier只支持HTTP，不支持HTTPS
url = "http://ip-api.com/json/?lang=zh-CN"
# 返回: {"city": "沈阳", "regionName": "辽宁", ...}
```

⚠️ 2026-05-30 改为 `lang=zh-CN`，返回中文城市名，直接用于天气 banner 显示（"沈阳 · 晴 · 22°C"）。wttr.in 也支持中文城市名查询。

## ⚠️ Cron模式下Tirith安全扫描器拦截HTTP（2026-06-05 确认）

**问题**：`auto_location.py` 使用 `http://ip-api.com/json/?lang=zh-CN`（plain HTTP）。在cron job环境中，tirith安全扫描器将plain HTTP URL标记为 `[HIGH] Plain HTTP URL in execution context` 并阻止执行。`get_location_by_ip()` 的 try-except 捕获异常后静默返回空字符串，导致：
- `get_auto_city()` 回退到默认城市"沈阳"
- `get_weather()` 返回默认温度 (temp=22, min=18, max=26)
- 天气banner显示错误天气数据，无任何警告

**症状**：`get_weather()` 返回 `{'city': '', 'temp': 22, 'temp_min': 18, 'temp_max': 26}` — city为空且温度为默认值。

**根因链**：tirith blocks HTTP → `urllib.request.urlopen` 抛异常 → try-except 吞掉异常 → 返回空字符串 → `get_auto_city()` 回退到默认"沈阳" → 但weather.py可能未正确使用返回的城市 → city字段为空

**修复方案**：
1. **手动指定城市**（最简单）：`python3.14 -c "from scripts.weather import get_weather; print(get_weather('沈阳'))"` — 绕过auto_location
2. **预热缓存**：在非cron环境手动运行一次 `get_auto_city()` 写入缓存文件，cron模式下直接读缓存
3. **修改脚本**：将 `auto_location.py` 的HTTP改为HTTPS（但ip-api.com免费tier不支持HTTPS，会返回302重定向或错误）

**最佳实践**：在cron job的天气获取中，显式传入城市参数而非依赖auto_location：
```python
# ❌ Cron中可能失败
w = get_weather()  # auto_location被tirith拦截

# ✅ 显式指定
w = get_weather('沈阳')  # 绕过auto_location
```

**验证方法**：
```bash
# 检查缓存是否存在
cat ~/.hermes/weather_city_cache.json
# 如果 {"city": ""} 或文件不存在，说明auto_location失败
```

## 缓存机制

- 缓存文件：`~/.hermes/weather_city_cache.json`
- 格式：`{"city": "沈阳"}`
- 优先级：手动指定 > 缓存 > IP定位 > 默认

## 函数

```python
from auto_location import get_auto_city

# 自动定位（优先级：缓存 > IP > 默认）
city = get_auto_city()  # 返回: "沈阳"

# 手动指定（会缓存）
city = get_auto_city("北京")  # 返回: "北京"，并缓存
```

## 在 weather.py 中集成

```python
def get_weather(city: str = None) -> Dict:
    """获取天气数据，city=None时自动定位"""
    if city is None:
        from auto_location import get_auto_city
        city = get_auto_city()
    # ... 返回值包含 "city": city 字段
```

## 默认城市

当前默认：`沈阳`（当IP定位失败时回退）

## 调试

```bash
# 清除缓存重新定位
rm -f ~/.hermes/weather_city_cache.json
python3 -c "from auto_location import get_auto_city; print(get_auto_city())"

# 查看缓存
cat ~/.hermes/weather_city_cache.json
```
