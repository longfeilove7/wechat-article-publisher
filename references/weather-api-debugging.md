# Weather API Debugging Guide

## Quick Diagnostic

When weather data looks wrong (e.g., showing default values like temp=22, min=18, max=26):

```python
# Step 0: Check if auto_location is working (CRON MODE FIRST CHECK)
import json
from pathlib import Path
cache = Path.home() / ".hermes" / "weather_city_cache.json"
if cache.exists():
    data = json.loads(cache.read_text())
    print(f"Cache city: '{data.get('city', '')}'")
    if not data.get('city'):
        print("⚠️ Cache has empty city — auto_location failed (likely tirith HTTP block)")
else:
    print("⚠️ No cache file — auto_location never succeeded")

# Step 1: Check raw API data (use explicit city to bypass auto_location)
import urllib.request
city = "沈阳"
encoded_city = urllib.parse.quote(city, safe='')
url = f"https://wttr.in/{encoded_city}?format=j1"
req = urllib.request.Request(url, headers={"User-Agent": "curl/7.68.0"})
with urllib.request.urlopen(req, timeout=10) as resp:
    data = json.loads(resp.read().decode())
current = data.get("current_condition", [{}])[0]
forecast = data.get("weather", [{}])[0]
print(f"Raw API: temp={current.get('temp_C')}, min={forecast.get('mintempC')}, max={forecast.get('maxtempC')}")

# Step 2: Check function output (explicit city to bypass auto_location)
from weather import get_weather
w = get_weather("沈阳")
print(f"Function: temp={w['temp']}, min={w['temp_min']}, max={w['temp_max']}, city='{w['city']}'")

# Step 3: Compare — if function returns 22/18/26 and empty city, it's hitting the default branch
```

## ⚠️ Tirith HTTP Block → Silent Auto-Location Failure (2026-06-05 confirmed in cron)

**Scenario**: Cron job runs `get_weather()` without explicit city → calls `get_auto_city()` → calls `get_location_by_ip()` → uses `http://ip-api.com` (plain HTTP) → tirith security scanner blocks with `[HIGH] Plain HTTP URL in execution context` → exception silently caught → returns empty string → falls back to default "沈阳" → but `weather.py` may still return empty `city` field.

**Symptom**: `get_weather()` returns `{'city': '', 'condition': 'sunny', 'temp': 22, 'temp_min': 18, 'temp_max': 26, 'description': '晴', 'icon': '☀️'}` — note empty `city` and all default values.

**Detection**: If `city=''` AND `temp==22` AND `temp_min==18` AND `temp_max==26`, the weather data is 100% defaults — do not trust it.

**Fix**: Pass explicit city to `get_weather()`:
```python
# ❌ In cron mode — auto_location blocked by tirith
w = get_weather()

# ✅ Explicit city bypasses auto_location entirely
w = get_weather('沈阳')
```

**Root cause**: ip-api.com free tier only supports HTTP (not HTTPS). Tirith blocks plain HTTP in execution contexts. The `auto_location.py` `try-except` silently swallows the error.

See `references/auto-location.md` for full details.

## Silent Default Anti-Pattern

The `get_weather()` function had this pattern:

```python
try:
    # ... API call that fails silently on non-ASCII URLs ...
    return {"temp": real_data}
except Exception:
    return {"temp": 22, "temp_min": 18, "temp_max": 26}  # Looks plausible!
```

**Why it's dangerous**: Default values (22°C, 18-26°C range) look reasonable for a Chinese city in spring. No error is logged. The bug persists undetected until someone compares with another weather source.

**Fix applied**: `urllib.parse.quote(city, safe='')` to URL-encode Chinese city names.

**General lesson**: Any API wrapper that catches broad exceptions and returns plausible defaults is a ticking time bomb. Always log the exception, even if you return defaults.

## wttr.in API Notes

- Endpoint: `https://wttr.in/{city}?format=j1`
- Chinese city names MUST be URL-encoded
- `current_condition[0].temp_C` — current temperature (string)
- `weather[0].mintempC` / `maxtempC` — today's min/max (string)
- API returns strings, not ints — always `int()` cast
- Rate limiting: generous for single requests, aggressive for bulk
- Chinese translation (`lang_zh`) unreliable — use `_get_weather_desc_cn()` instead
