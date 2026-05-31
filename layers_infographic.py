#!/usr/bin/env python3
"""生成三层圆角框信息图 HTML（参考三层记忆架构图风格）。

用法:
    from layers_infographic import generate_layers_html
    html = generate_layers_html(title, subtitle, layers)
"""

from __future__ import annotations
import html as html_mod
from typing import Optional


# 预设配色方案
COLOR_THEMES = {
    "teal": {
        "bg": "#e8f5f3",
        "border": "#2dd4bf",
        "accent": "#0d9488",
        "tag_bg": "#ccfbf1",
        "tag_text": "#0f766e",
    },
    "purple": {
        "bg": "#f3e8ff",
        "border": "#a78bfa",
        "accent": "#7c3aed",
        "tag_bg": "#ede9fe",
        "tag_text": "#6d28d9",
    },
    "green": {
        "bg": "#e8f5e9",
        "border": "#4ade80",
        "accent": "#16a34a",
        "tag_bg": "#dcfce7",
        "tag_text": "#15803d",
    },
    "blue": {
        "bg": "#e8f0fe",
        "border": "#60a5fa",
        "accent": "#2563eb",
        "tag_bg": "#dbeafe",
        "tag_text": "#1d4ed8",
    },
    "orange": {
        "bg": "#fff7ed",
        "border": "#fb923c",
        "accent": "#ea580c",
        "tag_bg": "#ffedd5",
        "tag_text": "#c2410c",
    },
    "red": {
        "bg": "#fef2f2",
        "border": "#f87171",
        "accent": "#dc2626",
        "tag_bg": "#fee2e2",
        "tag_text": "#b91c1c",
    },
}

# 默认三层配色
DEFAULT_COLORS = ["teal", "purple", "green"]

# 简约 SVG 图标（内联）
ICONS = {
    "bubble": """<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path></svg>""",
    "clipboard": """<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"></path><rect x="8" y="2" width="8" height="4" rx="1" ry="1"></rect></svg>""",
    "archive": """<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="21 8 21 21 3 21 3 8"></polyline><rect x="1" y="3" width="22" height="5"></rect><line x1="10" y1="12" x2="14" y2="12"></line></svg>""",
    "folder": """<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"></path></svg>""",
    "gear": """<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"></circle><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"></path></svg>""",
    "layers": """<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 2 7 12 12 22 7 12 2"></polygon><polyline points="2 17 12 22 22 17"></polyline><polyline points="2 12 12 17 22 12"></polyline></svg>""",
    "database": """<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="5" rx="9" ry="3"></ellipse><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"></path><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"></path></svg>""",
    "search": """<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line></svg>""",
    "book": """<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"></path><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"></path></svg>""",
    "cpu": """<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="16" height="16" rx="2" ry="2"></rect><rect x="9" y="9" width="6" height="6"></rect><line x1="9" y1="1" x2="9" y2="4"></line><line x1="15" y1="1" x2="15" y2="4"></line><line x1="9" y1="20" x2="9" y2="23"></line><line x1="15" y1="20" x2="15" y2="23"></line><line x1="20" y1="9" x2="23" y2="9"></line><line x1="20" y1="14" x2="23" y2="14"></line><line x1="1" y1="9" x2="4" y2="9"></line><line x1="1" y1="14" x2="4" y2="14"></line></svg>""",
}


def _esc(text: str) -> str:
    """HTML-escape text."""
    return html_mod.escape(str(text))


def _make_icon(icon_name: str, color: str) -> str:
    """Get SVG icon with the given color."""
    tpl = ICONS.get(icon_name, ICONS["layers"])
    return tpl.format(color=color)


def _make_tag(text: str, theme: dict) -> str:
    """Generate a rounded tag/pill button."""
    return (
        f'<span style="display:inline-block;margin:3px 4px 3px 0;'
        f'padding:4px 12px;font-size:13px;font-weight:500;'
        f'background:{theme["tag_bg"]};color:{theme["tag_text"]};'
        f'border-radius:16px;border:1px solid {theme["border"]};'
        f'line-height:1.6;">{_esc(text)}</span>'
    )


def _make_layer_box(
    layer_num: str,
    title: str,
    title_en: str,
    icon: str,
    analogy: str,
    tags: list[str],
    file_path: Optional[str],
    theme_key: str,
) -> str:
    """Generate one layer box."""
    theme = COLOR_THEMES[theme_key]
    icon_svg = _make_icon(icon, theme["accent"])
    
    tags_html = "".join(_make_tag(t, theme) for t in tags)
    
    # 标题行：只显示有内容的部分
    title_parts = []
    if layer_num:
        title_parts.append(f'<span style="font-size:13px;color:{theme["accent"]};font-weight:600;margin-right:8px;">{_esc(layer_num)}</span>')
    if title:
        title_parts.append(f'<span style="font-size:17px;font-weight:700;color:{theme["accent"]};">{_esc(title)}</span>')
    if title_en:
        title_parts.append(f'<span style="font-size:13px;color:{theme["accent"]};opacity:0.7;margin-left:6px;">{_esc(title_en)}</span>')
    title_row = "".join(title_parts)
    
    # 描述行
    analogy_html = ""
    if analogy:
        analogy_html = f'<div style="font-size:14px;color:#555;line-height:1.7;margin-bottom:10px;">{_esc(analogy)}</div>'
    
    # 文件路径
    path_html = ""
    if file_path:
        path_icon = _make_icon("folder", theme["accent"])
        path_html = (
            f'<div style="margin-top:10px;padding:6px 10px;font-size:12px;'
            f'color:{theme["accent"]};background:rgba(255,255,255,0.6);'
            f'border-radius:6px;display:inline-block;">'
            f'{path_icon} {_esc(file_path)}</div>'
        )
    
    # 只有标题时隐藏图标（纯标签模式）
    icon_html = ""
    if title or layer_num or title_en:
        icon_html = f'<span style="margin-right:8px;">{icon_svg}</span>'
    
    header_html = ""
    if title_parts:
        header_html = (
            f'<div style="display:flex;align-items:center;margin-bottom:8px;">'
            f'{icon_html}{title_row}'
            f'</div>'
        )
    
    return (
        f'<div style="margin:12px 0;padding:16px 20px;'
        f'background:{theme["bg"]};border:1.5px solid {theme["border"]};'
        f'border-radius:14px;">'
        f'{header_html}'
        f'{analogy_html}'
        f'<div style="margin-bottom:6px;">{tags_html}</div>'
        f'{path_html}'
        f'</div>'
    )


