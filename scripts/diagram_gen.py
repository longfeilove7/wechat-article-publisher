#!/usr/bin/env python3
"""文章流程图/思维导图生成器（Pillow 版）

从文章内容提取逻辑结构，直接生成 PNG 图片。
可嵌入公众号文章作为配图。
"""

import re
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def extract_steps(content):
    """从文章提取步骤/流程"""
    steps = []
    seen = set()
    # 找 "第X步"、"X."、"X、"、"步骤X" 格式
    patterns = [
        r'(?:第[一二三四五六七八九十\d]+步[：:]\s*)(.+)',       # 第一步：xxx
        r'(?:步骤[一二三四五六七八九十\d]+[：:]\s*)(.+)',       # 步骤一：xxx
        r'(?:Step\s*\d+[：:]\s*)(.+)',                         # Step 1：xxx
        r'(?:\d+)[\s、.．]\s+(.+)',                            # 1、xxx 或 1. xxx
    ]
    for line in content.split('\n'):
        line = line.strip()
        if len(line) < 5:
            continue
        for pat in patterns:
            m = re.match(pat, line, re.IGNORECASE)
            if m:
                txt = re.sub(r'[*`#\[\]()（）]', '', m.group(1).strip())[:30]
                if len(txt) > 4 and txt not in seen:
                    steps.append(txt)
                    seen.add(txt)
                break
    return steps[:8]


def extract_sections(content):
    """从文章提取大节标题"""
    sections = re.findall(r'^##\s+(.+)$', content, re.MULTILINE)
    return [re.sub(r'\*\*|\*|`|#', '', s).strip()[:25] for s in sections][:8]


def draw_flowchart(steps, title="流程图", width=700, theme="dark"):
    """绘制流程图"""
    if theme == "dark":
        bg, node_fill, outline, text_color, title_color, arrow_color = \
            "#0d1117", "#161b22", "#58a6ff", "#e6edf3", "#58a6ff", "#58a6ff"
    else:
        bg, node_fill, outline, text_color, title_color, arrow_color = \
            "#ffffff", "#f0f4f8", "#3b6dd8", "#1f2937", "#3b6dd8", "#3b6dd8"

    node_h, node_w, gap, pad = 48, 320, 26, 30
    total_h = pad * 2 + len(steps) * (node_h + gap) + 55
    img = Image.new("RGB", (width, total_h), bg)
    draw = ImageDraw.Draw(img)

    FONT_CANDIDATES = [
        "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/adobe-source-han-sans/SourceHanSansCN-Regular.otf",
        "/usr/share/fonts/noto-cjk/NotoSansCJK-DemiLight.ttc",
        "/usr/share/fonts/adobe-source-han-sans/SourceHanSansCN-Light.otf",
        "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
    ]
    font = tf = None
    for fc in FONT_CANDIDATES:
        try:
            font = ImageFont.truetype(fc, 14)
            tf = ImageFont.truetype(fc, 18)
            break
        except Exception:
            continue
    if font is None:
        font = tf = ImageFont.load_default()

    cx = width // 2
    # 标题
    bb = draw.textbbox((0, 0), title, font=tf)
    draw.text((cx - (bb[2] - bb[0]) // 2, 10), title, fill=title_color, font=tf)

    for i, step in enumerate(steps):
        y = pad + 45 + i * (node_h + gap)
        # 箭头
        if i > 0:
            draw.polygon([(cx, y - 3), (cx - 5, y - gap + 8), (cx + 5, y - gap + 8)], fill=arrow_color)
        # 节点
        x1, y1, x2, y2 = cx - node_w // 2, y, cx + node_w // 2, y + node_h
        draw.rounded_rectangle([x1, y1, x2, y2], radius=8, fill=node_fill, outline=outline, width=2)
        # 文字
        bb = draw.textbbox((0, 0), step, font=font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        draw.text((cx - tw // 2, y1 + (node_h - th) // 2), step, fill=text_color, font=font)

    return img


def draw_mindmap(sections, title="思维导图", width=800, theme="dark"):
    """绘制思维导图"""
    if theme == "dark":
        bg, center_fill, center_text, branch_fill, branch_text, line_color = \
            "#0d1117", "#58a6ff", "#ffffff", "#161b22", "#e6edf3", "#30363d"
    else:
        bg, center_fill, center_text, branch_fill, branch_text, line_color = \
            "#ffffff", "#3b6dd8", "#ffffff", "#f0f4f8", "#1f2937", "#dee2e6"

    n = len(sections)
    if n == 0:
        return None

    FONT_CANDIDATES = [
        "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/adobe-source-han-sans/SourceHanSansCN-Regular.otf",
        "/usr/share/fonts/noto-cjk/NotoSansCJK-DemiLight.ttc",
        "/usr/share/fonts/adobe-source-han-sans/SourceHanSansCN-Light.otf",
        "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
    ]
    font = cf = None
    for fc in FONT_CANDIDATES:
        try:
            font = ImageFont.truetype(fc, 13)
            cf = ImageFont.truetype(fc, 17)
            break
        except Exception:
            continue
    if font is None:
        font = cf = ImageFont.load_default()

    # 计算布局
    cx, cy = width // 2, 200
    radius = 180
    total_h = 420
    img = Image.new("RGB", (width, total_h), bg)
    draw = ImageDraw.Draw(img)

    # 中心节点
    cr = 55
    draw.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=center_fill, outline=center_fill)
    bb = draw.textbbox((0, 0), title[:8], font=cf)
    tw = bb[2] - bb[0]
    draw.text((cx - tw // 2, cy - 10), title[:8], fill=center_text, font=cf)

    # 分支节点
    import math
    for i, sec in enumerate(sections):
        angle = -math.pi / 2 + (2 * math.pi * i / n)
        bx = cx + int(radius * math.cos(angle))
        by = cy + int(radius * math.sin(angle))
        # 连线
        draw.line([(cx, cy), (bx, by)], fill=line_color, width=2)
        # 节点
        bw, bh = 110, 32
        draw.rounded_rectangle([bx - bw // 2, by - bh // 2, bx + bw // 2, by + bh // 2],
                               radius=6, fill=branch_fill, outline=center_fill, width=2)
        bb = draw.textbbox((0, 0), sec, font=font)
        tw = bb[2] - bb[0]
        draw.text((bx - tw // 2, by - 7), sec, fill=branch_text, font=font)

    return img


def generate_diagram_image(content, title, output_path=None, theme="dark"):
    """分析文章，选择图表类型，生成图片"""
    steps = extract_steps(content)
    sections = extract_sections(content)

    if len(steps) >= 3:
        img = draw_flowchart(steps, f"{title[:10]} 使用流程", theme=theme)
        chart_type = "flowchart"
    elif len(sections) >= 3:
        img = draw_mindmap(sections, title[:8], theme=theme)
        chart_type = "mindmap"
    else:
        return None, None

    if img and output_path:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        img.save(str(output_path), "PNG")

    return img, chart_type


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python diagram_gen.py <markdown文件> [theme]")
        sys.exit(1)

    path = Path(sys.argv[1])
    theme = sys.argv[2] if len(sys.argv) > 2 else "dark"
    content = path.read_text(encoding="utf-8")
    lines = content.split("\n")
    title = lines[0].replace("# ", "").strip()
    body = "\n".join(lines[1:])

    out = path.parent / f"{path.stem}-diagram.png"
    img, ctype = generate_diagram_image(body, title, out, theme)
    if img:
        print(f"类型: {ctype}")
        print(f"尺寸: {img.size}")
        print(f"已保存: {out}")
    else:
        print("无法提取足够的图表数据")
