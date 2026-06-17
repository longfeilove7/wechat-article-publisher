#!/usr/bin/env python3
"""
动态配色封面图生成器
根据天气+时间生成带配色的封面图（HTML → 截图）
"""

import sys
import json
from pathlib import Path

# 导入天气配色模块
sys.path.insert(0, str(Path(__file__).parent))
from weather import get_weather_style
from cover_bg_gen import get_weather_bg_svg, svg_to_data_uri


def generate_cover_html(title: str, subtitle: str, style: dict, use_svg_bg: bool = True) -> str:
    """
    生成封面图 HTML
    
    Args:
        title: 主标题
        subtitle: 副标题/日期
        style: get_weather_style() 返回的完整样式信息
        use_svg_bg: 是否使用SVG背景纹理（更丰富），否则使用CSS渐变
    """
    cs = style["color_scheme"]
    weather = style["weather"]
    icon = style["weather_icon"]
    time_name = style["time_name"]
    
    primary = cs.get("primary", "#00d4ff")
    accent = cs.get("accent", "#0047ff")
    name = cs.get("name", "赛博青")
    
    weather_type = weather.get("type", "cloudy")
    
    # 温度范围显示
    temp = weather.get("temp", 22)
    temp_min = weather.get("temp_min", temp)
    temp_max = weather.get("temp_max", temp)
    if temp_min != temp_max:
        temp_display = f"{temp_min}°C ~ {temp_max}°C"
    else:
        temp_display = f"{temp}°C"
    
    # 根据天气类型选择背景纹理
    if use_svg_bg:
        # 使用SVG背景（更丰富的视觉效果）
        svg_bg = get_weather_bg_svg(weather_type, primary, accent)
        bg_data_uri = svg_to_data_uri(svg_bg)
        bg_css = f"background-image: url('{bg_data_uri}'); background-size: cover;"
    else:
        # 使用CSS渐变（兼容性更好）
        bg_patterns = {
            "sunny": "radial-gradient(circle at 30% 20%, {p}22 0%, transparent 50%), radial-gradient(circle at 70% 80%, {a}22 0%, transparent 50%)",
            "cloudy": "radial-gradient(ellipse at 50% 0%, {p}18 0%, transparent 60%)",
            "rainy": "linear-gradient(180deg, {p}15 0%, {a}08 100%)",
            "snowy": "radial-gradient(circle at 50% 30%, {p}20 0%, transparent 60%)",
            "foggy": "linear-gradient(180deg, {p}10 0%, {a}15 100%)",
            "stormy": "linear-gradient(135deg, {p}20 0%, {a}25 100%)",
        }
        bg_pattern = bg_patterns.get(weather_type, bg_patterns["cloudy"]).format(p=primary, a=accent)
        bg_css = f"background: {bg_pattern};"
    
    return f'''<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{
  width: 900px;
  height: 500px;
  font-family: -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif;
  background: linear-gradient(135deg, #0a0a1a 0%, #1a1a2e 50%, #0d0d2b 100%);
  overflow: hidden;
  position: relative;
}}
.bg-pattern {{
  position: absolute;
  inset: 0;
  {bg_css}
  z-index: 1;
}}
.grid {{
  position: absolute;
  inset: 0;
  background-image: 
    linear-gradient({primary}08 1px, transparent 1px),
    linear-gradient(90deg, {primary}08 1px, transparent 1px);
  background-size: 40px 40px;
  z-index: 2;
}}
.content {{
  position: relative;
  z-index: 10;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  height: 100%;
  padding: 40px 60px;
  text-align: center;
}}
.weather-badge {{
  position: absolute;
  top: 24px;
  right: 24px;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 16px;
  background: {primary}22;
  border: 1px solid {primary}44;
  border-radius: 20px;
  font-size: 14px;
  color: {primary};
}}
.title {{
  font-size: 42px;
  font-weight: 900;
  color: #ffffff;
  line-height: 1.3;
  margin-bottom: 16px;
  text-shadow: 0 0 30px {primary}44;
}}
.title .highlight {{
  background: linear-gradient(135deg, {primary}, {accent});
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}}
.subtitle {{
  font-size: 18px;
  color: #a0a0b8;
  letter-spacing: 2px;
  margin-bottom: 24px;
}}
.divider {{
  width: 80px;
  height: 3px;
  background: linear-gradient(90deg, {primary}, {accent});
  border-radius: 2px;
  margin-bottom: 20px;
}}
.author {{
  font-size: 14px;
  color: #666680;
  letter-spacing: 1px;
}}
.color-strip {{
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: linear-gradient(90deg, {primary}, {accent}, {primary});
}}
.corner {{
  position: absolute;
  width: 60px;
  height: 60px;
  border: 2px solid {primary}33;
}}
.corner-tl {{ top: 16px; left: 16px; border-right: none; border-bottom: none; }}
.corner-tr {{ top: 16px; right: 16px; border-left: none; border-bottom: none; }}
.corner-bl {{ bottom: 16px; left: 16px; border-right: none; border-top: none; }}
.corner-br {{ bottom: 16px; right: 16px; border-left: none; border-top: none; }}
</style>
</head>
<body>
<div class="bg-pattern"></div>
<div class="grid"></div>
<div class="corner corner-tl"></div>
<div class="corner corner-tr"></div>
<div class="corner corner-bl"></div>
<div class="corner corner-br"></div>
<div class="weather-badge">
  <span style="font-size:20px;">{icon}</span>
  <span>{weather.get("desc", "多云")} {temp_display} · {time_name}</span>
</div>
<div class="content">
  <div class="title">{title}</div>
  <div class="divider"></div>
  <div class="subtitle">{subtitle}</div>
  <div class="author">攀岩者 · AI学习笔记</div>
</div>
<div class="color-strip"></div>
</body>
</html>'''


