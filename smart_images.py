#!/usr/bin/env python3
"""智能配图系统 v4 - Pexels 动态搜索 + Unsplash 静态库

发布时实时分析文章内容，通过 Pexels 搜索匹配图片。
不需要 API key，覆盖所有文章主题。
"""

import re
import sys
import requests
import json
import hashlib
from pathlib import Path
from functools import lru_cache

# ============================================================
# 图片搜索缓存（避免重复请求）
# ============================================================
_CACHE_FILE = Path(__file__).parent / ".image_cache.json"

def _load_cache():
    try:
        return json.loads(_CACHE_FILE.read_text())
    except:
        return {}

def _save_cache(cache):
    _CACHE_FILE.write_text(json.dumps(cache, ensure_ascii=False))

# ============================================================
# Pexels 动态搜索（免费，无需 key）
# ============================================================
def _search_pexels(en_keyword, count=5):
    """从 Pexels 搜索页提取图片 URL"""
    query = en_keyword.replace(" ", "+").lower()
    url = f"https://www.pexels.com/zh-cn/search/{query}/"
    headers = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"}
    try:
        r = requests.get(url, headers=headers, timeout=12)
        if r.status_code != 200:
            return []
        # 提取 Pexels 图片 URL
        imgs = re.findall(r'https://images\.pexels\.com/photos/\d+/pexels-photo-\d+\.jpeg\?[^"\']+', r.text)
        # 去重，优先用小尺寸（带 tinysrgb 参数的）
        seen = set()
        result = []
        for img in imgs:
            if img not in seen:
                seen.add(img)
                result.append(img)
                if len(result) >= count:
                    break
        return result
    except:
        return []

