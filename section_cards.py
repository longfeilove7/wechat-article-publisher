#!/usr/bin/env python3
"""文章可视化摘要卡片生成器 (html-ppt-skill 风格)

为文章每个小节生成 PPT 风格的 HTML 卡片，可截图作为配图。
参考 https://github.com/lewislulu/html-ppt-skill 的理念。
"""

import re
import html as html_mod
from pathlib import Path


# 主题配色
THEMES = {
    "tech-blue":    {"bg": "#0d1117", "fg": "#58a6ff", "accent": "#79c0ff", "card": "#161b22", "border": "#30363d"},
    "tech-cyan":    {"bg": "#0a192f", "fg": "#64ffda", "accent": "#8892b0", "card": "#112240", "border": "#233554"},
    "clean-white":  {"bg": "#ffffff", "fg": "#1a1a2e", "accent": "#4361ee", "card": "#f8f9fa", "border": "#dee2e6"},
    "warm-sunset":  {"bg": "#1a1a2e", "fg": "#f72585", "accent": "#7209b7", "card": "#16213e", "border": "#0f3460"},
    "nature-green": {"bg": "#1b4332", "fg": "#95d5b2", "accent": "#74c69d", "card": "#2d6a4f", "border": "#40916c"},
    "classic-red":  {"bg": "#2b2d42", "fg": "#ef233c", "accent": "#d90429", "card": "#3a3d5c", "border": "#8d99ae"},
}

# 布局类型
LAYOUT_FLOW = "flow"        # 流程图（步骤1→2→3）
LAYOUT_COMPARE = "compare"  # 对比型（A vs B）
LAYOUT_GRID = "grid"        # 网格型（并列要点）
LAYOUT_RADIAL = "radial"    # 放射型（中心主题）


def detect_layout(sections):
    """检测最佳布局类型"""
    total = len(sections)
    if total <= 2:
        return LAYOUT_COMPARE
    elif total <= 5:
        return LAYOUT_GRID
    else:
        return LAYOUT_FLOW


def split_sections(content):
    """将文章按 ## 级标题分割成小节"""
    lines = content.split('\n')
    sections = []
    current_title = "引言"
    current_body = []
    
    for line in lines:
        stripped = line.strip()
        # 只检测 ## 级标题（大节）
        if re.match(r'^##\s+', stripped):
            if current_body:
                text = '\n'.join(current_body).strip()
                if len(text) > 20:  # 跳过太短的小节
                    sections.append({"title": current_title, "body": text})
            current_title = re.sub(r'^#+\s*', '', stripped)
            current_body = []
        else:
            current_body.append(line)
    
    if current_body:
        text = '\n'.join(current_body).strip()
        if len(text) > 20:
            sections.append({"title": current_title, "body": text})
    
    # 过滤"引言"：如果它只是标题+引导语，跳过
    filtered = []
    skip_intro_words = ['关注我', '点击上方', '获取更多', '👆', '干货']
    for sec in sections:
        if sec["title"] == "引言":
            body = sec["body"]
            # 如果引言内容全是引导语/空行，跳过
            clean_body = re.sub(r'!\[.*?\]\(.*?\)', '', body)  # 去掉图片
            clean_body = '\n'.join(l for l in clean_body.split('\n') if l.strip())
            if len(clean_body) < 30 or all(any(w in l for w in skip_intro_words) for l in clean_body.split('\n') if l.strip()):
                continue
        filtered.append(sec)
    
    return filtered


def extract_key_points(body, max_points=3):
    """从段落中提取关键要点 - 精简版，每条不超过25字"""
    lines = [l.strip() for l in body.split('\n') if l.strip()]
    skip = ['点击上方', '关注我', '获取更多', '👇', '👆', '在看', '转发']
    
    # 收集候选句子
    candidates = []
    for line in lines:
        clean = re.sub(r'[*`#\[\]()（）]', '', line)
        sents = re.split(r'[。！？]', clean)
        for s in sents:
            s = s.strip()
            if 6 < len(s) < 40 and not any(k in s for k in skip):
                candidates.append(s)
    
    # 评分：含数字/核心动词优先
    scored = []
    for s in candidates:
        score = 0
        if re.search(r'\d', s): score += 2
        if '：' in s or ':' in s: score += 1
        if any(w in s for w in ['是', '可以', '需要', '使用', '支持', '建议', '核心', '重要', '免费', '开源']):
            score += 1
        scored.append((score, s))
    
    scored.sort(key=lambda x: -x[0])
    
    # 去重（去掉被长句包含的短句）
    points = []
    for _, s in scored:
        if not any(s in p for p in points):
            points.append(s)
        if len(points) >= max_points:
            break
    
    # 截断到25字以内
    points = [p[:25] + '…' if len(p) > 25 else p for p in points]
    
    if len(points) < 2:
        for s in candidates:
            if s not in points:
                points.append(s[:25])
            if len(points) >= max_points:
                break
    
    return points


