#!/usr/bin/env python3
"""Publish Markdown/URL articles to WeChat Official Account."""

from __future__ import annotations
import io

import argparse
from datetime import datetime
import json
import os
import re
import subprocess
import sys
import textwrap
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urljoin, urlparse

try:
    import markdown
    import requests
    import yaml
    from bs4 import BeautifulSoup
except Exception:
    markdown = None
    requests = None
    yaml = None
    BeautifulSoup = None

TOKEN_URL = "https://api.weixin.qq.com/cgi-bin/token"

# 添加 scripts 目录到 Python 路径（用于导入 weather, infocard, section_cards 等模块）
SCRIPTS_DIR = Path(__file__).parent.resolve()
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))
DRAFT_ADD_URL = "https://api.weixin.qq.com/cgi-bin/draft/add"
PUBLISH_SUBMIT_URL = "https://api.weixin.qq.com/cgi-bin/freepublish/submit"
PUBLISH_GET_URL = "https://api.weixin.qq.com/cgi-bin/freepublish/get"
MATERIAL_ADD_URL = "https://api.weixin.qq.com/cgi-bin/material/add_material"
UPLOADIMG_URL = "https://api.weixin.qq.com/cgi-bin/media/uploadimg"


class WeChatPublishError(RuntimeError):
    """Raised when WeChat API reports an error."""


@dataclass
class Article:
    title: str
    content: str
    source_url: str
    first_image_url: str
    digest: str


def ensure_dependencies() -> None:
    if not all([markdown, requests, yaml, BeautifulSoup]):
        raise RuntimeError(
            "依赖未安装。请先运行: python scripts/publish_wechat.py --install"
        )


def _hex_to_rgb(hex_color: str) -> tuple:
    """Convert hex color to (r, g, b) tuple."""
    h = hex_color.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def _relative_luminance(r: int, g: int, b: int) -> float:
    """Calculate relative luminance per WCAG 2.0."""
    rs, gs, bs = r / 255, g / 255, b / 255
    rs = rs / 12.92 if rs <= 0.03928 else ((rs + 0.055) / 1.055) ** 2.4
    gs = gs / 12.92 if gs <= 0.03928 else ((gs + 0.055) / 1.055) ** 2.4
    bs = bs / 12.92 if bs <= 0.03928 else ((bs + 0.055) / 1.055) ** 2.4
    return 0.2126 * rs + 0.7152 * gs + 0.0722 * bs


def _contrast_ratio(c1: str, c2: str) -> float:
    """Calculate contrast ratio between two hex colors."""
    r1, g1, b1 = _hex_to_rgb(c1)
    r2, g2, b2 = _hex_to_rgb(c2)
    l1 = _relative_luminance(r1, g1, b1)
    l2 = _relative_luminance(r2, g2, b2)
    lighter = max(l1, l2)
    darker = min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def _ensure_contrast(fg: str, bg: str = "#ffffff", min_ratio: float = 4.5) -> str:
    """Ensure foreground color has sufficient contrast against background.
    If contrast is too low, darken the color until it meets the threshold."""
    if fg.startswith("rgba") or fg.startswith("rgb"):
        return fg  # Skip non-hex colors
    ratio = _contrast_ratio(fg, bg)
    if ratio >= min_ratio:
        return fg
    # Darken the color by reducing RGB values
    r, g, b = _hex_to_rgb(fg)
    for step in range(50):
        r = max(0, r - 5)
        g = max(0, g - 5)
        b = max(0, b - 5)
        darkened = f"#{r:02x}{g:02x}{b:02x}"
        if _contrast_ratio(darkened, bg) >= min_ratio:
            return darkened
    return fg  # Fallback


def _darken(hex_color: str, factor: float = 0.25) -> str:
    """Darken a hex color by factor (0-1)."""
    if hex_color.startswith("rgba") or hex_color.startswith("rgb"):
        return hex_color
    r, g, b = _hex_to_rgb(hex_color)
    r = int(r * (1 - factor))
    g = int(g * (1 - factor))
    b = int(b * (1 - factor))
    return f"#{r:02x}{g:02x}{b:02x}"


def install_dependencies() -> None:
    req = Path(__file__).resolve().parent / "requirements.txt"
    if not req.exists():
        raise RuntimeError(f"未找到依赖文件: {req}")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", str(req)])


def slugify(text: str) -> str:
    t = re.sub(r"[^\w\u4e00-\u9fff-]+", "-", text.strip().lower())
    t = re.sub(r"-{2,}", "-", t).strip("-")
    return t or "wechat-article"


def trim_utf8_bytes(text: str, max_bytes: int) -> str:
    raw = (text or "").encode("utf-8")
    if len(raw) <= max_bytes:
        return text or ""
    return raw[:max_bytes].decode("utf-8", errors="ignore")


def decode_escaped_unicode(text: str) -> str:
    """Convert literal \\uXXXX sequences to real Unicode characters."""
    if not text or "\\u" not in text:
        return text or ""
    if not re.search(r"\\u[0-9a-fA-F]{4}", text):
        return text
    try:
        # 只处理真正的Unicode转义序列，不处理正常的中文文本
        # 使用re.sub逐个替换\\uXXXX为对应的Unicode字符
        def replace_unicode_escape(match):
            hex_str = match.group(1)
            return chr(int(hex_str, 16))
        
        return re.sub(r"\\u([0-9a-fA-F]{4})", replace_unicode_escape, text)
    except Exception:
        return text


def normalize_wechat_title(text: str) -> str:
    value = decode_escaped_unicode(text or "")
    value = re.sub(r"\s+", " ", value.strip())
    value = re.sub(r"^#+\s*", "", value)
    # Strip markdown bold/italic markers (e.g. **中秋残月** → 中秋残月)
    value = re.sub(r"^\*{1,3}(.+?)\*{1,3}$", r"\1", value.strip())
    value = re.sub(r"^_{1,3}(.+?)_{1,3}$", r"\1", value.strip())
    value = value.replace("\u201c", "\"").replace("\u201d", "\"").replace("\u2014", "-")
    # 标题按字符限制：64 个汉字以内（按 64 个字符处理）。
    value = value[:64].strip()
    return value or "未命名文章"


def is_url(input_value: str) -> bool:
    return bool(re.match(r"^https?://", input_value.strip(), re.I))


def load_config(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise RuntimeError(f"配置文件不存在: {path}")
    data = json.loads(path.read_text(encoding="utf-8"))

    # 支持两种结构：
    # 1) {"wechat": {...}}
    # 2) {"platforms": {"wechat": {...}}}
    if isinstance(data.get("wechat"), dict):
        return data
    if isinstance(data.get("platforms", {}).get("wechat"), dict):
        return {"wechat": data["platforms"]["wechat"]}

    raise RuntimeError("配置文件缺少 wechat 配置")


def parse_frontmatter(md_text: str) -> tuple[dict[str, Any], str]:
    text = decode_escaped_unicode(md_text).lstrip("\ufeff")
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) >= 3:
            try:
                frontmatter = yaml.safe_load(parts[1]) or {}
                return frontmatter, parts[2].strip()
            except Exception:
                pass
    return {}, text


def extract_title_from_md(md_text: str) -> str:
    text = decode_escaped_unicode(md_text).lstrip("\ufeff")
    match = re.search(r"^#\s+(.+)$", text, re.M)
    if match:
        return match.group(1).strip()

    for line in text.splitlines():
        s = re.sub(r"^#+\s*", "", line.strip())
        if s:
            return s[:64]
    return "未命名文章"


def first_markdown_image(md_text: str) -> str:
    match = re.search(r"!\[[^\]]*\]\(([^)]+)\)", md_text)
    return match.group(1).strip() if match else ""


def extract_from_markdown(path: Path, source_url_override: str = "") -> Article:
    md_text = decode_escaped_unicode(path.read_text(encoding="utf-8")).lstrip("\ufeff")
    frontmatter, body = parse_frontmatter(md_text)
    title = (frontmatter.get("title") or extract_title_from_md(body)).strip()[:64]
    source_url = (source_url_override or frontmatter.get("source_url") or "").strip()
    html_content = markdown_to_html(body)
    html_content = smart_split_paragraphs(html_content)
    
    # 智能选择和插入图片
    try:
        from smart_images import (
            analyze_article, find_image, extract_keywords,
            detect_color, split_paragraphs, _load_cache, _save_cache
        )
        
        # 检查原文中是否有显式的正文图片（排除封面图）
        # 封面图通常是第一张图片，正文图片是后续的图片
        md_images = re.findall(r'!\[.*?\]\(.*?\)', body)
        has_explicit_content_images = len(md_images) > 1  # 超过1张图片说明有正文图片
        
        if has_explicit_content_images:
            # 有显式正文图片：保留原始图片，不使用智能配图
            print(f"检测到{len(md_images)}张原始图片，保留原图不替换", file=sys.stderr)
            # 仍然需要处理HTML，但不移除图片
            soup = BeautifulSoup(html_content, "html.parser")
            # 只给图片添加样式，不移除它们
            for img in soup.find_all("img"):
                if not img.get("style"):
                    img["style"] = "max-width:100%;height:auto;display:block;margin:1em auto;border-radius:12px;border:1px solid #e2e8f0;box-shadow:0 2px 8px rgba(0,0,0,0.08);"
            html_content = str(soup)
        else:
            # 没有显式正文图片：使用智能配图系统
            # 移除原文中的旧图片（它们可能跟内容不匹配）
            soup = BeautifulSoup(html_content, "html.parser")
            for old_img in soup.find_all("img"):
                old_img.decompose()
            html_content = str(soup)
            
            # 重新解析 HTML（移除图片后）
            html_content = markdown_to_html(
                re.sub(r'!\[.*?\]\(.*?\)', '', body)  # 同时移除 markdown 图片
            )
            html_content = smart_split_paragraphs(html_content)
            
            # 判断文章类型：技术类不加段落配图，文学/散文类加配图
            tech_keywords = ['教程', '使用', '配置', '安装', '对比', '工具', '软件', '编程', 
                             '代码', '开发', 'API', '部署', '服务器', '数据库', '框架',
                             'KeePass', 'Linux', 'Windows', 'Python', 'Docker', 'Git']
            is_tech = any(kw in title for kw in tech_keywords) or \
                      any(kw in body[:500] for kw in tech_keywords)
            
            # 分析文章，获取配图方案
            analysis = analyze_article(title, body)
            
            if not is_tech:
                # 非技术类文章：插入段落配图
                paragraphs = split_paragraphs(body)
                p_tags = soup.find_all("p")
                used_urls = {analysis["cover"]["url"]}
                
                for img in analysis["body_images"]:
                    pos = img["position"]
                    if pos < len(p_tags) and img["url"] not in used_urls:
                        img_tag = soup.new_tag("img")
                        img_tag["src"] = img["url"]
                        img_tag["alt"] = img["keyword"]
                        img_tag["style"] = "max-width:100%;height:auto;display:block;margin:1em auto;border-radius:12px;border:1px solid #e2e8f0;box-shadow:0 2px 8px rgba(0,0,0,0.08);"
                        p_tags[pos].insert_before(img_tag)
                        used_urls.add(img["url"])
            
            html_content = str(soup)
    except Exception as e:
        print(f"智能图片插入失败: {e}", file=sys.stderr)
    
    plain = html_to_plain_text(html_content)
    digest = plain[:120]
    return Article(
        title=title or "未命名文章",
        content=html_content,
        source_url=source_url,
        first_image_url=first_markdown_image(body),
        digest=digest,
    )