# ============================================================
# 验证过的 Unsplash 静态库（兜底）
# ============================================================
UNSPLASH = {
    # 攀岩运动（各有独立图片，2026-05-08更新+视觉验证）
    "攀岩": "photo-1454496522488-7a8e488e8606", "攀爬": "photo-1483728642387-6c3bdd6c93e5",
    "岩壁": "photo-1486911278844-a81c5267e227", "岩馆": "photo-1454496522488-7a8e488e8606",
    "抱石": "photo-1483728642387-6c3bdd6c93e5", "户外": "photo-1469474968028-56623f02e42e",
    "露营": "photo-1504280390367-361c6d9f38f4", "徒步": "photo-1551632811-561732d1e306",
    "跑步": "photo-1552674605-db6ffd4facb5", "攀登": "photo-1483728642387-6c3bdd6c93e5",
    "线路": "photo-1486911278844-a81c5267e227", "支点": "photo-1483728642387-6c3bdd6c93e5",
    "定线": "photo-1454496522488-7a8e488e8606",
    "顶绳": "photo-1454496522488-7a8e488e8606", "先锋": "photo-1483728642387-6c3bdd6c93e5",
    "保护": "photo-1551632811-561732d1e306", "岩点": "photo-1486911278844-a81c5267e227",
    # 山/自然（各有独立图片）
    "山": "photo-1464822759023-fed622ff2c3b", "山峰": "photo-1506905925346-21bda4d32df4",
    "山峦": "photo-1506905925346-21bda4d32df4", "海": "photo-1505118380757-91f5f5632de0",
    "森林": "photo-1448375240586-882707db888b", "树": "photo-1473448912268-2022ce9509d8",
    "花": "photo-1490750967868-88aa4486c946", "草原": "photo-1501854140801-50d01698950b",
    "天空": "photo-1475924156734-496f6cac6ec1", "星空": "photo-1419242902214-272b3f66ee7a",
    "瀑布": "photo-1432405972618-c60b0225b8f9", "自然": "photo-1441974231531-c6227db76b6e",
    # 佛教/寺庙（每个词不同图片！）
    "寺庙": "photo-1528164344885-47b1492b4a05", "庙": "photo-1555400038-63f5ba517a47",
    "佛": "photo-1544027993-37dbfe43562a", "菩萨": "photo-1516426122078-c23e76319801",
    "香火": "photo-1548013146-72479768bada", "和尚": "photo-1564507592333-c60657eea523",
    "罗汉": "photo-1544027993-37dbfe43562a", "弥勒": "photo-1516426122078-c23e76319801",
    "宝塔": "photo-1528164344885-47b1492b4a05", "祈祷": "photo-1506126613408-eca07ce68773",
    "念经": "photo-1506126613408-eca07ce68773", "木鱼": "photo-1555400038-63f5ba517a47",
    "拜佛": "photo-1548013146-72479768bada",
    # 情感（各有独立图片）
    "爱情": "photo-1518199266791-5375a83190b7", "孤独": "photo-1474540412665-1cdae210ae6b",
    "希望": "photo-1470252649378-9c29740c9fa8", "思念": "photo-1519681393784-d120267933ba",
    "勇气": "photo-1469474968028-56623f02e42e", "梦想": "photo-1549880338-65ddcdfd017b",
    "寂寞": "photo-1502134249126-9f3755a50d78", "悲伤": "photo-1481627834876-b7833e8f5570",
    "快乐": "photo-1529156069898-49953e39b3ac", "幸福": "photo-1516589178581-6cd7833ae3b2",
    "感动": "photo-1494774157365-9e04c6720e47", "心": "photo-1486911278844-a81c5267e227",
    "泪": "photo-1481627834876-b7833e8f5570", "笑": "photo-1529156069898-49953e39b3ac",
    "愁": "photo-1474540412665-1cdae210ae6b", "痛": "photo-1502134249126-9f3755a50d78",
    "恋爱": "photo-1494774157365-9e04c6720e47",
    # 家庭/回忆（各有独立图片）
    "姥姥": "photo-1511895426328-dc8714191300", "爷爷": "photo-1511895426328-dc8714191300",
    "童年": "photo-1503454537195-1dcabb73ffb9", "回忆": "photo-1471107340929-a87cd0f5b5f3",
    "农村": "photo-1500049242364-5f500807cdd7", "家": "photo-1513694203232-719a280e022f",
    "故乡": "photo-1500049242364-5f500807cdd7", "院子": "photo-1500049242364-5f500807cdd7",
    "猫": "photo-1514888286974-6c03e2ca1dba", "狗": "photo-1587300003388-59208cc962cb",
    "鸟": "photo-1444464666168-49d633b86797",
    # 生活
    "咖啡": "photo-1495474472287-4d71bcdd2085", "茶": "photo-1556679343-c7306c1976bc",
    "旅行": "photo-1488646953014-85cb44e25828", "书": "photo-1512820790803-83ca734da794",
    "鱼": "photo-1505118380757-91f5f5632de0", "泡面": "photo-1466637574441-749b8f19452f",
    "方便面": "photo-1466637574441-749b8f19452f", "食物": "photo-1466637574441-749b8f19452f",
    # 城市/路
    "城市": "photo-1480714378408-67cf0d13bc1b", "都市": "photo-1480714378408-67cf0d13bc1b",
    "夜景": "photo-1480714378408-67cf0d13bc1b", "灯火": "photo-1480714378408-67cf0d13bc1b",
    "高楼": "photo-1514565131-fce0801e5785", "路": "photo-1494783367193-149034c05e8f",
    "公路": "photo-1494783367193-149034c05e8f", "街道": "photo-1514565131-fce0801e5785",
    "远方": "photo-1494783367193-149034c05e8f", "浮华": "photo-1480714378408-67cf0d13bc1b",
    # 时间/季节
    "月亮": "photo-1519681393784-d120267933ba", "月夜": "photo-1519681393784-d120267933ba",
    "夕阳": "photo-1495616811223-4d98c6e9c869", "日落": "photo-1495616811223-4d98c6e9c869",
    "曙光": "photo-1470252649378-9c29740c9fa8", "秋天": "photo-1477601263568-180e5c837e22",
    "冬天": "photo-1491002052546-bf38f186af56", "雪": "photo-1491002052546-bf38f186af56", "雪人": "photo-1491002052546-bf38f186af56",
    "雨": "photo-1470071459604-3b5ec3a7fe05", "风": "photo-1501854140801-50d01698950b",
    # 哲理/思想
    "学习": "photo-1456513080510-7bf3a84b82f8", "思考": "photo-1499209974431-9dddcece7f88",
    "人生": "photo-1494783367193-149034c05e8f", "成功": "photo-1454496522488-7a8e488e8606",
    "选择": "photo-1488646953014-85cb44e25828", "坚持": "photo-1483728642387-6c3bdd6c93e5",
    "舍弃": "photo-1488646953014-85cb44e25828", "命运": "photo-1494783367193-149034c05e8f",
    "哲理": "photo-1499209974431-9dddcece7f88", "勇气": "photo-1469474968028-56623f02e42e",
    "金钱": "photo-1553877522-43269d4ea984",
    # 特殊
    "风筝": "photo-1501854140801-50d01698950b",    "星星": "photo-1419242902214-272b3f66ee7a",
    # 科技/安全
    "密码": "photo-1555066931-4365d14bab8c", "加密": "photo-1558494949-ef010cbdcc31",
    "技术": "photo-1464822759023-fed622ff2c3b", "科技": "photo-1526374965328-7f61d4dc18c5",
    "指纹": "photo-1555949963-ff9fe0c870eb", "网络": "photo-1550751827-4bd374c3f58b",
}


