#!/usr/bin/env python3
"""
封面图背景纹理生成器
根据天气类型生成不同的SVG背景纹理
"""

def get_weather_bg_svg(weather_type: str, primary: str, accent: str) -> str:
    """
    根据天气类型生成SVG背景纹理
    
    Args:
        weather_type: sunny/cloudy/rainy/snowy/foggy/stormy
        primary: 主色
        accent: 辅色
    
    Returns:
        SVG字符串（可用于内联或base64）
    """
    
    bg_patterns = {
        "sunny": f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="500" viewBox="0 0 900 500">
  <defs>
    <radialGradient id="sunGlow" cx="80%" cy="20%" r="60%">
      <stop offset="0%" style="stop-color:{primary};stop-opacity:0.3"/>
      <stop offset="100%" style="stop-color:{primary};stop-opacity:0"/>
    </radialGradient>
    <radialGradient id="sunGlow2" cx="20%" cy="80%" r="40%">
      <stop offset="0%" style="stop-color:{accent};stop-opacity:0.2"/>
      <stop offset="100%" style="stop-color:{accent};stop-opacity:0"/>
    </radialGradient>
  </defs>
  <rect fill="#0a0a1a" width="900" height="500"/>
  <rect fill="url(#sunGlow)" width="900" height="500"/>
  <rect fill="url(#sunGlow2)" width="900" height="500"/>
  <!-- 光芒线条 -->
  <line x1="720" y1="100" x2="850" y2="50" stroke="{primary}" stroke-width="1" opacity="0.3"/>
  <line x1="720" y1="100" x2="820" y2="120" stroke="{primary}" stroke-width="1" opacity="0.2"/>
  <line x1="720" y1="100" x2="780" y2="30" stroke="{accent}" stroke-width="1" opacity="0.25"/>
  <line x1="720" y1="100" x2="870" y2="100" stroke="{primary}" stroke-width="1" opacity="0.15"/>
  <line x1="720" y1="100" x2="750" y2="180" stroke="{accent}" stroke-width="1" opacity="0.2"/>
</svg>''',
        
        "cloudy": f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="500" viewBox="0 0 900 500">
  <defs>
    <linearGradient id="cloudGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:{primary};stop-opacity:0.15"/>
      <stop offset="100%" style="stop-color:{accent};stop-opacity:0.05"/>
    </linearGradient>
  </defs>
  <rect fill="#0a0a1a" width="900" height="500"/>
  <rect fill="url(#cloudGrad)" width="900" height="500"/>
  <!-- 云朵形状 -->
  <ellipse cx="200" cy="120" rx="120" ry="40" fill="{primary}" opacity="0.08"/>
  <ellipse cx="250" cy="110" rx="80" ry="30" fill="{primary}" opacity="0.06"/>
  <ellipse cx="600" cy="180" rx="150" ry="45" fill="{accent}" opacity="0.07"/>
  <ellipse cx="660" cy="170" rx="100" ry="35" fill="{accent}" opacity="0.05"/>
  <ellipse cx="400" cy="350" rx="180" ry="50" fill="{primary}" opacity="0.06"/>
</svg>''',
        
        "rainy": f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="500" viewBox="0 0 900 500">
  <defs>
    <linearGradient id="rainGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" style="stop-color:{primary};stop-opacity:0.2"/>
      <stop offset="100%" style="stop-color:{accent};stop-opacity:0.05"/>
    </linearGradient>
  </defs>
  <rect fill="#0a0a1a" width="900" height="500"/>
  <rect fill="url(#rainGrad)" width="900" height="500"/>
  <!-- 雨滴 -->
  <line x1="150" y1="80" x2="145" y2="140" stroke="{primary}" stroke-width="2" opacity="0.3"/>
  <line x1="300" y1="120" x2="295" y2="180" stroke="{accent}" stroke-width="1.5" opacity="0.25"/>
  <line x1="450" y1="60" x2="445" y2="120" stroke="{primary}" stroke-width="2" opacity="0.35"/>
  <line x1="600" y1="100" x2="595" y2="160" stroke="{accent}" stroke-width="1.5" opacity="0.2"/>
  <line x1="750" y1="90" x2="745" y2="150" stroke="{primary}" stroke-width="2" opacity="0.3"/>
  <line x1="200" y1="200" x2="195" y2="260" stroke="{accent}" stroke-width="1.5" opacity="0.25"/>
  <line x1="500" y1="180" x2="495" y2="240" stroke="{primary}" stroke-width="2" opacity="0.3"/>
  <line x1="700" y1="220" x2="695" y2="280" stroke="{accent}" stroke-width="1.5" opacity="0.2"/>
</svg>''',
        
        "snowy": f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="500" viewBox="0 0 900 500">
  <defs>
    <radialGradient id="snowGrad" cx="50%" cy="30%" r="60%">
      <stop offset="0%" style="stop-color:{primary};stop-opacity:0.2"/>
      <stop offset="100%" style="stop-color:{primary};stop-opacity:0"/>
    </radialGradient>
  </defs>
  <rect fill="#0a0a1a" width="900" height="500"/>
  <rect fill="url(#snowGrad)" width="900" height="500"/>
  <!-- 雪花 -->
  <circle cx="150" cy="100" r="4" fill="{primary}" opacity="0.4"/>
  <circle cx="300" cy="150" r="3" fill="{accent}" opacity="0.35"/>
  <circle cx="450" cy="80" r="5" fill="{primary}" opacity="0.45"/>
  <circle cx="600" cy="130" r="3.5" fill="{accent}" opacity="0.3"/>
  <circle cx="750" cy="110" r="4.5" fill="{primary}" opacity="0.4"/>
  <circle cx="200" cy="250" r="3" fill="{accent}" opacity="0.3"/>
  <circle cx="500" cy="200" r="4" fill="{primary}" opacity="0.35"/>
  <circle cx="700" cy="280" r="3.5" fill="{accent}" opacity="0.25"/>
  <circle cx="350" cy="350" r="4" fill="{primary}" opacity="0.3"/>
</svg>''',
        
        "foggy": f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="500" viewBox="0 0 900 500">
  <defs>
    <linearGradient id="fogGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" style="stop-color:{primary};stop-opacity:0.15"/>
      <stop offset="50%" style="stop-color:{accent};stop-opacity:0.1"/>
      <stop offset="100%" style="stop-color:{primary};stop-opacity:0.05"/>
    </linearGradient>
  </defs>
  <rect fill="#0a0a1a" width="900" height="500"/>
  <rect fill="url(#fogGrad)" width="900" height="500"/>
  <!-- 雾气层 -->
  <ellipse cx="450" cy="200" rx="400" ry="60" fill="{primary}" opacity="0.06"/>
  <ellipse cx="300" cy="300" rx="350" ry="50" fill="{accent}" opacity="0.05"/>
  <ellipse cx="600" cy="400" rx="380" ry="55" fill="{primary}" opacity="0.04"/>
</svg>''',
        
        "stormy": f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="500" viewBox="0 0 900 500">
  <defs>
    <linearGradient id="stormGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:{primary};stop-opacity:0.25"/>
      <stop offset="100%" style="stop-color:{accent};stop-opacity:0.1"/>
    </linearGradient>
  </defs>
  <rect fill="#0a0a1a" width="900" height="500"/>
  <rect fill="url(#stormGrad)" width="900" height="500"/>
  <!-- 闪电 -->
  <polyline points="400,50 420,120 390,120 430,200" fill="none" stroke="{primary}" stroke-width="3" opacity="0.5"/>
  <polyline points="600,80 615,140 590,140 625,210" fill="none" stroke="{accent}" stroke-width="2" opacity="0.4"/>
  <!-- 乌云 -->
  <ellipse cx="350" cy="80" rx="150" ry="40" fill="{primary}" opacity="0.12"/>
  <ellipse cx="650" cy="100" rx="120" ry="35" fill="{accent}" opacity="0.1"/>
  <!-- 雨滴 -->
  <line x1="250" y1="150" x2="245" y2="200" stroke="{primary}" stroke-width="1.5" opacity="0.3"/>
  <line x1="500" y1="180" x2="495" y2="230" stroke="{accent}" stroke-width="1.5" opacity="0.25"/>
  <line x1="700" y1="160" x2="695" y2="210" stroke="{primary}" stroke-width="1.5" opacity="0.3"/>
</svg>''',
    }
    
    return bg_patterns.get(weather_type, bg_patterns["cloudy"])