def extract_from_url(url: str) -> Article:
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")
    title_node = (
        soup.select_one("#cb_post_title_url")
        or soup.find("h1")
        or soup.find("title")
    )
    title = title_node.get_text(strip=True)[:64] if title_node else "未命名文章"

    body_node = (
        soup.select_one("#cnblogs_post_body")
        or soup.find("article")
        or soup.find("main")
        or soup.find("div", class_=re.compile(r"content|article|post", re.I))
        or soup.body
    )
    if not body_node:
        raise RuntimeError("无法从网页提取正文")

    for tag in body_node.select("script,style,iframe,.ad,.ads,.advertisement,.comment"):
        tag.decompose()
    for img in body_node.find_all("img"):
        src = (img.get("src") or "").strip()
        if src:
            img["src"] = urljoin(url, src)
    for a in body_node.find_all("a"):
        href = (a.get("href") or "").strip()
        if href:
            a["href"] = urljoin(url, href)

    first_image_url = ""
    first_img = body_node.find("img")
    if first_img and first_img.get("src"):
        first_image_url = first_img["src"]

    html_content = str(body_node)
    plain = html_to_plain_text(html_content)
    digest = plain[:120]

    return Article(
        title=title,
        content=html_content,
        source_url=url,
        first_image_url=first_image_url,
        digest=digest,
    )


def is_probably_html(text: str) -> bool:
    sample = (text or "").strip()[:500].lower()
    return bool(
        re.search(r"<(article|section|div|p|h[1-6]|ul|ol|pre|table|img|blockquote)\b", sample)
    )


def markdown_to_html(text: str) -> str:
    text = decode_escaped_unicode(text or "")
    if is_probably_html(text):
        return text
    return markdown.markdown(
        text,
        extensions=["extra", "tables", "nl2br", "fenced_code", "codehilite"],
        output_format="html",
    )


def html_to_plain_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    txt = soup.get_text("\n", strip=True)
    txt = re.sub(r"\n+", "\n", txt)
    return txt


def smart_split_paragraphs(html_content: str) -> str:
    """智能分段：将长段落按内容逻辑拆分为多个段落。"""
    soup = BeautifulSoup(html_content, "html.parser")
    
    # 找到所有可能包含长文本的 p 标签
    for p in soup.find_all("p"):
        # 跳过已经分段的、包含图片的、或者是特殊元素的
        if p.find("img") or p.find("blockquote") or p.find("ul") or p.find("ol"):
            continue
        
        text = p.get_text(strip=True)
        # 如果段落太短（少于50个字符），不需要分段
        if len(text) < 50:
            continue
        
        # 如果段落包含多个句子（句号、问号、感叹号），尝试分段
        # 使用中文标点符号作为分隔点
        sentences = re.split(r'([。！？])', text)
        
        # 如果只有1-2个句子，不需要分段
        if len(sentences) <= 3:  # 包括分隔符本身
            continue
        
        # 重新组合句子，每2-3个句子组成一个段落
        new_paragraphs = []
        current_para = []
        sentence_count = 0
        
        for i, part in enumerate(sentences):
            if not part.strip():
                continue
            current_para.append(part)
            # 如果是标点符号，计数一个完整句子
            if part in ('。', '！', '？'):
                sentence_count += 1
                # 每2-3个句子组成一个新段落
                if sentence_count >= 2:
                    new_paragraphs.append(''.join(current_para))
                    current_para = []
                    sentence_count = 0
        
        # 处理剩余的内容
        if current_para:
            if new_paragraphs:
                # 如果已经有分段，将剩余内容添加到最后一个段落
                new_paragraphs[-1] += ''.join(current_para)
            else:
                # 如果没有分段，保持原样
                new_paragraphs.append(''.join(current_para))
        
        # 如果成功分段了，替换原段落
        if len(new_paragraphs) > 1:
            # 保留原段落的样式
            original_style = p.get("style", "")
            # 创建新的段落元素
            for j, para_text in enumerate(new_paragraphs):
                if j == 0:
                    # 第一个段落使用原段落
                    p.string = para_text
                else:
                    # 创建新段落
                    new_p = soup.new_tag("p")
                    new_p.string = para_text
                    if original_style:
                        new_p["style"] = original_style
                    p.insert_after(new_p)
                    p = new_p  # 更新指针到新段落
    
    return str(soup)


def _next_element_sibling(node):
    sibling = node.next_sibling
    while sibling is not None:
        name = getattr(sibling, "name", None)
        if name:
            return sibling
        if str(sibling).strip():
            return None
        sibling = sibling.next_sibling
    return None


def _normalize_wechat_dom(soup: BeautifulSoup) -> None:
    for list_node in soup.find_all(["ul", "ol"]):
        for child in list(list_node.contents):
            name = getattr(child, "name", None)
            if name == "li":
                continue
            text = str(child).strip() if not name else ""
            if text and text not in ("\n", "\r\n"):
                li = soup.new_tag("li")
                li.string = text
                child.replace_with(li)
            else:
                try:
                    child.extract()
                except Exception:
                    pass

    for li in soup.find_all("li"):
        txt = li.get_text(" ", strip=True)
        if not txt or txt in {"•", "-", "·"}:
            li.decompose()

    for pre in soup.find_all("pre"):
        code = pre.find("code")
        target = code if code else pre
        text = target.get_text() if target else ""
        if not text:
            continue
        text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\t", "    ")
        lines = [line.replace("\u00a0", " ").replace("\u3000", " ").rstrip() for line in text.split("\n")]
        cleaned = textwrap.dedent("\n".join(lines).strip("\n"))
        target.clear()
        target.append(cleaned)


def _enhance_reference_links(soup: BeautifulSoup) -> None:
    ref_keywords = ("参考资源", "相关链接", "references", "reference")
    for heading in soup.find_all(re.compile(r"^h[1-6]$")):
        title = heading.get_text(" ", strip=True).lower()
        if not any(k in title for k in ref_keywords):
            continue

        current_level = int(heading.name[1])
        node = heading.next_sibling
        while node is not None:
            if getattr(node, "name", None) and re.match(r"^h[1-6]$", node.name):
                next_level = int(node.name[1])
                if next_level <= current_level:
                    break

            anchors = node.find_all("a") if getattr(node, "find_all", None) else []
            for a in anchors:
                href = (a.get("href") or "").strip()
                if not href:
                    continue
                parent_text = a.parent.get_text(" ", strip=True) if a.parent else ""
                if href in parent_text:
                    continue
                url_anchor = soup.new_tag("a", href=href)
                url_anchor["style"] = "color:#576b95;text-decoration:underline;word-break:break-all;"
                url_anchor["target"] = "_blank"
                url_anchor.string = href
                tail = soup.new_tag("span")
                tail["style"] = "display:block;margin-top:2px;font-size:13px;line-height:1.6;color:#7a7a7a;"
                tail.append(url_anchor)
                a.insert_after(tail)
            node = node.next_sibling