def generate_layers_html(
    title: str,
    subtitle: str,
    layers: list[dict],
    header_badge: str = "核心架构",
    arrow_between: bool = True,
) -> str:
    """生成三层圆角框信息图 HTML。
    
    Args:
        title: 大标题（如"三层记忆架构"）
        subtitle: 副标题（如"工作台 → 白板 → 档案柜"）
        layers: 每层的数据列表，每项包含:
            - num: 层级标识（如"第一层"）
            - title: 中文标题
            - title_en: 英文标题
            - icon: 图标名（bubble/clipboard/archive/folder/gear/layers/database/search/book/cpu）
            - analogy: 比喻描述
            - tags: 标签列表
            - file_path: 文件路径（可选）
            - color: 配色名（teal/purple/green/blue/orange/red）
        header_badge: 头部小标签文字
        arrow_between: 层间是否显示箭头
        
    Returns:
        HTML 字符串，可直接插入微信文章
    """
    # 验证配色
    for layer in layers:
        if layer.get("color") not in COLOR_THEMES:
            layer["color"] = DEFAULT_COLORS[layers.index(layer) % len(DEFAULT_COLORS)]
    
    # 头部
    header = (
        f'<div style="margin-bottom:8px;">'
        f'<span style="display:inline-block;padding:4px 14px;font-size:12px;font-weight:700;'
        f'color:#fff;background:linear-gradient(135deg,#3b82f6,#6366f1);'
        f'border-radius:20px;margin-bottom:8px;">{_esc(header_badge)}</span>'
        f'<div style="font-size:22px;font-weight:800;color:#1a1a2e;margin:6px 0 4px;line-height:1.4;">{_esc(title)}</div>'
        f'<div style="font-size:14px;color:#888;margin-bottom:16px;">{_esc(subtitle)}</div>'
        f'</div>'
    )
    
    # 各层
    layers_html = header
    for i, layer in enumerate(layers):
        box = _make_layer_box(
            layer_num=layer.get("num", f"第{i+1}层"),
            title=layer.get("title", ""),
            title_en=layer.get("title_en", ""),
            icon=layer.get("icon", "layers"),
            analogy=layer.get("analogy", ""),
            tags=layer.get("tags", []),
            file_path=layer.get("file_path"),
            theme_key=layer.get("color", DEFAULT_COLORS[i % len(DEFAULT_COLORS)]),
        )
        layers_html += box
        
        # 层间箭头
        if arrow_between and i < len(layers) - 1:
            layers_html += (
                '<div style="text-align:center;padding:4px 0;color:#bbb;font-size:18px;">▼</div>'
            )
    
    return layers_html


# ─── 预设模板 ───────────────────────────────────────────

def three_layer_memory_architecture() -> str:
    """三层记忆架构（参考图原版）"""
    return generate_layers_html(
        title="三层记忆架构",
        subtitle="工作台 → 白板 → 档案柜，各司其职",
        header_badge="核心架构",
        layers=[
            {
                "num": "第一层",
                "title": "会话记忆",
                "title_en": "Session Memory",
                "icon": "bubble",
                "analogy": "比喻：工作台 —— 正在处理的文件摊在桌上，随取随用",
                "tags": ["当前对话上下文", "任务目标 & 执行步骤", "智能压缩 Compaction"],
                "file_path": "agents/<agentId>/sessions/*.jsonl",
                "color": "teal",
            },
            {
                "num": "第二层",
                "title": "工作区文件",
                "title_en": "Workspace Files",
                "icon": "clipboard",
                "analogy": "比喻：白板 —— 团队规范钉在墙上，每天都能看到",
                "tags": ["SOUL.md", "USER.md", "AGENTS.md", "TOOLS.md"],
                "file_path": "~/.openclaw/workspace/",
                "color": "purple",
            },
            {
                "num": "第三层",
                "title": "日志归档",
                "title_en": "Memory Archive",
                "icon": "archive",
                "analogy": "比喻：档案柜 —— 经验沉淀，按需语义检索",
                "tags": ["MEMORY.md 长期记忆", "memory/YYYY-MM-DD.md 每日日志", "🔍 向量搜索 70%", "🔍 BM25 搜索 30%"],
                "file_path": "~/.openclaw/memory/",
                "color": "green",
            },
        ],
    )


if __name__ == "__main__":
    # 测试输出
    html = three_layer_memory_architecture()
    out = "/tmp/layers_test.html"
    with open(out, "w") as f:
        f.write(f'<html><body style="padding:20px;background:#f5f5f5;font-family:sans-serif;">{html}</body></html>')
    print(f"Preview saved to {out}")
    print(f"HTML length: {len(html)} chars")