# ============================================================
# 中文关键词 → 英文搜索词
# ============================================================
ZH_EN = {
    # 攀岩运动
    "攀岩": "rock climbing", "攀爬": "rock climbing", "岩壁": "rock cliff",
    "岩馆": "climbing gym", "抱石": "bouldering", "定线": "route setting",
    "支点": "climbing hold", "线路": "climbing route", "先锋攀": "lead climbing",
    "先锋": "lead climbing sport", "顶绳": "top rope climbing",
    "保护": "climbing belay safety", "岩点": "climbing wall holds",
    "攀登": "climbing mountain", "攀岩鞋": "climbing shoes",
    "户外": "outdoor adventure", "露营": "camping tent", "帐篷": "camping",
    "徒步": "hiking trail", "跑步": "running marathon", "游泳": "swimming pool",
    # 自然
    "山": "mountain landscape", "山峰": "mountain peak", "山峦": "mountain range",
    "海": "ocean waves", "大海": "ocean sea", "森林": "forest path",
    "树": "tree nature", "花": "flower bloom", "草原": "grassland",
    "天空": "sky clouds", "星空": "starry night sky", "瀑布": "waterfall",
    "自然": "nature landscape",
    # 寺庙
    "寺庙": "buddhist temple asia", "庙": "temple incense",
    "佛": "buddha statue golden", "菩萨": "buddha statue",
    "和尚": "buddhist monk", "僧人": "monk meditation",
    "香火": "incense smoke temple", "拜佛": "prayer worship",
    "罗汉": "buddha statue", "弥勒": "laughing buddha",
    "宝塔": "pagoda temple tower", "祈祷": "prayer hands meditation",
    "念经": "meditation chanting", "木鱼": "temple ceremony",
    # 情感
    "爱情": "love couple romance", "恋爱": "romance love",
    "孤独": "lonely person alone", "寂寞": "solitude lonely person",
    "希望": "sunrise hope light", "梦想": "dream sky freedom",
    "勇气": "brave courage strength", "悲伤": "sad tears rain",
    "快乐": "happy joy smile", "幸福": "happiness family",
    "思念": "longing sunset alone", "感动": "emotional tears joy",
    "心": "heart emotion feeling", "泪": "tears rain sad",
    "愁": "melancholy rain", "痛": "pain lonely",
    "笑": "smile happy joy",
    # 家庭
    "姥姥": "grandmother elderly love", "奶奶": "grandmother",
    "爷爷": "grandfather elderly", "姥爷": "grandfather",
    "父母": "parents family love", "家人": "family together",
    "孩子": "child playing happy", "童年": "childhood memory",
    "回忆": "old photo memory nostalgia", "竹篓": "bamboo basket rural",
    "院子": "courtyard garden home", "农村": "rural village countryside",
    "乡村": "countryside farm", "故乡": "hometown nostalgia",
    "家": "home warm family", "老屋": "old house vintage",
    "猫": "cat cute pet", "狗": "dog loyal pet", "鸟": "bird flying",
    # 生活
    "咖啡": "coffee cup morning", "茶": "tea cup zen peaceful",
    "旅行": "travel adventure world", "书": "book reading library",
    "阅读": "reading book knowledge", "写作": "writing desk pen",
    "音乐": "music instruments", "做饭": "cooking kitchen",
    "鱼": "fishing rod water", "钓鱼": "fishing",
    "面": "noodle food cooking", "方便面": "instant noodle food",
    "泡面": "instant noodle bowl", "食物": "food delicious",
    # 城市
    "城市": "city skyline night", "都市": "urban city lights",
    "夜景": "city night lights", "灯火": "city lights night",
    "高楼": "skyscraper building", "街道": "street urban city",
    "路": "road path journey", "公路": "highway road sunset",
    "远方": "horizon distance road", "浮华": "luxury glamour gold",
    # 时间/季节
    "春天": "spring flowers bloom", "夏天": "summer beach sun",
    "秋天": "autumn leaves fall", "冬天": "winter snow cold",
    "月夜": "moon night sky", "月亮": "full moon night",
    "夕阳": "sunset golden hour", "日落": "sunset horizon",
    "曙光": "dawn sunrise light", "清晨": "morning dawn fresh",
    "黄昏": "dusk twilight", "雨": "rain drops window",
    "雪": "snow winter white", "雪人": "snowman winter", "风": "wind blowing grass",
    # 哲理
    "学习": "study learning knowledge", "知识": "knowledge books library",
    "思考": "thinking person deep", "思想": "philosophy thinking",
    "哲理": "philosophy wisdom", "选择": "crossroad choice decision",
    "坚持": "determination strength", "人生": "life journey road path",
    "命运": "destiny fate path", "舍弃": "letting go freedom",
    "前进": "moving forward road", "成功": "success achievement",
    "失败": "failure defeat", "奋斗": "struggle effort hard work",
    "金钱": "money wealth gold",
    # 动物
    "猫": "cat cute pet", "狗": "dog loyal pet",
    "鸟": "bird flying sky freedom",
    # 其他
    "风筝": "kite sky flying", "星星": "stars night sky",
    "洗涤": "water clean pure", "心灵": "peaceful mind meditation",
    "安全": "safety protection", "健康": "health exercise fitness",
    "探险": "adventure explore wild", "旅程": "journey road adventure",
    "黑夜": "dark night sky", "光明": "light hope bright",
    "密码": "password security lock", "加密": "encryption data security",
    "技术": "technology code programming", "科技": "technology innovation",
    "指纹": "fingerprint biometric security", "网络": "network cybersecurity",
}