def _style_code_blocks(soup: BeautifulSoup, template: str) -> None:
    """Style code blocks to look like professional code editors (dark theme)."""
    lang_names = {
        "bash": "Bash", "sh": "Shell", "shell": "Shell",
        "python": "Python", "py": "Python",
        "php": "PHP", "js": "JavaScript", "javascript": "JavaScript",
        "json": "JSON", "yaml": "YAML", "yml": "YAML",
        "html": "HTML", "css": "CSS", "sql": "SQL",
        "ruby": "Ruby", "go": "Go", "rust": "Rust",
        "java": "Java", "c": "C", "cpp": "C++",
        "batch": "Batch", "powershell": "PowerShell",
    }
    
    def _apply_code_style(container, pre_tag):
        """Apply code editor styling to a pre element."""
        code = pre_tag.find("code")
        code_text = code.get_text() if code else pre_tag.get_text()
        if not code_text.strip():
            return
        
        # Detect language
        lang = ""
        if code and code.get("class"):
            for cls in code["class"]:
                if cls.startswith("language-") or cls.startswith("lang-"):
                    lang = cls.split("-", 1)[1]
                    break
                elif cls in lang_names:
                    lang = cls
                    break
        
        display_lang = lang_names.get(lang.lower(), lang.upper() if lang else "")
        
        # Auto-detect language if not specified
        if not display_lang:
            lines = code_text.strip().split("\n")
            first_lines = [l.strip() for l in lines[:5] if l.strip()]
            if any(l.startswith(("$", "#", ">")) for l in first_lines):
                display_lang = "Terminal"
            elif any(l.startswith(("sudo", "curl", "wget", "apt", "yum", "dnf", "brew", "npm", "pip", "git", "wp ", "php ", "python")) for l in first_lines):
                display_lang = "Bash"
            elif any(l.startswith(("<!", "<html", "<div", "<section")) for l in first_lines):
                display_lang = "HTML"
            elif any(l.startswith(("{", "[")) or '":' in l for l in first_lines):
                display_lang = "JSON"
            else:
                display_lang = "Code"
        
        # Wrap in a styled container if not already wrapped
        if not container.get("class") or "codehilite" not in container.get("class", []):
            wrapper = soup.new_tag("div")
            wrapper["style"] = (
                "margin:1.2em 0;border-radius:12px;overflow:hidden;"
                "background:#1e1e1e;border:2px solid #333;"
                "box-shadow:0 4px 16px rgba(0,0,0,0.2);"
            )
            container = pre_tag.parent if pre_tag.parent else container
            if container.name != "div" or "codehilite" not in container.get("class", []):
                pre_tag.insert_before(wrapper)
                wrapper.append(pre_tag)
                container = wrapper
        
        container["style"] = (
            "margin:1.2em 0;border-radius:12px;overflow:hidden;"
            "background:#1e1e1e;border:2px solid #333;"
            "box-shadow:0 4px 16px rgba(0,0,0,0.2);"
        )
        
        # Create header bar
        header = soup.new_tag("div")
        header["style"] = (
            "display:flex;align-items:center;justify-content:space-between;"
            "padding:10px 16px;background:#2d2d2d;border-bottom:1px solid #404040;"
        )
        
        # Language label
        lang_span = soup.new_tag("span")
        lang_span["style"] = (
            "font-size:13px;color:#a0a0a0;font-family:Menlo,Monaco,'Courier New',monospace;"
            "letter-spacing:0.5px;"
        )
        lang_span.string = display_lang
        header.append(lang_span)
        
        # Decorative dots
        dots = soup.new_tag("span")
        dots["style"] = "display:flex;gap:6px;"
        for color in ["#ff5f56", "#ffbd2e", "#27c93f"]:
            dot = soup.new_tag("span")
            dot["style"] = (
                f"display:inline-block;width:10px;height:10px;border-radius:50%;"
                f"background:{color};"
            )
            dots.append(dot)
        header.append(dots)
        
        # Insert header before pre
        pre_tag.insert_before(header)
        
        # Style pre
        pre_tag["style"] = (
            "margin:0;padding:16px 18px;background:#1e1e1e;"
            "overflow-x:auto;white-space:pre;word-wrap:normal;"
            "border-left:4px solid #00bfff;"
        )
        
        # Style code
        if code:
            code["style"] = (
                "font-family:Menlo,Monaco,'Courier New','Source Code Pro',monospace;"
                "font-size:13px;line-height:1.8;color:#e0e0e0;"
                "background:transparent;padding:0;"
            )
            # Convert newlines to display:block spans for WeChat compatibility
            # WeChat strips <br/> inside <code> tags
            code_text = code.get_text()
            if '\n' in code_text:
                from bs4.element import NavigableString
                code.clear()
                for i, line in enumerate(code_text.split('\n')):
                    span = soup.new_tag('span')
                    span['style'] = 'display:block'
                    span.string = line if line else '\u00a0'
                    code.append(span)
    
    # Replace code blocks with WeChat-compatible section structure
    # WeChat strips <pre> and <code> tags, so we use <section> + <p>
    for code_block in soup.find_all("div", class_="codehilite"):
        pre = code_block.find("pre")
        if not pre:
            continue
        code = pre.find("code")
        code_text = code.get_text() if code else pre.get_text()
        if not code_text.strip():
            continue

        # Detect language
        lang = ""
        if code and code.get("class"):
            for cls in code["class"]:
                if cls.startswith("language-") or cls.startswith("lang-"):
                    lang = cls.split("-", 1)[1]
                    break
                elif cls in lang_names:
                    lang = cls
                    break
        display_lang = lang_names.get(lang.lower(), lang.upper() if lang else "")
        if not display_lang:
            lines = code_text.strip().split("\n")
            first_lines = [l.strip() for l in lines[:5] if l.strip()]
            if any(l.startswith(("$", "#", ">")) for l in first_lines):
                display_lang = "Terminal"
            elif any(l.startswith(("sudo", "curl", "wget", "apt", "yum", "dnf", "brew", "npm", "pip", "git", "wp ", "php ", "python")) for l in first_lines):
                display_lang = "Bash"
            elif any(l.startswith(("<!", "<html", "<div", "<section")) for l in first_lines):
                display_lang = "HTML"
            elif any(l.startswith(("{", "[")) or '":\'' in l for l in first_lines):
                display_lang = "JSON"
            else:
                display_lang = "Code"

        # Build section wrapper
        section = soup.new_tag("section")
        section["style"] = (
            "margin:1.2em 0;border-radius:8px;overflow:hidden;"
            "background:#1e1e1e;border:1px solid #333;"
        )

        # Header
        header = soup.new_tag("p")
        header["style"] = (
            "margin:0;padding:8px 12px;background:#2d2d2d;"
            "font-size:12px;color:#a0a0a0;"
            "font-family:Menlo,Monaco,'Courier New',monospace;"
        )
        header.string = display_lang
        section.append(header)

        # Code lines - each line as a separate <p>
        for line in code_text.strip().split("\n"):
            p = soup.new_tag("p")
            p["style"] = (
                "margin:0;padding:2px 12px;"
                "font-family:Menlo,Monaco,'Courier New','Source Code Pro',monospace;"
                "font-size:13px;line-height:1.8;color:#e0e0e0;"
                "background:#1e1e1e;white-space:pre-wrap;"
            )
            p.string = line if line else "\u00a0"
            section.append(p)

        # Replace the codehilite div with our section
        code_block.replace_with(section)
    
    # Process standalone pre/code blocks (not inside codehilite)
    for pre in soup.find_all("pre"):
        parent = pre.parent
        if parent and parent.get("class") and "codehilite" in parent.get("class", []):
            continue
        _apply_code_style(parent, pre)


def _style_info_cards(soup: BeautifulSoup, template: str) -> None:
    """Style key point cards with dark theme (single column)."""
    for bq in soup.find_all("blockquote"):
        text = bq.get_text(strip=True)
        if "上方" in text or "有用" in text:
            continue
        bq["style"] = (
            "margin:1.2em 0;padding:1.2em 1.5em;"
            "background:#f5f8ff;border:2px solid #3b6dd8;"
            "border-radius:12px;color:#1f2937;line-height:1.8;"
            "box-shadow:0 4px 16px rgba(59,109,216,0.15);"
        )
        # 确保段落文字颜色
        for p in bq.find_all("p"):
            p["style"] = (
                "margin:0.95em 0;line-height:1.92;font-size:16px;"
                "color:#333333;text-align:justify;letter-spacing:1.2px;text-indent:2em;"
            )
        for strong in bq.find_all("strong"):
            strong["style"] = "color:#1f2937;font-weight:700;"


def _style_key_value_pairs(soup: BeautifulSoup, template: str) -> None:
    """No-op — dark list styling disabled to avoid false positives.

    Previously applied #1e1e1e dark background to any <ul> containing <strong>,
    which incorrectly styled reading lists, recommendation lists, etc.
    Kept as no-op to preserve call site compatibility.
    """
    pass


def _style_lead_paragraph(soup: BeautifulSoup, template: str) -> None:
    for p in soup.find_all("p"):
        if p.find_parent(["li", "blockquote", "td", "th"]):
            continue
        text = p.get_text(" ", strip=True)
        if not text:
            continue
        if template == "viral":
            p["style"] = (
                "margin:1em 0;padding:0.88em 0.96em;background:#f5f8ff;border:1px solid #dce9ff;"
                "border-radius:8px;line-height:1.9;font-size:16px;color:#333333;text-indent:2em;"
                "box-shadow:0 2px 10px rgba(251,146,60,0.12);"
            )
        else:
            p["style"] = (
                "margin:1em 0;padding:0.75em 0.9em;background:#f8fafc;border:1px solid #edf2f7;"
                "border-radius:6px;line-height:1.9;font-size:16px;color:#243044;text-indent:2em;"
            )
        break


def _style_author_bio(soup: BeautifulSoup, template: str, primary: str = "#2457c5") -> None:
    """将作者简介段落包裹在圆角矩形框中"""
    author_paragraphs = []
    for p in soup.find_all("p"):
        if p.find_parent(["li", "blockquote", "td", "th", "section"]):
            continue
        text = p.get_text(" ", strip=True)
        if not text:
            continue
        # 检测作者简介段落（包含"作者"或"攀岩者"或"技术总监"）
        if any(kw in text for kw in ["作者：", "作者:", "攀岩者", "技术总监"]):
            author_paragraphs.append(p)
    
    if not author_paragraphs:
        return
    
    # 取最后一个作者段落及其后续段落（简介通常2段）
    last_author = author_paragraphs[-1]
    bio_paragraphs = [last_author]
    
    # 检查下一个兄弟段落是否也是简介的一部分（在移动之前检查）
    next_sibling = last_author.find_next_sibling("p")
    if next_sibling:
        next_text = next_sibling.get_text(" ", strip=True)
        # 如果下一个段落不以"下篇预告"、"明天"等开头，且不是很长，认为是简介续段
        skip_keywords = ["下篇预告", "明天", "明早", "明晚", "课后", "今日小结", "🚇"]
        if next_text and not any(kw in next_text for kw in skip_keywords) and len(next_text) < 200:
            bio_paragraphs.append(next_sibling)
    
    # 创建圆角矩形容器
    first_p = bio_paragraphs[0]
    container = soup.new_tag("div")
    container["style"] = (
        f"margin:24px 0;padding:16px 20px;"
        f"background:#f8fafc;border:1px solid #e2e8f0;border-radius:12px;"
    )
    
    # 将作者段落移入容器（先插入容器，再逐个移动段落）
    first_p.insert_before(container)
    for p in bio_paragraphs:
        # 去掉斜体样式，使用正常字体
        for em in p.find_all("em"):
            em.unwrap()
        # 设置段落样式
        p["style"] = (
            "margin:0.5em 0;line-height:1.8;font-size:14px;color:#4a5568;"
            "text-indent:0;text-align:left;"
        )
        container.append(p)