def svg_to_data_uri(svg: str) -> str:
    """将SVG转换为data URI，用于CSS background-image"""
    import base64
    encoded = base64.b64encode(svg.encode('utf-8')).decode('ascii')
    return f"data:image/svg+xml;base64,{encoded}"


def get_weather_bg_css(weather_type: str, primary: str, accent: str) -> str:
    """
    获取天气背景的CSS样式（可用于HTML封面）
    
    Returns:
        CSS background属性值
    """
    svg = get_weather_bg_svg(weather_type, primary, accent)
    data_uri = svg_to_data_uri(svg)
    return f"background-image: url('{data_uri}'); background-size: cover;"


if __name__ == "__main__":
    # 测试：生成所有天气类型的SVG文件
    import os
    from pathlib import Path
    
    output_dir = Path(__file__).parent / "weather_bg_svgs"
    output_dir.mkdir(exist_ok=True)
    
    weather_types = {
        "sunny": ("#ff9500", "#ffd700"),
        "cloudy": ("#5b9bd5", "#87ceeb"),
        "rainy": ("#0288d1", "#29b6f6"),
        "snowy": ("#90caf9", "#bbdefb"),
        "foggy": ("#78909c", "#b0bec5"),
        "stormy": ("#7c4dff", "#b388ff"),
    }
    
    for wtype, (primary, accent) in weather_types.items():
        svg = get_weather_bg_svg(wtype, primary, accent)
        svg_path = output_dir / f"{wtype}.svg"
        svg_path.write_text(svg, encoding='utf-8')
        print(f"✅ {wtype}: {svg_path}")
    
    print(f"\n共生成 {len(weather_types)} 个SVG背景文件")