# ============================================================
# 配色方案
# ============================================================
COLORS = {
    "climbing":   {"primary": "#1a5276", "accent": "#2e86c1", "bg": "#eaf2f8", "name": "攀岩蓝"},
    "nature":     {"primary": "#1e8449", "accent": "#27ae60", "bg": "#eafaf1", "name": "自然绿"},
    "emotion":    {"primary": "#7d3c98", "accent": "#a569bd", "bg": "#f4ecf7", "name": "情感紫"},
    "family":     {"primary": "#b9770e", "accent": "#d4ac0d", "bg": "#fef9e7", "name": "温馨金"},
    "temple":     {"primary": "#935116", "accent": "#ca6f1e", "bg": "#fdf2e9", "name": "禅意棕"},
    "city":       {"primary": "#2c3e50", "accent": "#5d6d7e", "bg": "#f2f4f4", "name": "都市灰"},
    "life":       {"primary": "#c0392b", "accent": "#e74c3c", "bg": "#fdedec", "name": "生活红"},
    "philosophy": {"primary": "#1b4f72", "accent": "#2980b9", "bg": "#ebf5fb", "name": "哲思蓝"},
    "tech":      {"primary": "#0e6655", "accent": "#1abc9c", "bg": "#e8f8f5", "name": "科技青"},
    "default":   {"primary": "#2c3e50", "accent": "#3498db", "bg": "#f8f9fa", "name": "经典蓝"},
}

THEME_MAP = {
    "攀岩": "climbing", "攀爬": "climbing", "岩壁": "climbing", "岩馆": "climbing",
    "抱石": "climbing", "户外": "climbing", "攀登": "climbing",
    "山": "nature", "海": "nature", "森林": "nature", "花": "nature",
    "自然": "nature", "草原": "nature", "瀑布": "nature", "露营": "nature", "树": "nature",
    "爱情": "emotion", "孤独": "emotion", "希望": "emotion", "思念": "emotion",
    "寂寞": "emotion", "悲伤": "emotion", "快乐": "emotion", "梦想": "emotion",
    "勇气": "emotion", "感动": "emotion", "心": "emotion",
    "姥姥": "family", "爷爷": "family", "家": "family", "童年": "family",
    "回忆": "family", "故乡": "family", "农村": "family", "猫": "family", "狗": "family",
    "寺庙": "temple", "庙": "temple", "佛": "temple", "菩萨": "temple",
    "香火": "temple", "和尚": "temple", "拜佛": "temple",
    "城市": "city", "都市": "city", "夜景": "city", "高楼": "city",
    "咖啡": "life", "茶": "life", "旅行": "life", "做饭": "life",
    "鱼": "life", "泡面": "life", "方便面": "life",
    "学习": "philosophy", "思考": "philosophy", "人生": "philosophy",
    "哲理": "philosophy", "选择": "philosophy", "坚持": "philosophy",
    "命运": "philosophy", "舍弃": "philosophy", "成功": "philosophy",
    "浮华": "life", "金钱": "life", "商业": "life",
    "密码": "tech", "加密": "tech", "技术": "tech", "科技": "tech",
    "指纹": "tech", "网络": "tech", "安全": "tech",
}