def _decorate_highlights(soup: BeautifulSoup, template: str) -> None:
    for p in soup.find_all("p"):
        text = p.get_text(" ", strip=True)
        if text not in ("看点：", "看点:"):
            continue
        if template == "viral":
            p["style"] = (
                "margin:0.95em 0 0.35em;display:inline-block;padding:0.24em 0.72em;"
                "font-size:14px;line-height:1.4;color:#2457c5;font-weight:700;"
                "background:#fff1f1;border-radius:999px;border:1px solid #ffcece;"
            )
        else:
            p["style"] = (
                "margin:0.95em 0 0.35em;display:inline-block;padding:0.22em 0.65em;"
                "font-size:14px;line-height:1.4;color:#2457c5;font-weight:700;"
                "background:#eef4ff;border-radius:999px;border:1px solid #dce9ff;"
            )

        next_block = _next_element_sibling(p)
        if next_block and next_block.name in ("ul", "ol"):
            if template == "viral":
                next_block["style"] = (
                    "margin:0.45em 0 1em;padding:0.78em 0.98em 0.78em 1.6em;line-height:1.85;"
                    "color:#2d3445;background:#f4f7ff;border-radius:8px;"
                    "border:1px solid #ffe3bf;box-shadow:0 2px 12px rgba(251,146,60,0.10);"
                )
            else:
                next_block["style"] = (
                    "margin:0.45em 0 1em;padding:0.75em 0.95em 0.75em 1.55em;line-height:1.82;"
                    "color:#2f3441;background:#f8fafc;border-radius:6px;border:1px solid #e8eef8;"
                )


def optimize_for_wechat_html(content_html: str, template: str = "standard", palette: dict = None) -> str:
    template = (template or "standard").strip().lower()
    soup = BeautifulSoup(content_html, "html.parser")
    for tag in soup.find_all(["script", "style"]):
        tag.decompose()

    # 删除所有独立分割线（<hr>标签），保留CHAPTER标题旁边的分割线
    for hr in soup.find_all("hr"):
        hr.decompose()

    _normalize_wechat_dom(soup)
    _enhance_reference_links(soup)
    _decorate_highlights(soup, template)

    first_h1 = soup.find("h1")
    if first_h1:
        first_h1.decompose()

    # 如果提供了配色方案，使用动态颜色；否则使用默认颜色
    if palette:
        primary = palette.get("primary", "#00d4ff")
        accent = palette.get("accent", "#ffd700")
        gradient = palette.get("gradient", ["#00ffff", "#0047ff", "#ff00ff", "#ffd700"])
        glow = palette.get("glow", "rgba(0,71,255,0.2)")
        text_accent = palette.get("text_accent", "#0047ff")
    else:
        # 默认赛博虾配色
        primary = "#00d4ff"
        accent = "#ffd700"
        gradient = ["#00ffff", "#0047ff", "#ff00ff", "#ffd700"]
        glow = "rgba(0,71,255,0.2)"
        text_accent = "#0047ff"

    for h2 in soup.find_all("h2"):
        if template == "viral":
            h2["style"] = (
                "margin:1.45em 0 0.72em;padding:0.46em 0.72em;font-size:1.2em;line-height:1.45;"
                "color:#1f2937;font-weight:700;background:#f5f8ff;border-left:4px solid #3b6dd8;border-radius:4px;"
            )
        else:
            # CHAPTER 风格：完全平面化，天气动态配色
            h2_text = h2.get_text(strip=True)
            h2.clear()
            # 动态颜色（对比度保障）
            safe_label = _ensure_contrast(_darken(primary, 0.1), "#ffffff", 3.0)
            safe_title = _ensure_contrast(text_accent, "#ffffff", 4.5)
            num_rgba = f"rgba({_hex_to_rgb(primary)[0]},{_hex_to_rgb(primary)[1]},{_hex_to_rgb(primary)[2]},0.4)"
            # 计算章节编号
            chapter_num = len([h for h in soup.find_all("h2")[:soup.find_all("h2").index(h2)+1]])
            # CHAPTER 标签 + 分割线（同一行）
            chapter_row = soup.new_tag("div")
            chapter_row["style"] = "display:flex;align-items:center;gap:16px;margin-bottom:8px;"
            chapter_label = soup.new_tag("span")
            chapter_label.string = "CHAPTER"
            chapter_label["style"] = f"font-size:11px;font-weight:400;letter-spacing:3px;text-transform:uppercase;color:{safe_label};white-space:nowrap;"
            chapter_row.append(chapter_label)
            chapter_line = soup.new_tag("span")
            chapter_line["style"] = f"flex:1;height:1px;background:{num_rgba};"
            chapter_row.append(chapter_line)
            h2.append(chapter_row)
            # 添加标题区（大数字+标题+副标题）
            title_row = soup.new_tag("div")
            title_row["style"] = "display:flex;align-items:stretch;gap:16px;margin-bottom:4px;flex-wrap:nowrap;"
            # 左侧大数字
            num_tag = soup.new_tag("span")
            num_tag.string = f"{chapter_num:02d}"
            num_tag["style"] = f"font-size:48px;font-weight:900;line-height:1;color:{num_rgba};font-style:italic;min-width:50px;"
            title_row.append(num_tag)
            # 右侧标题区（主标题+副标题垂直排列）
            right_col = soup.new_tag("div")
            right_col["style"] = "display:flex;flex-direction:column;justify-content:center;min-width:0;flex:1;"
            # 中文标题（天气强调色，已保障对比度）
            text_tag = soup.new_tag("span")
            text_tag.string = h2_text
            text_tag["style"] = f"font-size:22px;font-weight:700;color:{safe_title};line-height:1.4;"
            right_col.append(text_tag)
            # 英文副标题（动态灰色，基于primary色）
            # 根据主标题内容生成概括（不重复）
            en_cn_map = [
                ("回顾", "REVIEW", "知识回顾"),
                ("练习一", "PRACTICE", "扩写技巧"),
                ("练习二", "PRACTICE", "快速上手"),
                ("练习三", "PRACTICE", "自我诊断"),
                ("行动项", "ACTION", "动手实践"),
                ("深读", "DEEP READ", "延伸阅读"),
                ("预告", "PREVIEW", "明日预告"),
                ("总结", "SUMMARY", "核心总结"),
            ]
            en_text = "CHAPTER"
            cn_text = "章节内容"
            for keyword, en, cn in en_cn_map:
                if keyword in h2_text:
                    en_text = en
                    cn_text = cn
                    break
            subtitle_tag = soup.new_tag("span")
            subtitle_tag.string = f"{en_text} · {cn_text}"
            # 使用动态灰色：基于primary色降低饱和度和亮度
            subtitle_color = f"rgba({_hex_to_rgb(primary)[0]},{_hex_to_rgb(primary)[1]},{_hex_to_rgb(primary)[2]},0.5)"
            subtitle_tag["style"] = f"font-size:11px;font-weight:400;color:{subtitle_color};letter-spacing:1px;margin-top:4px;"
            right_col.append(subtitle_tag)
            title_row.append(right_col)
            h2.append(title_row)
            h2["style"] = ("margin:50px 0 32px;padding:0;text-indent:0;"
                "background:transparent;border:none;border-radius:0;box-shadow:none;")

    for p in soup.find_all("p"):
        if p.get_text(" ", strip=True) in ("看点：", "看点:"):
            continue
        # 清理段首多余空白（保证 CSS text-indent:2em 精确生效）
        # 同时清理 &nbsp;(\xa0)、全角空格(\u3000)、软连字符(\xad) 等
        for child in p.children:
            if isinstance(child, str):
                stripped = child.lstrip(' \t\n\r\xa0\u3000\xad\u200b\ufeff')
                if stripped != child:
                    child.replace_with(stripped)
            elif hasattr(child, 'string') and child.string:
                s = child.string
                ls = s.lstrip(' \t\n\r\xa0\u3000\xad\u200b\ufeff')
                if ls != s:
                    child.string = ls
                break  # 只处理第一个文本节点
            else:
                break
        # 图片段落：不缩进、居中
        if p.find("img"):
            p["style"] = (
                "margin:0.95em 0;line-height:1.92;font-size:16px;color:#333333;"
                "text-align:center;text-indent:0;"
            )
            continue
        else:
            p["style"] = (
                "margin:0.95em 0;line-height:1.92;font-size:16px;color:#333333;"
                "text-align:justify;letter-spacing:1.2px;text-indent:2em;"
            )

    list_style = (
        "margin:0.98em 0;padding:0.82em 1em 0.82em 1.62em;line-height:1.86;color:#2d3445;"
        "background:#fffdf8;border-radius:8px;border:1px solid #ffe8c4;"
        "box-shadow:0 2px 10px rgba(251,146,60,0.08);list-style-position:outside;"
    ) if template == "viral" else (
        "margin:0.95em 0;padding:0.75em 0.95em 0.75em 1.55em;line-height:1.8;color:#2f3441;"
        "background:#f8fafc;border-radius:6px;border:1px solid #edf2f7;list-style-position:outside;"
    )

    for ul in soup.find_all("ul"):
        ul["style"] = list_style + "list-style-type:disc;"
    for ol in soup.find_all("ol"):
        ol["style"] = list_style + "list-style-type:decimal;"
    for li in soup.find_all("li"):
        li["style"] = "margin:0.28em 0;font-size:16px;line-height:1.82;text-indent:0;"

    for a in soup.find_all("a"):
        if template == "viral":
            a["style"] = "color:#1f57c3;text-decoration:underline;word-break:break-all;"
        else:
            a["style"] = "color:#1f57c3;text-decoration:underline;word-break:break-all;"
        if a.get("href"):
            a["target"] = "_blank"

    for strong in soup.find_all("strong"):
        if template == "viral":
            strong["style"] = (
                "font-weight:700;color:#1f2937;background:transparent;padding:0 2px;border-radius:3px;"
            )
        else:
            strong["style"] = "font-weight:700;color:#1f2937;"

    for blockquote in soup.find_all("blockquote"):
        if template == "viral":
            blockquote["style"] = (
                "margin:1.1em 0;padding:0.82em 1.02em;border-left:4px solid #7aa2ff;"
                "background:#f4f7ff;color:#43506a;line-height:1.85;border-radius:6px;"
            )
        else:
            bq_border = primary if palette else "#7aa2ff"
            blockquote["style"] = (
                f"margin:1.1em 0;padding:1.2em 1.5em;border-left:4px solid {bq_border};"
                "background:#f4f7ff;color:#43506a;line-height:1.8;border-radius:8px;"
            )

    _style_code_blocks(soup, template)
    _style_info_cards(soup, template)
    _style_key_value_pairs(soup, template)
    _style_lead_paragraph(soup, template)
    _style_author_bio(soup, template, primary)
    body_html = "".join(str(node) for node in soup.contents)
    wrapper = (
        "<section style=\"margin:0 auto;max-width:690px;padding:0;"
        "font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','PingFang SC','Hiragino Sans GB','Microsoft YaHei',sans-serif;"
        "color:#1f2937;font-size:16px;line-height:1.9;\">"
        f"{body_html}"
        "</section>"
    )
    return wrapper