def generate_card_html(section, index, theme, total, palette=None):
    """生成小节的彩色圆角框摘要卡片 - 仅替换外框颜色，内部样式不变"""
    t = THEMES[theme]
    title = html_mod.escape(section["title"][:20])
    points = extract_key_points(section["body"])
    
    # 原有标签样式完全不变
    items = ""
    for p in points:
        escaped = html_mod.escape(p)
        items += f'<span style="display:inline-block;margin:2px 4px;padding:3px 10px;color:#333333;font-size:13px;">✦ {escaped}</span>'
    
    # 使用动态配色或默认彩虹渐变色
    if palette:
        primary = palette.get("primary", "#00d4ff")
        accent = palette.get("accent", "#ffd700")
        gradient = palette.get("gradient", ["#00ffff", "#0047ff", "#ff00ff", "#ffd700"])
        glow = palette.get("glow", "rgba(0,71,255,0.15)")
        # 从渐变中随机选择一个颜色作为左边框
        import random
        rng = random.Random(index * 7 + total * 13)
        rc = rng.choice(gradient)
        gradient_str = ",".join(gradient)
    else:
        # 默认彩虹渐变色
        rainbow_colors = [
            "#00ffff",  # 青
            "#0047ff",  # 蓝
            "#ff00ff",  # 品红
            "#ff7a00",  # 橙
            "#ffd700",  # 金
            "#00ff8c",  # 绿
        ]
        import random
        rng = random.Random(index * 7 + total * 13)
        rc = rng.choice(rainbow_colors)
        glow = "rgba(0,71,255,0.15)"
        gradient_str = f"{rc},#0047ff,#ff00ff"
    
    # 霓虹发光边框 + 渐变效果
    card = f'''<div style="margin:1em 0;padding:0.8em 1em;background:linear-gradient(135deg,rgba(240,244,255,0.9),rgba(230,238,255,0.95)) padding-box,linear-gradient(90deg,{gradient_str}) border-box;border:2px solid transparent;border-left:4px solid {rc};border-radius:12px;box-shadow:0 4px 20px {glow},0 0 10px {rc}40;">
        <div style="font-size:13px;color:{rc};margin-bottom:0.5em;font-weight:700;">📌 本节要点</div>
        <div style="line-height:2;">{items}</div>
    </div>'''
    
    return card


def generate_all_cards(content, title="", theme="tech-blue", palette=None):
    """为文章所有小节生成卡片，返回 {章节标题: 卡片HTML} 的字典"""
    sections = split_sections(content)
    if not sections:
        return {}
    
    sections = sections[:8]
    cards = {}
    for i, section in enumerate(sections):
        cards[section["title"]] = generate_card_html(section, i, theme, len(sections), palette)
    
    return cards


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("用法: python section_cards.py <markdown文件> [theme]")
        print("主题: tech-blue, tech-cyan, clean-white, warm-sunset, nature-green, classic-red")
        sys.exit(1)
    
    path = Path(sys.argv[1])
    theme = sys.argv[2] if len(sys.argv) > 2 else "tech-blue"
    
    content = path.read_text(encoding='utf-8')
    lines = content.split('\n')
    title = lines[0].replace('# ', '').strip()
    
    sections = split_sections(content)
    print(f"标题: {title}")
    print(f"小节数: {len(sections)}")
    print(f"主题: {theme}")
    for i, s in enumerate(sections):
        points = extract_key_points(s["body"])
        print(f"\n  PART {i+1}: {s['title']}")
        for p in points[:3]:
            print(f"    • {p}")