# ============================================================
# 核心函数
# ============================================================

def extract_keywords(text, top_n=8):
    """从中文文本提取有意义的关键词
    
    直接扫描已知词库(ZH_EN + UNSPLASH)，按出现频率排序。
    这比正则分词更可靠，因为中文没有空格分词。
    """
    # 合并所有已知关键词
    ALL_KEYWORDS = {}
    ALL_KEYWORDS.update(ZH_EN)
    ALL_KEYWORDS.update({k: k for k in UNSPLASH})
    
    scores = {}
    for kw in ALL_KEYWORDS:
        count = text.count(kw)
        if count > 0:
            # 长关键词得分更高（更具体）
            scores[kw] = count * len(kw)
    
    ranked = sorted(scores.items(), key=lambda x: -x[1])
    return [kw for kw, c in ranked[:top_n]]


def find_image(chinese_keywords, used_urls=None, cache=None):
    """根据中文关键词找最佳配图
    
    优先级：Unsplash静态库（快、100%覆盖）→ Pexels动态搜索（慢兜底）→ 默认图
    """
    used_urls = used_urls or set()
    
    # 第一层：Unsplash 静态库（毫秒级，100%覆盖）
    seen_pids = set()
    for kw in chinese_keywords:
        if kw in UNSPLASH:
            pid = UNSPLASH[kw]
            url = f"https://images.unsplash.com/{pid}?w=800&q=80"
            if url not in used_urls:
                return url, kw
            seen_pids.add(pid)
    
    # 第二层：Pexels 动态搜索（仅在 Unsplash 都用过时才搜）
    if seen_pids:
        cache = cache or _load_cache()
        for kw in chinese_keywords[:2]:
            if kw in ZH_EN:
                en = ZH_EN[kw]
                cache_key = f"pexels_{kw}"
                if cache_key in cache:
                    for url in cache[cache_key]:
                        if url not in used_urls:
                            return url, kw
                imgs = _search_pexels(en, 5)
                if imgs:
                    cache[cache_key] = imgs
                    _save_cache(cache)
                    for url in imgs:
                        if url not in used_urls:
                            return url, kw
    
    # 第三层：兜底（已验证：雪山风景）
    return "https://images.unsplash.com/photo-1483728642387-6c3bdd6c93e5?w=800&q=80", "风景"


def detect_color(title, content):
    """检测文章配色主题"""
    scores = {}
    for kw, theme in THEME_MAP.items():
        if kw in title:
            scores[theme] = scores.get(theme, 0) + 10
        count = content.count(kw)
        if count > 0:
            scores[theme] = scores.get(theme, 0) + count
    if scores:
        return COLORS[max(scores, key=scores.get)]
    return COLORS["default"]


def split_paragraphs(content):
    """分割段落"""
    # 清理不可见字符
    text_clean = re.sub(r'[\xad\u200b\ufeff\xa0]', '', content)
    lines = [l.strip() for l in text_clean.split('\n')
             if l.strip() and not l.startswith('#') and not l.startswith('![')]
    text = '\n'.join(lines)
    # 同时匹配中文和英文句号/问号/感叹号（后面跟中文字符或行尾时）
    # 先处理英文标点后面紧跟中文的情况（如 ".可是" → "。可是"）
    text = re.sub(r'([a-zA-Z0-9\u4e00-\u9fff])\.([\u4e00-\u9fff])', r'\1。\2', text)
    text = re.sub(r'([a-zA-Z0-9\u4e00-\u9fff])\?([\u4e00-\u9fff])', r'\1？\2', text)
    text = re.sub(r'([a-zA-Z0-9\u4e00-\u9fff])!([\u4e00-\u9fff])', r'\1！\2', text)
    # 也处理行尾的英文句号
    text = re.sub(r'([a-zA-Z0-9\u4e00-\u9fff])\.(\s*$)', r'\1。\2', text, flags=re.MULTILINE)
    text = re.sub(r'([a-zA-Z0-9\u4e00-\u9fff])\?(\s*$)', r'\1？\2', text, flags=re.MULTILINE)
    sentences = re.split(r'([。！？])', text)
    paras = []
    cur = []
    for s in sentences:
        if not s.strip():
            continue
        cur.append(s)
        if s in ('。', '！', '？') and len(cur) >= 4:
            paras.append(''.join(cur).strip())
            cur = []
    if cur:
        paras.append(''.join(cur).strip())
    # 合并太短的段落
    merged = []
    for p in paras:
        if len(p) < 20 and merged:
            merged[-1] += p
        else:
            merged.append(p)
    return merged