def add_header_card(content_html: str, title: str, category: str = "AI学习", 
                    reading_time: int = 5, topics: list = None, template: str = "standard") -> str:
    """添加顶部信息卡片（仅dark模板）"""
    if True:
        return content_html
    
    soup = BeautifulSoup(content_html, "html.parser")
    main_section = soup.find("section")
    if not main_section:
        return content_html
    
    topics_html = ""
    if topics:
        topics_html = " ".join([f'<span style="display:inline-block;margin:0 12px 8px 0;font-size:11px;font-weight:700;color:#2457c5;">#{t}</span>' for t in topics])
    
    card_html = f'''<section style="margin:0 0 1.5em;border-radius:12px;overflow:hidden;box-shadow:0 2px 16px rgba(0,0,0,0.08);border:1px solid #e8eef8;">
<div style="background:linear-gradient(135deg,#1a5276,#2e86c1);padding:1.2em 1.5em;">
<p style="margin:0;font-size:14px;color:rgba(255,255,255,0.8);letter-spacing:1px;text-indent:0;">📋 文章概览</p>
<p style="margin:0.3em 0 0;font-size:20px;color:#fff;font-weight:700;letter-spacing:0.5px;text-indent:0;text-shadow:0 2px 8px rgba(0,0,0,0.3);">{title}</p>
</div>
<div style="padding:1em 1.5em;background:#fff;">
<p style="margin:0 0 12px;font-size:10px;font-weight:800;letter-spacing:2.4px;text-transform:uppercase;color:#2457c5;">{category}</p>
<div style="display:flex;align-items:center;justify-content:space-between;">
<div style="flex:1;">{topics_html}</div>
<div style="width:56px;height:56px;line-height:56px;text-align:center;background:#2457c5;border-radius:10px;font-size:28px;font-weight:900;color:#fff;box-shadow:0 4px 12px rgba(36,87,197,0.3);">{reading_time}</div>
</div>
</div>
</section>'''
    
    card_soup = BeautifulSoup(card_html, "html.parser")
    for child in reversed(list(card_soup.children)):
        main_section.insert(0, child)
    
    return str(soup)


def add_wechat_lead_and_tail(content_html: str, title: str = "", template: str = "standard", palette: dict = None, skip_lead: bool = False) -> str:
    """在正文开头添加引导关注语，在文末添加互动引导。"""
    soup = BeautifulSoup(content_html, "html.parser")
    
    # 找到主容器 section
    main_section = soup.find("section")
    if not main_section:
        main_section = soup.new_tag("section")
        for child in list(soup.contents):
            main_section.append(child)
        soup.append(main_section)
    
    # 先移除已有的引导语（避免重复）——但保留天气 banner（含 min-height:140px）
    lead_text = "点击上方蓝字关注我"
    for child in list(main_section.children):
        text = child.get_text(" ", strip=True) if hasattr(child, "get_text") else ""
        # 跳过天气 banner
        child_str = str(child) if hasattr(child, "get_text") else ""
        if "min-height:140px" in child_str:
            continue
        if lead_text in text:
            child.decompose()
        # 也检查 blockquote 格式的引导语
        if hasattr(child, "name") and child.name == "blockquote":
            if lead_text in child.get_text():
                child.decompose()
    
    # 如果提供了配色方案，使用动态颜色；否则使用默认颜色
    if palette:
        primary = palette.get("primary", "#00d4ff")
        accent = palette.get("accent", "#ffd700")
        gradient = palette.get("gradient", ["#00ffff", "#0047ff", "#ff00ff", "#ffd700"])
        glow = palette.get("glow", "rgba(0,71,255,0.2)")
        text_accent = palette.get("text_accent", "#0047ff")
        gradient_str = ",".join(gradient)
    else:
        # 默认赛博虾配色
        primary = "#00d4ff"
        accent = "#ffd700"
        gradient = ["#00ffff", "#0047ff", "#ff00ff", "#ffd700"]
        glow = "rgba(0,71,255,0.2)"
        text_accent = "#0047ff"
        gradient_str = "#00ffff,#0047ff,#ff00ff,#ffd700"
    
    # 引导关注语（在正文开头）
    if not skip_lead:
        safe_lead = _ensure_contrast(text_accent, "#f5f8ff", 4.5)
        lead_html = f'''<section style="margin:1.2em 0;padding:1em 1.2em;background:linear-gradient(135deg,#f5f8ff,#eef4ff);border-radius:8px;border:1px solid #dce9ff;text-align:center;">
<p style="margin:0;font-size:15px;color:{safe_lead};font-weight:600;letter-spacing:0.5px;text-indent:0;">👆 点击上方蓝字关注我，获取更多干货</p>
</section>'''
        lead_soup = BeautifulSoup(lead_html, "html.parser")
        for child in reversed(list(lead_soup.children)):
            main_section.insert(0, child)
    
    # 移除已有的互动引导（全部移除，后面统一添加）
    tail_text = "如果觉得有用"
    for child in list(main_section.children):
        text = child.get_text(" ", strip=True) if hasattr(child, "get_text") else ""
        if tail_text in text:
            child.decompose()
    
    # 文末互动引导（统一带样式添加）
    else:
        # 天气配色tint
        pr, pg, pb = _hex_to_rgb(primary)
        icon_bg = f"#{(pr*1+232)//2:02x}{(pg*1+236)//2:02x}{(pb*1+241)//2:02x}"
        safe_label = _ensure_contrast(primary, "#f5f8ff", 4.5)
        tail_html = f'''<section style="margin:32px 0 16px;padding:24px 20px;background:#f5f8ff;border:1px solid #dce9ff;border-radius:16px;text-align:center;">
<p style="margin:0 0 20px;font-size:16px;color:#1f2937;font-weight:500;line-height:1.6;text-indent:0;">既然看到这里了，如果觉得有用，<br/>随手点个赞、推荐、转发三连吧</p>
<div style="display:flex;justify-content:center;gap:40px;margin-bottom:16px;">
<div style="text-align:center;">
<div style="width:48px;height:48px;line-height:48px;margin:0 auto 8px;background:{icon_bg};border-radius:50%;font-size:24px;">👍</div>
<p style="margin:0;font-size:12px;color:{safe_label};font-weight:600;">点赞</p>
</div>
<div style="text-align:center;">
<div style="width:48px;height:48px;line-height:48px;margin:0 auto 8px;background:{icon_bg};border-radius:50%;font-size:24px;">❤️</div>
<p style="margin:0;font-size:12px;color:{safe_label};font-weight:600;">推荐</p>
</div>
<div style="text-align:center;">
<div style="width:48px;height:48px;line-height:48px;margin:0 auto 8px;background:{icon_bg};border-radius:50%;font-size:24px;">🔄</div>
<p style="margin:0;font-size:12px;color:{safe_label};font-weight:600;">转发</p>
</div>
</div>
<p style="margin:0;font-size:10px;font-weight:700;letter-spacing:3px;color:rgba(74,85,104,0.4);text-indent:0;">THANKS FOR READING</p>
</section>'''
    tail_soup = BeautifulSoup(tail_html, "html.parser")
    for child in tail_soup.children:
        main_section.append(child)
    
    return str(soup)


