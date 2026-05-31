#!/usr/bin/env python3
"""
验证公众号文章配图 - 提取预览HTML中的所有图片URL
用法: python3.14 verify_images.py [preview.html] [--replace bad_url good_url]
"""

import json
import re
import sys
from pathlib import Path
from bs4 import BeautifulSoup

def extract_images(html_path: str) -> list[dict]:
    """从预览HTML中提取所有图片URL及其上下文"""
    html = Path(html_path).read_text(encoding="utf-8")
    soup = BeautifulSoup(html, "html.parser")
    
    images = []
    seen = set()
    
    for img in soup.find_all("img"):
        src = (img.get("src") or "").strip()
        if not src or src.startswith("data:") or src in seen:
            continue
        seen.add(src)
        
        # 获取图片所在上下文
        parent = img.parent
        context = ""
        if parent:
            # 往上找最近的段落或标题
            for ancestor in [parent, parent.parent, parent.parent.parent if parent.parent else None]:
                if ancestor and ancestor.name in ("p", "h1", "h2", "h3", "blockquote", "section"):
                    context = ancestor.get_text(strip=True)[:80]
                    break
        
        images.append({
            "url": src,
            "alt": img.get("alt", ""),
            "context": context,
            "is_wechat": "mmbiz.qpic.cn" in src,
            "is_external": src.startswith("http") and "mmbiz.qpic.cn" not in src,
            "is_local": src.startswith("file://"),
        })
    
    return images

def main():
    if len(sys.argv) < 2:
        # 找最新的preview HTML
        preview_dir = Path.home() / ".hermes/skills/wechat-article-publisher"
        previews = sorted(preview_dir.glob("*-wechat-preview.html"), 
                         key=lambda p: p.stat().st_mtime, reverse=True)
        if not previews:
            print("❌ 没有找到预览HTML，请先运行 --dry-run")
            sys.exit(1)
        html_path = str(previews[0])
        print(f"📄 使用最新预览: {Path(html_path).name}")
    else:
        html_path = sys.argv[1]
    
    # 替换模式
    if "--replace" in sys.argv:
        idx = sys.argv.index("--replace")
        if idx + 2 < len(sys.argv):
            old_url = sys.argv[idx + 1]
            new_url = sys.argv[idx + 2]
            html = Path(html_path).read_text(encoding="utf-8")
            html = html.replace(old_url, new_url)
            Path(html_path).write_text(html, encoding="utf-8")
            print(f"✅ 已替换: {old_url[:60]}... → {new_url[:60]}...")
            return
    
    images = extract_images(html_path)
    
    print(f"\n📊 共 {len(images)} 张图片:")
    print("=" * 60)
    
    for i, img in enumerate(images, 1):
        url_short = img["url"][:100] + ("..." if len(img["url"]) > 100 else "")
        source = "微信" if img["is_wechat"] else ("本地" if img["is_local"] else "外部")
        print(f"\n[{i}] 来源: {source} | alt: {img['alt'] or '(无)'}")
        print(f"    上下文: {img['context'] or '(无)'}")
        print(f"    URL: {url_short}")
        
        if img["is_external"]:
            print(f"    ⚠️  外部图片，需要上传到微信")
    
    print(f"\n{'=' * 60}")
    print(f"💡 验证步骤:")
    print(f"   1. 用 vision_analyze 检查每张外部图片的实际内容")
    print(f"   2. 确认图片与文章内容相关")
    print(f"   3. 确认没有不当内容（无关人物、错误主题等）")
    print(f"   4. 如需替换: python3.14 verify_images.py {html_path} --replace <旧URL> <新URL>")

if __name__ == "__main__":
    main()