def generate_cover_image(title: str, subtitle: str, output_path: str, city: str = None) -> str:
    """
    生成封面图（HTML → PNG 截图）
    
    Args:
        title: 主标题
        subtitle: 副标题
        output_path: 输出路径
        city: 城市（None则自动IP定位）
    
    Returns:
        输出文件路径
    """
    style = get_weather_style(city)
    html = generate_cover_html(title, subtitle, style)
    
    # 保存 HTML
    html_path = output_path.replace(".png", ".html")
    Path(html_path).write_text(html, encoding="utf-8")
    
    # 用 playwright 截图（如果有）
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 900, "height": 500})
            page.goto(f"file://{html_path}")
            page.screenshot(path=output_path)
            browser.close()
        print(f"[封面图] 已生成: {output_path}")
        return output_path
    except ImportError:
        print(f"[封面图] playwright 未安装，仅生成 HTML: {html_path}")
        return html_path
    except Exception as e:
        print(f"[封面图] 截图失败: {e}，仅生成 HTML: {html_path}")
        return html_path


def preview_all_schemes():
    """预览所有24种配色方案的封面"""
    from weather import load_color_config, WEATHER_NAMES
    
    config = load_color_config()
    palettes = config.get("palettes", {})
    
    time_names = {
        "morning": "早课",
        "noon": "午课",
        "evening": "晚课",
        "night": "夜间",
    }
    
    output_dir = Path(__file__).parent / "cover_preview"
    output_dir.mkdir(exist_ok=True)
    
    for key, palette in palettes.items():
        weather_type, time_period = key.split("-")
        weather_name = WEATHER_NAMES.get(weather_type, weather_type)
        time_name = time_names.get(time_period, time_period)
        
        # 构造模拟 style
        primary = palette.get("primary", "#00d4ff")
        accent = palette.get("accent", "#0047ff")
        
        style = {
            "weather": {"type": weather_type, "temp": "22", "desc": weather_name, "city": "预览"},
            "time_period": time_period,
            "time_name": time_name,
            "weather_icon": {"sunny":"☀️","cloudy":"⛅","rainy":"🌧️","snowy":"❄️","foggy":"🌫️","stormy":"⛈️"}.get(weather_type, "⛅"),
            "color_scheme": {
                "name": palette.get("name", key),
                "primary": primary,
                "accent": accent,
                "gradient": f"linear-gradient(135deg, {primary}, {accent})",
            },
        }
        
        title = f"DayXX——{time_name} 示例标题"
        subtitle = f"配色方案：{palette.get('name', key)}"
        
        html = generate_cover_html(title, subtitle, style)
        html_path = output_dir / f"cover_{key}.html"
        html_path.write_text(html, encoding="utf-8")
        print(f"  ✅ {key}: {palette.get('name', key)} → {html_path}")
    
    print(f"\n共生成 {len(palettes)} 个预览封面，目录: {output_dir}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--preview-all":
        preview_all_schemes()
    elif len(sys.argv) >= 3:
        title = sys.argv[1]
        subtitle = sys.argv[2]
        output = sys.argv[3] if len(sys.argv) > 3 else "/tmp/cover.png"
        city = sys.argv[4] if len(sys.argv) > 4 else None
        generate_cover_image(title, subtitle, output, city)
    else:
        print("用法:")
        print("  python3 cover_gen.py '标题' '副标题' [输出路径] [城市]")
        print("  python3 cover_gen.py --preview-all")