def generate_cover_image(title: str, output_path: Path, content: str = "") -> Path | None:
    """生成封面图：根据文章标题+内容动态搜索匹配图片"""
    try:
        from PIL import Image, ImageDraw, ImageFont
    except Exception:
        return None

    cover_url = None
    
    # 检测文章类型
    tech_keywords = ['教程', '使用', '配置', '安装', '对比', '工具', '软件', '编程', 
                     '代码', '开发', 'API', '部署', '服务器', '数据库', '框架', '命令',
                     'WordPress', 'WP-CLI', 'Linux', 'Python', 'Docker', 'Git', 'CLI',
                     '终端', '命令行', 'Shell', 'Bash', 'PHP', 'MySQL']
    is_tech = any(kw in title for kw in tech_keywords) or any(kw in content[:500] for kw in tech_keywords)
    
    # 第一步：用标题关键词动态搜索 Pexels
    try:
        from smart_images import extract_keywords, ZH_EN, _search_pexels, _load_cache, _save_cache
        title_kws = extract_keywords(title + " " + content[:500], 5)
        cache = _load_cache()
        
        # 技术类文章：优先搜索代码/终端相关图片
        if is_tech:
            tech_search_terms = ["code editor", "terminal command", "programming laptop", 
                                 "developer workspace", "code screen", "server room",
                                 "dark code", "hacking", "cyber security"]
            for term in tech_search_terms:
                cache_key = f"pexels_cover_{term}"
                if cache_key in cache and cache[cache_key]:
                    cover_url = cache[cache_key][0]
                    break
                imgs = _search_pexels(term, 3)
                if imgs:
                    cache[cache_key] = imgs
                    _save_cache(cache)
                    cover_url = imgs[0]
                    break
        
        # 非技术类或技术类未找到：用关键词搜索
        if not cover_url:
            for kw in title_kws:
                if kw in ZH_EN:
                    en = ZH_EN[kw]
                    cache_key = f"pexels_cover_{kw}"
                    if cache_key in cache and cache[cache_key]:
                        cover_url = cache[cache_key][0]
                        break
                    imgs = _search_pexels(en, 3)
                    if imgs:
                        cache[cache_key] = imgs
                        _save_cache(cache)
                        cover_url = imgs[0]
                        break
        
        # 如果没匹配到，组合英文词搜索
        if not cover_url:
            en_words = [ZH_EN[kw] for kw in title_kws if kw in ZH_EN]
            if en_words:
                combined = " ".join(en_words[:2])
                imgs = _search_pexels(combined, 3)
                if imgs:
                    cover_url = imgs[0]
    except Exception as e:
        print(f"封面动态搜索失败: {e}", file=sys.stderr)
    
    # 第二步：静态库兜底
    if not cover_url:
        try:
            from smart_images import find_image, extract_keywords as ek, _load_cache as lc
            kws = ek(title + " " + content[:500], 3)
            cover_url, _ = find_image(kws, cache=lc())
        except Exception:
            pass
    
    # 第三步：如果找到了图片URL，下载并生成封面
    if cover_url and cover_url.startswith(("http://", "https://")):
        try:
            resp = requests.get(cover_url, timeout=15)
            if resp.status_code == 200:
                temp_path = output_path.parent / "temp_cover.jpg"
                with open(temp_path, "wb") as f:
                    f.write(resp.content)
                
                bg_img = Image.open(temp_path)
                bg_img = bg_img.resize((900, 383), Image.Resampling.LANCZOS)
                
                # 技术类文章：深色遮罩 + 代码风格
                if is_tech:
                    overlay = Image.new("RGBA", (900, 383), (17, 24, 39, 180))  # 深蓝黑
                else:
                    overlay = Image.new("RGBA", (900, 383), (0, 0, 0, 128))
                
                bg_img = bg_img.convert("RGBA")
                bg_img = Image.alpha_composite(bg_img, overlay)
                
                draw = ImageDraw.Draw(bg_img)
                FONT_CANDIDATES = [
                    "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc",
                    "/usr/share/fonts/adobe-source-han-sans/SourceHanSansCN-Regular.otf",
                    "/usr/share/fonts/noto-cjk/NotoSansCJK-DemiLight.ttc",
                    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
                ]
                font = None
                for c in FONT_CANDIDATES:
                    try:
                        font = ImageFont.truetype(c, 48)
                        break
                    except Exception:
                        continue
                if font is None:
                    font = ImageFont.load_default()
                
                clean = re.sub(r"\s+", " ", BeautifulSoup(title, "html.parser").get_text(" ", strip=True))
                line = clean[:20] + ("..." if len(clean) > 20 else "")
                bbox = draw.textbbox((0, 0), line, font=font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]
                x = (900 - text_width) // 2
                y = (383 - text_height) // 2
                
                # 技术类：添加代码风格装饰
                if is_tech:
                    # 顶部三色圆点
                    for i, color in enumerate(["#ff5f56", "#ffbd2e", "#27c93f"]):
                        r, g, b = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
                        draw.ellipse([30 + i*25, 20, 48 + i*25, 38], fill=(r, g, b))
                    # 底部蓝色线条
                    draw.rectangle([0, 375, 900, 383], fill=(59, 109, 216))
                
                # 文字阴影
                draw.text((x+2, y+2), line, fill=(0, 0, 0), font=font)
                draw.text((x, y), line, fill=(255, 255, 255), font=font)
                
                bg_img = bg_img.convert("RGB")
                bg_img.save(output_path, "JPEG", quality=92)
                temp_path.unlink(missing_ok=True)
                return output_path
        except Exception as e:
            print(f"封面图生成失败: {e}", file=sys.stderr)
    
    # 第四步：最终兜底 - 生成代码编辑器风格的封面
    width, height = 900, 383
    img = Image.new("RGB", (width, height))
    draw = ImageDraw.Draw(img)
    
    # 深色背景（类似代码编辑器）
    for y in range(height):
        # 从深蓝到深紫的渐变
        r = int(17 + (30 - 17) * y / height)
        g = int(24 + (30 - 24) * y / height)
        b = int(39 + (60 - 39) * y / height)
        draw.line([(0, y), (width, y)], fill=(r, g, b))
    
    # 顶部三色圆点（代码编辑器风格）
    for i, color in enumerate(["#ff5f56", "#ffbd2e", "#27c93f"]):
        cr, cg, cb = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
        draw.ellipse([30 + i*25, 20, 48 + i*25, 38], fill=(cr, cg, cb))
    
    # 底部蓝色装饰线
    draw.rectangle([0, 375, 900, 383], fill=(59, 109, 216))
    
    # 左侧代码行装饰：根据文章内容动态生成
    code_lines = []
    if is_tech:
        # 技术类文章：显示相关命令或代码片段
        if 'WordPress' in title or 'WP' in title:
            code_lines = ["$ wp --info", "OS: Linux 6.8", "PHP: 8.3.6", "WP-CLI: 2.11"]
        elif 'Docker' in title:
            code_lines = ["$ docker ps", "CONTAINER ID", "IMAGE: nginx", "STATUS: Up"]
        elif 'Python' in title:
            code_lines = ["$ python3 --version", "Python 3.11.0", "import os", "os.getcwd()"]
        elif 'Linux' in title or 'Shell' in title:
            code_lines = ["$ uname -a", "Linux 6.8.0", "cat /etc/os-release", "Ubuntu 24.04"]
        elif 'API' in title or '接口' in title:
            code_lines = ["GET /api/v1", "HTTP/1.1 200", "Content-Type: json", "Authorization: Bearer"]
        elif '数据库' in title or 'MySQL' in title:
            code_lines = ["$ mysql -u root", "SELECT * FROM", "WHERE id = 1", "ORDER BY date"]
        else:
            code_lines = ["$ cat config.yaml", "version: 1.0", "name: project", "debug: false"]
    else:
        # 非技术类文章：显示文章相关关键词
        kws = extract_keywords(title + " " + content[:300], 4)
        if kws:
            code_lines = [f"# {kw}" for kw in kws[:4]]
        else:
            code_lines = ["# 文章笔记", "# 阅读记录", "# 思考总结", "# 今日收获"]
    FONT_CANDIDATES = [
        "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/adobe-source-han-sans/SourceHanSansCN-Regular.otf",
        "/usr/share/fonts/noto-cjk/NotoSansCJK-DemiLight.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
    ]
    small_font = None
    for c in FONT_CANDIDATES:
        try:
            small_font = ImageFont.truetype(c, 18)
            break
        except Exception:
            continue
    if small_font:
        for i, line in enumerate(code_lines):
            y_pos = 100 + i * 30
            # 行号
            draw.text((30, y_pos), str(i+1), fill=(100, 100, 100), font=small_font)
            # 代码内容
            if line.startswith("$"):
                draw.text((60, y_pos), line, fill=(80, 250, 123), font=small_font)  # 绿色命令
            else:
                draw.text((60, y_pos), line, fill=(189, 147, 249), font=small_font)  # 紫色输出
    
    # 主标题
    FONT_CANDIDATES = [
        "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/adobe-source-han-sans/SourceHanSansCN-Regular.otf",
        "/usr/share/fonts/noto-cjk/NotoSansCJK-DemiLight.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
    ]
    font = None
    for c in FONT_CANDIDATES:
        try:
            font = ImageFont.truetype(c, 44)
            break
        except Exception:
            continue
    if font is None:
        font = ImageFont.load_default()
    
    clean = re.sub(r"\s+", " ", BeautifulSoup(title, "html.parser").get_text(" ", strip=True))
    line = clean[:20] + ("..." if len(clean) > 20 else "")
    bbox = draw.textbbox((0, 0), line, font=font)
    text_width = bbox[2] - bbox[0]
    x = (900 - text_width) // 2
    y = 240
    
    # 文字阴影
    draw.text((x+2, y+2), line, fill=(0, 0, 0), font=font)
    draw.text((x, y), line, fill=(255, 255, 255), font=font)
    
    # 副标题：根据文章内容动态生成
    sub_font = None
    for c in FONT_CANDIDATES:
        try:
            sub_font = ImageFont.truetype(c, 20)
            break
        except Exception:
            continue
    if sub_font:
        # 从标题和内容中提取关键词作为副标题
        from smart_images import extract_keywords
        kws = extract_keywords(title + " " + content[:500], 3)
        if kws:
            sub_text = " · ".join(kws)
        else:
            # 兜底：用文章类型的前几个词
            sub_text = title[:30] + ("..." if len(title) > 30 else "")
        bbox = draw.textbbox((0, 0), sub_text, font=sub_font)
        sub_width = bbox[2] - bbox[0]
        # 确保副标题不超过画面宽度
        if sub_width > 800:
            sub_text = sub_text[:40] + "..."
            bbox = draw.textbbox((0, 0), sub_text, font=sub_font)
            sub_width = bbox[2] - bbox[0]
        draw.text(((900 - sub_width) // 2, 300), sub_text, fill=(150, 150, 150), font=sub_font)
    
    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path, "JPEG", quality=92)
    return output_path



class WeChatClient:
    def __init__(self, app_id: str, app_secret: str, timeout: int = 30):
        self.app_id = app_id
        self.app_secret = app_secret
        self.timeout = timeout

    def get_token(self) -> str:
        resp = requests.get(
            TOKEN_URL,
            params={
                "grant_type": "client_credential",
                "appid": self.app_id,
                "secret": self.app_secret,
            },
            timeout=self.timeout,
        )
        resp.raise_for_status()
        data = resp.json()
        if data.get("errcode", 0) != 0:
            raise WeChatPublishError(f"get_token failed: {data}")
        token = data.get("access_token", "")
        if not token:
            raise WeChatPublishError("get_token failed: missing access_token")
        return token

    def _post_json_utf8(self, url: str, params: dict[str, Any], payload: dict[str, Any]) -> dict[str, Any]:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        resp = requests.post(
            url,
            params=params,
            data=body,
            headers={"Content-Type": "application/json; charset=utf-8"},
            timeout=self.timeout,
        )
        resp.raise_for_status()
        return json.loads(resp.content.decode("utf-8"))

    def upload_image_from_path(self, token: str, image_path: Path) -> str:
        with image_path.open("rb") as fh:
            files = {"media": (image_path.name, fh, "image/jpeg")}
            resp = requests.post(
                MATERIAL_ADD_URL,
                params={"access_token": token, "type": "image"},
                files=files,
                timeout=self.timeout,
            )
        resp.raise_for_status()
        data = resp.json()
        if data.get("errcode", 0) != 0:
            raise WeChatPublishError(f"upload image failed: {data}")
        media_id = data.get("media_id", "")
        if not media_id:
            raise WeChatPublishError("upload image failed: missing media_id")
        return media_id

    def upload_image_from_url(self, token: str, image_url: str) -> str:
        img = requests.get(image_url, timeout=self.timeout)
        img.raise_for_status()
        content_type = img.headers.get("Content-Type", "image/jpeg")
        files = {"media": ("thumb.jpg", img.content, content_type)}
        resp = requests.post(
            MATERIAL_ADD_URL,
            params={"access_token": token, "type": "image"},
            files=files,
            timeout=self.timeout,
        )
        resp.raise_for_status()
        data = resp.json()
        if data.get("errcode", 0) != 0:
            raise WeChatPublishError(f"upload image url failed: {data}")
        media_id = data.get("media_id", "")
        if not media_id:
            raise WeChatPublishError("upload image url failed: missing media_id")
        return media_id

    def upload_content_image(self, token: str, image_url: str) -> str:
        """Upload image for article content, returns WeChat image URL."""
        try:
            img = requests.get(image_url, timeout=self.timeout)
            img.raise_for_status()
            content_type = img.headers.get("Content-Type", "image/jpeg")
            # Determine file extension from content type
            ext = "jpg"
            if "png" in content_type:
                ext = "png"
            elif "gif" in content_type:
                ext = "gif"
            elif "webp" in content_type:
                ext = "jpg"  # Convert webp to jpg for WeChat
            files = {"media": (f"content.{ext}", img.content, content_type)}
            resp = requests.post(
                UPLOADIMG_URL,
                params={"access_token": token},
                files=files,
                timeout=self.timeout,
            )
            resp.raise_for_status()
            data = resp.json()
            if data.get("errcode", 0) != 0:
                print(f"Warning: upload content image failed: {data}", file=sys.stderr)
                return image_url  # Fallback to original URL
            return data.get("url", image_url)
        except Exception as e:
            print(f"Warning: upload content image error: {e}", file=sys.stderr)
            return image_url  # Fallback to original URL

    def _add_rounded_corners(self, image_bytes: bytes, radius: int = 20) -> bytes:
        """给图片添加圆角"""
        try:
            from PIL import Image, ImageDraw
            import io
            
            img = Image.open(io.BytesIO(image_bytes))
            img = img.convert("RGBA")
            
            # 创建圆角掩码
            mask = Image.new('L', img.size, 0)
            draw = ImageDraw.Draw(mask)
            draw.rounded_rectangle([(0, 0), img.size], radius=radius, fill=255)
            
            # 应用掩码
            img.putalpha(mask)
            
            # 保存为PNG（保留透明通道）
            output = io.BytesIO()
            img.save(output, format='PNG')
            return output.getvalue()
        except Exception as e:
            print(f"Warning: add rounded corners failed: {e}", file=sys.stderr)
            return image_bytes

    def replace_content_images(self, token: str, html_content: str) -> str:
        """Replace all external image URLs in HTML with WeChat URLs."""
        soup = BeautifulSoup(html_content, "html.parser")
        for img in soup.find_all("img"):
            src = (img.get("src") or "").strip()
            if not src:
                continue
            # Skip already-uploaded WeChat images
            if "mmbiz.qpic.cn" in src:
                continue
            # Handle local file paths (file:// or absolute paths)
            local_path = None
            if src.startswith("file://"):
                local_path = src[7:]  # strip file://
            elif src.startswith("/") and os.path.exists(src):
                local_path = src
            if local_path:
                try:
                    with open(local_path, "rb") as f:
                        image_bytes = f.read()
                    # Auto-compress: resize and convert to JPEG for large images
                    from PIL import Image
                    img_pil = Image.open(io.BytesIO(image_bytes))
                    orig_size = len(image_bytes)
                    # Resize if too large
                    max_dim = 1200
                    if img_pil.width > max_dim or img_pil.height > max_dim:
                        img_pil.thumbnail((max_dim, max_dim), Image.LANCZOS)
                    # Convert RGBA to RGB for JPEG
                    if img_pil.mode in ("RGBA", "P"):
                        bg = Image.new("RGB", img_pil.size, (255, 255, 255))
                        if img_pil.mode == "P":
                            img_pil = img_pil.convert("RGBA")
                        bg.paste(img_pil, mask=img_pil.split()[-1] if img_pil.mode == "RGBA" else None)
                        img_pil = bg
                    # Save as JPEG with quality control
                    buf = io.BytesIO()
                    img_pil.save(buf, format="JPEG", quality=85, optimize=True)
                    image_bytes = buf.getvalue()
                    # If still > 2MB, reduce quality further
                    if len(image_bytes) > 2 * 1024 * 1024:
                        buf = io.BytesIO()
                        img_pil.save(buf, format="JPEG", quality=60, optimize=True)
                        image_bytes = buf.getvalue()
                    mime = "image/jpeg"
                    fname = os.path.basename(local_path).rsplit(".", 1)[0] + ".jpg"
                    print(f"  Image {local_path}: {orig_size//1024}KB -> {len(image_bytes)//1024}KB ({mime})", file=sys.stderr)
                    files = {"media": (fname, io.BytesIO(image_bytes), mime)}
                    resp = requests.post(
                        UPLOADIMG_URL,
                        params={"access_token": token},
                        files=files,
                        timeout=self.timeout,
                    )
                    resp.raise_for_status()
                    data = resp.json()
                    if data.get("errcode", 0) == 0:
                        img["src"] = data.get("url", src)
                        print(f"  -> Uploaded OK: {data.get('url', '')[:60]}", file=sys.stderr)
                    else:
                        print(f"  -> Upload FAILED: {data}", file=sys.stderr)
                except Exception as e:
                    print(f"  -> Upload ERROR: {e}", file=sys.stderr)
                continue
            # Upload and replace external URLs
            if src.startswith(("http://", "https://")):
                new_url = self.upload_content_image(token, src)
                img["src"] = new_url
        return str(soup)

    def add_draft(
        self,
        token: str,
        title: str,
        author: str,
        digest: str,
        content_html: str,
        source_url: str,
        thumb_media_id: str,
    ) -> str:
        safe_title_base = normalize_wechat_title(title)
        safe_author = trim_utf8_bytes(author, 16)
        safe_digest_base = decode_escaped_unicode(digest or "")
        safe_digest_base = re.sub(r"\s+", " ", safe_digest_base).strip()

        title_limits = [64, 48, 36, 28, 20, 12]
        digest_limits = [120, 90, 60, 40, 20]
        title_candidates: list[str] = []
        digest_candidates: list[str] = []

        for limit in title_limits:
            candidate = safe_title_base[:limit].strip()
            if candidate and candidate not in title_candidates:
                title_candidates.append(candidate)
        for limit in digest_limits:
            candidate = safe_digest_base[:limit].strip()
            if candidate and candidate not in digest_candidates:
                digest_candidates.append(candidate)
        if not digest_candidates:
            digest_candidates = ["AI 资讯速览"]

        last_error: dict[str, Any] | None = None
        for safe_title in title_candidates or ["未命名文章"]:
            should_shorten_title = False
            for safe_digest in digest_candidates:
                payload = {
                    "articles": [
                        {
                            "title": safe_title,
                            "author": safe_author,
                            "digest": safe_digest,
                            "content": content_html,
                            "content_source_url": source_url[:200],
                            "thumb_media_id": thumb_media_id,
                            "need_open_comment": 1,
                            "only_fans_can_comment": 0,
                        }
                    ]
                }
                data = self._post_json_utf8(
                    DRAFT_ADD_URL,
                    {"access_token": token},
                    payload,
                )
                if data.get("errcode", 0) == 0:
                    media_id = data.get("media_id", "")
                    if not media_id:
                        raise WeChatPublishError("draft add failed: missing media_id")
                    return media_id

                last_error = data
                errcode = data.get("errcode")
                if errcode == 45003:
                    should_shorten_title = True
                    break
                if errcode == 45004:
                    continue
                raise WeChatPublishError(f"draft add failed: {data}")

            if should_shorten_title:
                continue

        raise WeChatPublishError(f"draft add failed: {last_error}")

    def submit_publish(self, token: str, media_id: str) -> str:
        data = self._post_json_utf8(
            PUBLISH_SUBMIT_URL,
            {"access_token": token},
            {"media_id": media_id},
        )
        if data.get("errcode", 0) != 0:
            raise WeChatPublishError(f"publish submit failed: {data}")
        publish_id = data.get("publish_id", "")
        if not publish_id:
            raise WeChatPublishError("publish submit failed: missing publish_id")
        return publish_id

    def get_publish_status(self, token: str, publish_id: str) -> dict[str, Any]:
        data = self._post_json_utf8(
            PUBLISH_GET_URL,
            {"access_token": token},
            {"publish_id": publish_id},
        )
        if data.get("errcode", 0) != 0:
            raise WeChatPublishError(f"publish get failed: {data}")
        return data


def parse_args() -> argparse.Namespace:
    default_config = Path(__file__).resolve().parent.parent / "config.json"
    parser = argparse.ArgumentParser(description="Publish article to WeChat Official Account")
    parser.add_argument("input", nargs="?", help="Markdown file path or article URL")
    parser.add_argument("--config", default=str(default_config), help="Path to config.json")
    parser.add_argument("--template", choices=["standard", "viral"], default="", help="Override template")
    parser.add_argument("--author", default="", help="Override author")
    parser.add_argument("--source-url", default="", help="Override source url")
    parser.add_argument("--cover-image", default="", help="Local cover image path")
    parser.add_argument("--weather-cover", action="store_true", help="使用天气动态配色封面图")
    parser.add_argument("--no-weather", action="store_true", help="禁用天气动态配色")
    parser.add_argument("--city", default="", help="城市名（用于天气配色，如 Beijing, Chengdu）")
    parser.add_argument("--weather-override", default="", help="强制指定天气条件: sunny/rainy/snowy/cloudy/foggy/stormy")
    parser.add_argument("--timeout", type=int, default=30, help="HTTP timeout seconds")
    parser.add_argument("--dry-run", action="store_true", help="Render only, no WeChat API calls")
    parser.add_argument("--publish", action="store_true", help="Submit draft for publish")
    parser.add_argument("--status", action="store_true", help="Query publish status once")
    parser.add_argument("--install", action="store_true", help="Install Python dependencies")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.install:
        install_dependencies()
        print(json.dumps({"success": True, "installed": True}, ensure_ascii=False))
        return

    if not args.input:
        raise RuntimeError("缺少输入参数：请传入 Markdown 文件路径或 URL")
    ensure_dependencies()

    cfg = load_config(Path(args.config))
    wechat_cfg = cfg["wechat"]
    template = (args.template or "viral").strip().lower()
    if template not in {"standard", "viral"}:
        template = "standard"
    author = (args.author or wechat_cfg.get("author") or "").strip()
    input_value = args.input.strip()

    if is_url(input_value):
        article = extract_from_url(input_value)
        original_md_body = ""  # URL 模式无原始 MD
        if args.source_url:
            article.source_url = args.source_url.strip()
    else:
        input_path = Path(input_value).resolve()
        if not input_path.exists():
            raise RuntimeError(f"文件不存在: {input_path}")
        md_text = decode_escaped_unicode(input_path.read_text(encoding="utf-8")).lstrip("\ufeff")
        _, original_md_body = parse_frontmatter(md_text)
        article = extract_from_markdown(input_path, source_url_override=args.source_url.strip())
    
    # 用于 PPT/流程图的原始文本（保留 Markdown 格式）
    original_plain = original_md_body

    # 初始化配色方案
    palette = None
    weather_card = None
    weather_banner = None

    # 获取天气动态配色（所有模板，除非 --no-weather）
    if not args.no_weather:
        try:
            from weather import get_dynamic_palette, generate_weather_card, generate_weather_banner
            if args.weather_override:
                # 使用强制指定的天气条件
                from weather import generate_palette, get_time_period
                from datetime import datetime as dt
                hour = dt.now().hour
                weather = {"condition": args.weather_override, "temp": 22, "description": args.weather_override}
                palette = generate_palette(weather, hour)
                weather["icon"] = {"sunny": "☀️", "cloudy": "⛅", "rainy": "🌧️", "snowy": "❄️", "foggy": "🌫️", "stormy": "⛈️"}.get(args.weather_override, "☀️")
                weather["city"] = "测试"
            else:
                weather, palette = get_dynamic_palette(args.city or None)
            weather_card = generate_weather_card(weather, palette)
            weather_banner = generate_weather_banner(weather, palette, city=args.city or weather.get("city", ""))
            print(f"天气: {weather['icon']} {weather['description']} {weather['temp']}°C", file=sys.stderr)
            print(f"配色: {palette['name']} (primary={palette['primary']})", file=sys.stderr)
        except Exception as e:
            print(f"天气配色获取失败: {e}", file=sys.stderr)

    article.content = optimize_for_wechat_html(article.content, template=template, palette=palette)

    # 添加信息摘要卡片（在引导语之前，optimize 之后确保有 section 容器）
    try:
        from infocard import add_infocard
        if palette:
            color = palette.get("primary", "#1a5276")
            accent = palette.get("accent", "#2e86c1")
        if template == "viral":
            color = "#9a3412"
            accent = "#ef4444"
        else:
            color = "#1a5276"
            accent = "#2e86c1"
        article.content = add_infocard(article.content, article.title, color, accent, palette)
    except Exception as e:
        print(f"信息卡片生成失败: {e}", file=sys.stderr)

    # 将天气 banner 插入到最顶部（infocard 之后插入 position 0，使其在最前面）
    if True and weather_banner and palette:
        try:
            soup = BeautifulSoup(article.content, "html.parser")
            main_section = soup.find("section")
            if main_section:
                banner_soup = BeautifulSoup(weather_banner, "html.parser")
                main_section.insert(0, banner_soup)
                article.content = str(soup)
        except Exception as e:
            print(f"天气banner插入失败: {e}", file=sys.stderr)

    # 有天气 banner 时跳过独立引导卡片（引导文字已在 banner 内）
    has_banner = True and weather_banner and palette
    article.content = add_wechat_lead_and_tail(article.content, template=template, palette=palette, skip_lead=has_banner)

    # 添加章节摘要卡片（每张插到对应章节后面）
    try:
        from section_cards import generate_all_cards
        ppt_color = "tech-cyan" if template == "standard" else "warm-sunset"
        ppt_cards = generate_all_cards(original_plain, article.title, ppt_color, palette)
        if ppt_cards:
            soup = BeautifulSoup(article.content, "html.parser")
            # 遍历所有 h2，找到匹配的章节标题，在后面插入对应卡片
            for h2 in soup.find_all("h2"):
                h2_title = h2.get_text(strip=True)
                # 模糊匹配：卡片标题包含在 h2 文本中，或反过来
                for sec_title, card_html in ppt_cards.items():
                    if sec_title in h2_title or h2_title in sec_title:
                        card_soup = BeautifulSoup(card_html, "html.parser")
                        h2.insert_after(card_soup)
                        break
            article.content = str(soup)
    except Exception as e:
        print(f"章节摘要卡片生成失败: {e}", file=sys.stderr)

    # 生成流程图/思维导图配图（从原始正文生成）
    diagram_path = None
    try:
        from diagram_gen import generate_diagram_image
        import tempfile
        tmp_diagram = Path(tempfile.gettempdir()) / "diagram.png"
        # dark模板使用浅色主题
        diagram_theme = "light"
        img, chart_type = generate_diagram_image(original_plain, article.title, tmp_diagram, diagram_theme)
        if img and tmp_diagram.exists():
            diagram_path = tmp_diagram
            print(f"流程图已生成: {chart_type}", file=sys.stderr)
            # 将流程图嵌入文章 HTML（在 PPT 卡片之后、互动引导之前）
            soup = BeautifulSoup(article.content, "html.parser")
            main_section = soup.find("section")
            if main_section:
                children = list(main_section.children)
                diagram_html = f'<div style="margin:1.5em 0;text-align:center;"><p style="font-size:14px;color:#6b7280;text-indent:0;margin-bottom:0.5em;">📌 流程总结</p><img src="file://{tmp_diagram}" style="max-width:100%;border-radius:12px;border:1px solid #e2e8f0;box-shadow:0 2px 8px rgba(0,0,0,0.08);" alt="流程图"></div>'
                diagram_soup = BeautifulSoup(diagram_html, "html.parser")
                if len(children) > 1:
                    children[-1].insert_before(diagram_soup)
                else:
                    main_section.append(diagram_soup)
                article.content = str(soup)
    except Exception as e:
        print(f"流程图生成失败: {e}", file=sys.stderr)

    preview_path = Path.cwd() / f"{slugify(article.title)}-wechat-preview.html"
    preview_path.write_text(article.content, encoding="utf-8")

    if args.dry_run:
        print(
            json.dumps(
                {
                    "success": True,
                    "mode": "dry-run",
                    "title": article.title,
                    "digest": article.digest,
                    "template": template,
                    "preview_html": str(preview_path),
                },
                ensure_ascii=False,
            )
        )
        return

    app_id = (wechat_cfg.get("app_id") or "").strip()
    app_secret = (wechat_cfg.get("app_secret") or "").strip()
    if not app_id or not app_secret:
        raise RuntimeError("配置缺少 wechat.app_id 或 wechat.app_secret")

    client = WeChatClient(app_id=app_id, app_secret=app_secret, timeout=args.timeout)
    token = client.get_token()

    thumb_media_id = ""
    auto_generate_cover = True
    cover_image_path = Path(args.cover_image).resolve() if args.cover_image else None
    if not thumb_media_id:
        if cover_image_path and cover_image_path.exists():
            thumb_media_id = client.upload_image_from_path(token, cover_image_path)
        else:
            generated = None
            # 使用天气动态配色封面图
            if args.weather_cover:
                try:
                    from datetime import datetime
                    import cover_gen as _cover_gen_mod
                    from weather import get_weather_style
                    
                    city = args.city if args.city else None
                    style = get_weather_style(city)
                    date_str = datetime.now().strftime("%Y年%m月%d日")
                    subtitle = f"{date_str} · AI零基础学习"
                    
                    cover_path = Path(__file__).resolve().parent.parent / "assets" / "weather_cover.png"
                    generated = _cover_gen_mod.generate_cover_image(
                        title=article.title,
                        subtitle=subtitle,
                        output_path=str(cover_path),
                        city=city,
                    )
                    if generated:
                        generated = Path(generated)
                        print(f"[天气封面] 已生成: {generated}", file=sys.stderr)
                except Exception as e:
                    print(f"[天气封面] 生成失败: {e}，回退到默认封面", file=sys.stderr)
                    generated = None
            
            # 默认封面生成
            if not generated and auto_generate_cover:
                generated = generate_cover_image(
                    article.title,
                    Path(__file__).resolve().parent.parent / "assets" / "generated_cover.jpg",
                    original_plain,
                )
                if generated and not isinstance(generated, Path):
                    generated = Path(generated)
            if generated and generated.exists():
                thumb_media_id = client.upload_image_from_path(token, generated)
            elif article.first_image_url and article.first_image_url.startswith(("http://", "https://")):
                thumb_media_id = client.upload_image_from_url(token, article.first_image_url)

    if not thumb_media_id:
        raise RuntimeError(
            "无法获取封面素材，请提供 --cover-image，或确保正文含可下载图片，或安装 Pillow 以自动生成封面"
        )

    # Replace external images in content with WeChat URLs
    print("Uploading content images to WeChat...", file=sys.stderr)
    article.content = client.replace_content_images(token, article.content)

    draft_media_id = client.add_draft(
        token=token,
        title=article.title,
        author=author,
        digest=article.digest,
        content_html=article.content,
        source_url=article.source_url,
        thumb_media_id=thumb_media_id,
    )

    result: dict[str, Any] = {
        "success": True,
        "title": article.title,
        "template": template,
        "draft_media_id": draft_media_id,
        "preview_html": str(preview_path),
    }

    if args.publish:
        publish_id = client.submit_publish(token, draft_media_id)
        result["publish_id"] = publish_id
        if args.status:
            result["status"] = client.get_publish_status(token, publish_id)

    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(
            json.dumps(
                {"success": False, "error": str(exc), "type": type(exc).__name__},
                ensure_ascii=False,
            )
        )
        sys.exit(1)
