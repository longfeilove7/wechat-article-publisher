"""
自动定位模块 - 获取用户所在城市
支持多种定位方式：IP定位、配置文件、手动指定
"""
import json
import os
import urllib.request
from pathlib import Path

# 缓存文件
CACHE_FILE = Path.home() / ".hermes" / "weather_city_cache.json"

def get_location_by_ip() -> str:
    """通过IP定位获取城市（中文名，用于wttr.in和显示）"""
    try:
        # 使用ip-api.com（免费，中文城市名）
        url = "http://ip-api.com/json/?lang=zh-CN"
        req = urllib.request.Request(url, headers={"User-Agent": "curl/7.68.0"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode())
            city = data.get("city", "")
            if city:
                return city
    except:
        pass
    return ""


def get_cached_city() -> str:
    """获取缓存的城市"""
    try:
        if CACHE_FILE.exists():
            data = json.loads(CACHE_FILE.read_text())
            return data.get("city", "")
    except:
        pass
    return ""


def cache_city(city: str):
    """缓存城市"""
    try:
        CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
        CACHE_FILE.write_text(json.dumps({"city": city}, ensure_ascii=False))
    except:
        pass


def get_auto_city(override: str = None) -> str:
    """
    获取城市（优先级：手动指定 > 缓存 > IP定位 > 默认）
    
    Args:
        override: 手动指定的城市
        
    Returns:
        城市名（英文，用于wttr.in）
    """
    # 1. 手动指定
    if override:
        cache_city(override)
        return override
    
    # 2. 缓存
    cached = get_cached_city()
    if cached:
        return cached
    
    # 3. IP定位
    ip_city = get_location_by_ip()
    if ip_city:
        cache_city(ip_city)
        return ip_city
    
    # 4. 默认
    return "沈阳"


if __name__ == "__main__":
    city = get_auto_city()
    print(f"定位城市: {city}")