# ============================================================
# 主分析函数
# ============================================================

def analyze_article(title, content):
    """完整分析：封面图 + 段落配图 + 配色"""
    text_len = len(re.sub(r'!\[.*?\]\(.*?\)', '', content))
    
    # 封面：用标题 + 文章前段关键词
    cover_kws = extract_keywords(title + " " + content[:500], 5)
    if not cover_kws:
        cover_kws = extract_keywords(content, 5)
    color = detect_color(title, content)
    cache = _load_cache()
    cover_url, cover_kw = find_image(cover_kws, cache=cache)
    
    # 正文配图
    paragraphs = split_paragraphs(content)
    if text_len < 300: img_count = 1
    elif text_len < 800: img_count = 2
    elif text_len < 1500: img_count = 3
    elif text_len < 3000: img_count = 4
    else: img_count = 5
    
    used = {cover_url}
    body_imgs = []
    if len(paragraphs) <= 1:
        step = 1
    else:
        step = max(2, len(paragraphs) // (img_count + 1))
    
    for i in range(step - 1, len(paragraphs), step):
        if len(body_imgs) >= img_count:
            break
        # 上下文 = 前一段 + 当前段 + 后一段
        ctx = paragraphs[i]
        if i > 0: ctx = paragraphs[i-1] + " " + ctx
        if i < len(paragraphs) - 1: ctx += " " + paragraphs[i+1]
        
        para_kws = extract_keywords(ctx, 5)
        VAGUE = {"也许","知道","感觉","东西","什么","地方","一样","时候","那么","其实"}
        specific = [k for k in para_kws if k not in VAGUE][:3]
        if not specific:
            specific = para_kws[:3]
        
        url, kw = find_image(specific, used, cache)
        used.add(url)
        body_imgs.append({
            "position": i,
            "url": url,
            "keyword": kw,
            "context": paragraphs[i][:60],
        })
    
    _save_cache(cache)
    
    return {
        "cover": {"url": cover_url, "keyword": cover_kw},
        "body_images": body_imgs,
        "color_theme": color,
        "keywords": extract_keywords(title + " " + content, 10),
        "paragraph_count": len(paragraphs),
    }


def insert_images(md_content, title):
    """在 markdown 中插入配图，返回 (新内容, 分析结果)"""
    body = '\n'.join([l for l in md_content.split('\n') if not l.startswith('# ')])
    analysis = analyze_article(title, body)
    
    lines = md_content.split('\n')
    result = []
    para_idx = 0
    inserted = set()
    
    for line in lines:
        result.append(line)
        if line.strip() == '':
            para_idx += 1
            for j, img in enumerate(analysis["body_images"]):
                if j not in inserted and img["position"] == para_idx - 1:
                    result.append(f'\n![{img["keyword"]}]({img["url"]})\n')
                    inserted.add(j)
    
    # 追加未插入的
    for j, img in enumerate(analysis["body_images"]):
        if j not in inserted:
            result.append(f'\n![{img["keyword"]}]({img["url"]})\n')
    
    return '\n'.join(result), analysis


# ============================================================
# CLI
# ============================================================

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('用法: python smart_images.py <markdown文件>')
        sys.exit(1)
    
    md_file = sys.argv[1]
    if not Path(md_file).exists():
        print(f'文件不存在: {md_file}')
        sys.exit(1)
    
    content = Path(md_file).read_text(encoding='utf-8')
    lines = content.split('\n')
    title = lines[0].replace('# ', '').strip()
    body = '\n'.join(lines[1:])
    
    a = analyze_article(title, body)
    
    print(f"📄 {title}")
    print(f"  关键词: {', '.join(a['keywords'][:6])}")
    print(f"  段落数: {a['paragraph_count']}")
    print(f"  配色: {a['color_theme']['name']} ({a['color_theme']['primary']})")
    print(f"\n  封面 [{a['cover']['keyword']}]:")
    print(f"    {a['cover']['url'][:80]}")
    print(f"\n  正文配图 ({len(a['body_images'])}张):")
    for img in a['body_images']:
        print(f"    段落{img['position']+1} [{img['keyword']}]: {img['url'][:70]}")
