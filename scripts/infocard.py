#!/usr/bin/env python3
"""文章信息摘要卡片生成器

为公众号文章生成精美的信息摘要卡片（HTML），插入到文章开头。
参考 infocard 技能的理念：先看概览再决定读不读。
"""

import re
import html as html_mod
from pathlib import Path


def extract_summary(content, title, max_points=5):
    """从文章内容中提取关键要点"""
    # 移除已有图片和标题
    clean = re.sub(r'!\[.*?\]\(.*?\)', '', content)
    lines = [l.strip() for l in clean.split('\n') if l.strip() and not l.startswith('#')]
    
    # 跳过引导语和互动区
    SKIP_PHRASES = ['点击上方', '关注我', '获取更多', '点个「在看」', '转发给朋友', 
                    '关注我，获取', '👆', '👇', '干货内容']
    
    # 提取要点：按段落分割，找关键句子
    paragraphs = []
    for line in lines:
        if any(phrase in line for phrase in SKIP_PHRASES):
            continue
        sents = re.split(r'[。！？]', line)
        for s in sents:
            s = s.strip()
            if 10 < len(s) < 80:
                paragraphs.append(s)
    
    # 选择最有信息量的句子
    points = []
    seen_words = set()
    for sent in paragraphs:
        # 跳过太泛的句子
        if any(w in sent for w in ['也许', '其实', '不过', '一样', '那么', '一样']):
            continue
        # 提取核心词
        words = set(re.findall(r'[\u4e00-\u9fff]{2,4}', sent))
        new_words = words - seen_words
        if len(new_words) >= 2:
            points.append(sent)
            seen_words.update(new_words)
        if len(points) >= max_points:
            break
    
    # 如果要点不够，补充
    if len(points) < 3:
        for sent in paragraphs:
            if sent not in points:
                points.append(sent)
            if len(points) >= max_points:
                break
    
    # 计算文章长度
    char_count = len(clean)
    if char_count < 500:
        length_label = "短文"
    elif char_count < 1500:
        length_label = "中等"
    elif char_count < 3000:
        length_label = "长文"
    else:
        length_label = "深度长文"
    
    # 估计阅读时间
    read_time = max(1, char_count // 400)
    
    return {
        "title": title,
        "points": points[:max_points],
        "char_count": char_count,
        "read_time": read_time,
        "length_label": length_label,
    }


def generate_infocard_html(summary: dict, color: str = "#1a5276", accent: str = "#2e86c1", palette: dict = None) -> str:
    """生成信息摘要卡片HTML"""
    title = summary["title"]
    points_html = ""
    
    # 使用动态配色或默认配色
    if palette:
        primary = palette.get("primary", "#00d4ff")
        accent_color = palette.get("accent", "#ffd700")
        gradient = palette.get("gradient", ["#00ffff", "#0047ff", "#ff00ff", "#ffd700"])
        glow = palette.get("glow", "rgba(0,71,255,0.2)")
        gradient_str = ",".join(gradient)
    else:
        # 默认赛博虾配色
        primary = "#00d4ff"
        accent_color = "#ffd700"
        gradient = ["#00ffff", "#0047ff", "#ff00ff", "#ffd700"]
        glow = "rgba(0,71,255,0.2)"
        gradient_str = "#00ffff,#0047ff,#ff00ff,#ffd700"
    
    colors = ["#ff6b6b", "#ffd93d", "#6bcb77", "#4d96ff", "#ff6b6b"]
    for i, point in enumerate(summary["points"], 1):
        c = colors[(i - 1) % len(colors)]
        escaped = html_mod.escape(point)
        points_html += f'''
        <div style="display:flex;align-items:flex-start;margin:0.5em 0;">
            <span style="display:inline-flex;align-items:center;justify-content:center;
                min-width:22px;height:22px;border-radius:50%;background:{c};
                color:#fff;font-size:12px;font-weight:700;margin-right:10px;flex-shrink:0;">{i}</span>
            <span style="line-height:1.6;color:#2d3748;">{escaped}</span>
        </div>'''
    
    card_html = f'''<section style="margin:0 0 1.5em;border-radius:16px;overflow:hidden;
    box-shadow:0 8px 32px {glow},0 0 16px {glow};">
    <div style="background:linear-gradient(135deg,{gradient_str});padding:1.2em 1.5em;">
        <p style="margin:0;font-size:14px;color:rgba(255,255,255,0.95);letter-spacing:1px;text-indent:0;">📋 文章概览</p>
        <p style="margin:0.3em 0 0;font-size:20px;color:#fff;font-weight:700;letter-spacing:0.5px;text-indent:0;">{title}</p>
    </div>
    <div style="padding:1.2em 1.5em;background:linear-gradient(135deg,rgba(240,244,255,0.9),rgba(230,238,255,0.95)) padding-box,linear-gradient(90deg,{gradient_str}) border-box;border:2px solid transparent;border-left:3px solid {primary};border-right:3px solid {accent_color};">
        {points_html}
    </div>
    <div style="display:flex;justify-content:space-between;padding:0.8em 1.5em;
        background:linear-gradient(135deg,rgba(230,238,255,0.95),rgba(240,244,255,0.98)) padding-box,linear-gradient(90deg,{gradient[1]},{gradient[2]}) border-box;border-top:2px solid transparent;font-size:13px;color:#6b7280;">
        <span>📝 {summary["char_count"]} 字</span>
        <span>⏱ 约 {summary["read_time"]} 分钟阅读</span>
        <span>📑 {summary["length_label"]}</span>
    </div>
</section>'''
    
    return card_html


def add_infocard(html_content, title, color="#1a5276", accent="#2e86c1", palette=None):
    """在 HTML 内容开头插入信息卡片"""
    # 从 HTML 提取纯文本
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html_content, "html.parser")
    text = soup.get_text("\n", strip=True)
    
    summary = extract_summary(text, title)
    card = generate_infocard_html(summary, color, accent, palette)
    
    # 插入到主容器最前面
    main_section = soup.find("section")
    if main_section:
        card_soup = BeautifulSoup(card, "html.parser")
        main_section.insert(0, card_soup)
        return str(soup)
    
    return card + html_content


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("用法: python infocard.py <markdown文件>")
        sys.exit(1)
    
    path = Path(sys.argv[1])
    content = path.read_text(encoding='utf-8')
    lines = content.split('\n')
    title = lines[0].replace('# ', '').strip()
    body = '\n'.join(lines[1:])
    
    summary = extract_summary(body, title)
    print(f"标题: {summary['title']}")
    print(f"字数: {summary['char_count']}")
    print(f"阅读时间: {summary['read_time']}分钟")
    print(f"要点:")
    for i, p in enumerate(summary['points'], 1):
        print(f"  {i}. {p}")
