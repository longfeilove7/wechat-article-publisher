# News Brief: Search Patterns for AI News (Cron Environment)

## Environment Constraints (as of 2026-05-27)

Search engines blocked from this server:
- ❌ Google (timeout / returns 29 chars)
- ❌ Brave Search (timeout / empty)
- ❌ DuckDuckGo (timeout / empty)
- ❌ Bing (returns homepage HTML, no search results — redirect to cn.bing.com)
- ❌ Reddit (IPv6 unreachable, timeout even with IPv4)
- ❌ Google News RSS (timeout)
- ❌ Reuters (empty HTML, JS-rendered)
- ❌ 36kr main articles (empty, JS-rendered — but newsflashes page works, see below)

HTML page scraping is unreliable (JS-rendered pages return empty content).

⚠️ **IPv6 issue (2026-05-26 confirmed)**: Many external sites timeout or return "Network is unreachable" when using default socket settings. **Always use `curl -4` (force IPv4) or Python `socket.AF_INET` override.** This affects urllib, requests, and all network calls.

### ✅ Reliable: RSS Feeds (BEST method for English sources, confirmed 2026-05-24)

RSS/XML feeds work perfectly — server-rendered, no JS needed, structured data with titles, dates, descriptions, links.

**English AI News RSS feeds:**
```bash
# TechCrunch MAIN feed — ALL categories, 20+ items, BEST fallback when category feed is sparse (confirmed 2026-06-03)
# Includes AI news (OpenAI, Microsoft, Google) mixed with general tech. Filter with grep for AI keywords.
curl -4 -sL --max-time 15 "https://techcrunch.com/feed/"

# TechCrunch AI — RSS 2.0, last 10 items (AI-specific subset, sometimes fewer items)
curl -4 -sL --max-time 15 "https://techcrunch.com/category/artificial-intelligence/feed/"

# The Verge AI — Atom feed, excellent summaries
curl -4 -sL --max-time 15 "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml"

# Ars Technica Biz & IT (general tech, filter for AI)
curl -4 -sL --max-time 15 "https://feeds.arstechnica.com/arstechnica/technology-lab"

# MIT Technology Review
curl -4 -sL --max-time 15 "https://www.technologyreview.com/feed/"
```

### ✅ Reliable: Direct HTML Scraping (confirmed 2026-05-30)

| Source | Type | Best For | Extraction |
|--------|------|----------|------------|
| IT之家 ithome.com | Chinese | Breaking AI/tech news, product launches | `title="..."` attrs on tag page; `<p>` tags on articles |
| 量子位 qbitai.com | Chinese | AI research, model releases | Plain text spans (not heading tags) |
| 36kr newsflashes | Chinese | Breaking funding/product news | Plain text grep (newsflashes page only) |
| The Decoder | English | Research papers, model releases | `<p>` tags, very clean |
| Ars Technica | English | Long-form AI coverage | `<p>` tags, 50+ char matches |
| TechCrunch | English | Startup funding, product launches | `<h2>`/`<h3>` titles only |
| The Verge | English | Consumer AI products | `<h2>`/`<h3>` titles only |

**The Decoder (the-decoder.com)** — Excellent AI-specific news source, clean HTML, no JS rendering. Best for research papers, model releases, and AI policy.
```bash
curl -4 -sL "https://the-decoder.com/" -H "User-Agent: Mozilla/5.0" --max-time 20
# Titles appear as <h2> or <h3> with nested <a> tags
# Article URLs: https://the-decoder.com/slug/
# ⚠️ 2026-06-05: <h2>/<h3> regex returned empty — page structure may have changed
#   Fallback: grep -oP '>[^<]{15,150}<' and filter for AI keywords
```

**Ars Technica AI section** — Reliable HTML scraping, long-form coverage. ⚠️ 2026-06-13: `<h2>` title regex returned empty — page structure may have changed (same issue as The Decoder). Fallback to RSS feed (`https://feeds.arstechnica.com/arstechnica/technology-lab`) for title extraction.
```bash
curl -4 -sL "https://arstechnica.com/ai/" -H "User-Agent: Mozilla/5.0" --max-time 20
# Titles as link text in <a> tags, URLs: /ai/YYYY/MM/slug/
# Article content in <p> tags (confirmed 2026-05-27)
```

**TechCrunch** — Works for titles via HTML scraping. Article detail pages also return clean `<p>` content via curl (confirmed 2026-06-12).
```bash
curl -4 -sL "https://techcrunch.com/category/artificial-intelligence/" -H "User-Agent: Mozilla/5.0" --max-time 20
# Titles extracted via: <h2> or <h3> with nested <a> tags
# Regex: r'<h[23][^>]*>.*?<a[^>]*>([^<]+)</a>' (confirmed 2026-05-27)

# Article detail extraction (confirmed 2026-06-12 — works for body text):
curl -4 -sL --max-time 15 -H "User-Agent: Mozilla/5.0" "https://techcrunch.com/2026/06/11/slug/" -o /tmp/tc_article.html
grep -oP '<p[^>]*>[^<]{50,}</p>' /tmp/tc_article.html | sed 's/<[^>]*>//g' | head -8
```

**The Verge AI** — Two extraction paths depending on source format:
```bash
# PATH 1: HTML page — JSON-LD in page source (confirmed 2026-05-31)
curl -4 -sL "https://www.theverge.com/ai-artificial-intelligence" -H "User-Agent: Mozilla/5.0" --max-time 20 -o /tmp/verge_ai.html
# Best method: extract headlines from embedded JSON-LD data
grep -oP '"headline":"[^"]*"' /tmp/verge_ai.html | head -15
# Also works: '"description":"[^"]*"' for article summaries

# PATH 2: RSS/Atom feed — ⚠️ JSON-LD grep does NOT work on RSS XML (confirmed 2026-06-12)
curl -4 -sL "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml" -o /tmp/verge_ai.xml
# The RSS is Atom format with CDATA-wrapped HTML titles like: <title type="html"><![CDATA[Siri is good now??]]></title>
# ⚠️ 2026-06-13: sed + grep '<title>' + sed replacement returns EMPTY — CDATA wrapper not stripped correctly
# ✅ Working approach: grep for CDATA content directly
grep -oP 'CDATA\[[^]]*\]' /tmp/verge_ai.xml | sed 's/CDATA\[//;s/\]$//' | grep -v '^<' | head -15
# Or use Python xml.etree with atom namespace (see "Parsing RSS Feeds in Python" below)
```

**IT之家 ithome.com** — Excellent Chinese AI/tech news source, confirmed 2026-05-30. Clean HTML, no JS rendering for titles. AI tag page returns ~20 recent articles with full titles in `title="..."` attributes.

**36kr newsflashes (快讯)** — Breaking tech/funding news, confirmed working 2026-06-01. Use the newsflashes page specifically (not article pages which are JS-rendered).

**36kr AI Listing Page (BEST Chinese source, confirmed 2026-06-04)** — Returns 15-20 articles with structured JSON metadata. Each `templateMaterial` object contains: `widgetTitle` (title), `summary` (subtitle), `authorName`, `publishTime` (Unix timestamp), `widgetImage` (cover image URL), `itemId` (article ID for URL construction).
```bash
curl -4 -sL --max-time 15 -H "User-Agent: Mozilla/5.0" "https://www.36kr.com/information/AI/" -o /tmp/36kr_ai.html
# Clean title list:
grep -oP '"widgetTitle":"[^"]*"' /tmp/36kr_ai.html | sed 's/"widgetTitle":"//g;s/"$//g'
# Clean summary list (short description for each article):
grep -oP '"summary":"[^"]*"' /tmp/36kr_ai.html | sed 's/"summary":"//g;s/"$//g'
# Full structured data (title + summary + author + image):
grep -oP '"templateMaterial":\{[^}]*\}' /tmp/36kr_ai.html
# Article detail pages: https://www.36kr.com/p/{itemId}
# Note: article detail pages are JS-rendered; only meta description works via curl
curl -4 -sL --max-time 15 -H "User-Agent: Mozilla/5.0" "https://www.36kr.com/p/{itemId}" -o /tmp/36kr_article.html
grep -oP 'description[^,]{0,300}' /tmp/36kr_article.html | head -1
```

**36kr newsflashes (快讯):**
```bash
curl -4 -sL --max-time 15 "https://www.36kr.com/newsflashes" -H "User-Agent: Mozilla/5.0" -o /tmp/36kr.html
# Extract headlines + descriptions (15-300 chars)
grep -oP '>[^<]{15,300}<' /tmp/36kr.html | sed 's/^>//; s/<$//' | grep -P '(获悉|报道|宣布|推出|完成|融资|上市|发布)' | head -20
# Filter for AI-specific items
grep -iP '(AI|模型|智能|OpenAI|GPT|Claude|Gemini|大模型|融资|机器人|芯片|英伟达|谷歌|微软|苹果|百度|阿里|字节|腾讯)'
```

**量子位 qbitai.com** — Chinese AI research/model news. Content is in plain text within `<div>` spans, NOT in `<h2-4>` tags (confirmed 2026-06-01).
```bash
curl -4 -sL "https://www.qbitai.com/" -H "User-Agent: Mozilla/5.0" --max-time 15
# ❌ Does NOT work: grep -oP '<h[2-4][^>]*>.*?</h[2-4]>' — returns nothing
# ✅ Works: extract plain text spans
grep -oP '>[^<]{15,150}<' | sed 's/^>//; s/<$//' | grep -P '(AI|模型|智能|大模型|GPT|OpenAI|融资|发布|机器人|芯片)'
```

**Individual article pages** (confirmed 2026-05-30): Full content loads server-side in `<p>` tags. Date format: `YYYY/M/D H:M:S`. Use browser tool for best results (accessibility tree captures all text):
```python
# Via browser: navigate to article URL, snapshot gives title (h1), date, and full paragraph text
# Via curl: content is also available but may need more parsing
curl -4 -sL "https://www.ithome.com/0/957/446.htm" -H "User-Agent: Mozilla/5.0" --max-time 30 -o /tmp/art.html
```

⚠️ **IT之家 article detail extraction**: Use `browser_navigate` + `browser_snapshot(full=True)` for individual articles — the accessibility tree gives clean title, date, and paragraph text without regex gymnastics. Curl works for titles but article bodies need more parsing.

### Parsing qbitai.com Articles in Python

| Source | Status | Notes |
|--------|--------|-------|
| 36kr/newsflashes | ⚠️ | **Breakfast flashes page works** (107KB, confirmed 2026-06-01). Use `grep -oP '>[^<]{15,150}<'` to extract headlines + short descriptions. Content includes funding, product launches, market moves. Main 36kr article pages remain JS-rendered. |
| 36kr AI listing | ✅ | **Best Chinese AI news source (confirmed 2026-06-04)**. The `/information/AI/` page returns rich structured JSON via `grep -oP '"templateMaterial":\{[^}]*\}'`. Each item has: `widgetTitle`, `summary`, `authorName`, `publishTime`, `widgetImage`, `itemId`. Article URLs: `https://www.36kr.com/p/{itemId}`. Also `grep -oP '"widgetTitle":"[^"]*"'` for clean title list. Returns 15-20 articles. |

### ❌ Unreliable Sources (confirmed 2026-05-27)

| Source | Status | Issue |
|--------|--------|-------|
| Google News | ❌ | Timeout / JS-rendered |
| Reuters | ❌ | Empty HTML, JS-rendered |
| VentureBeat | ❌ | Empty HTML returned |
| DuckDuckGo | ❌ | Timeout |

### Parsing RSS Feeds in Python

Use `xml.etree.ElementTree`. Two formats exist:

```python
from xml.etree import ElementTree as ET

# RSS 2.0 (TechCrunch, Ars Technica, 36kr)
root = ET.fromstring(xml_string)
for item in root.findall('.//item')[:10]:
    title = item.find('title').text or ''
    link = item.find('link').text or ''
    desc = item.find('description').text or ''
    date = item.find('pubDate').text or ''

# Atom (The Verge)
ns = {'atom': 'http://www.w3.org/2005/Atom'}
for entry in root.findall('.//atom:entry', ns)[:10]:
    title = entry.find('atom:title', ns).text or ''
    link = entry.find('atom:link', ns).get('href', '')
    summary = entry.find('atom:summary', ns)
    desc = summary.text[:300] if summary is not None and summary.text else ''
```

### Quick RSS Extraction with sed/grep (confirmed 2026-05-31)

For fast extraction without Python, use sed to isolate items then grep for fields:

```bash
# TechCrunch MAIN RSS — extract all items with AI keyword filter (recommended for 午课速报)
curl -4 -sL --max-time 15 "https://techcrunch.com/feed/" \
  | sed -n '/<item>/,/<\/item>/p' \
  | grep -E '<title>|<link>|<pubDate>|<description>' \
  | grep -iE 'AI|GPT|OpenAI|Claude|Gemini|LLM|artificial.intelligence|deepfake|model|agent|Codex|Scout'

# TechCrunch AI RSS — extract structured items (AI-specific feed)
curl -4 -sL --max-time 15 "https://techcrunch.com/category/artificial-intelligence/feed/" \
  | sed -n '/<item>/,/<\/item>/p' \
  | grep -E '<title>|<link>|<pubDate>|<description>'

# This gives clean output like:
# <title>Article Title</title>
# <link>https://techcrunch.com/2026/05/30/slug/</link>
# <pubDate>Sat, 30 May 2026 16:30:00 +0000</pubDate>
# <description><![CDATA[Short summary]]></description>
```

This is faster than Python XML parsing and works well for quick news gathering.

### Parsing qbitai.com Articles in Python

```python
import re, urllib.request

headers = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}

# Get article list from homepage
req = urllib.request.Request("https://www.qbitai.com/", headers=headers)
html = urllib.request.urlopen(req, timeout=15).read().decode()
urls = re.findall(r'href="(https://www.qbitai.com/\d{4}/\d{2}/[^\"]+)"', html)
urls = list(dict.fromkeys(urls))  # dedupe

# Fetch each article
for url in urls[:10]:
    req = urllib.request.Request(url, headers=headers)
    html = urllib.request.urlopen(req, timeout=15).read().decode()
    title = re.search(r'<h1[^>]*>(.*?)</h1>', html, re.DOTALL)
    title = re.sub(r'<[^>]+>', '', title.group(1)).strip() if title else ""
    paras = re.findall(r'<p[^>]*>(.*?)</p>', html, re.DOTALL)
    text = ' '.join(re.sub(r'<[^>]+>', '', p) for p in paras[:5])
    text = re.sub(r'\s+', ' ', text).strip()
    # title + text[:300] gives good summary
```

### Getting Article Details

Fetch individual articles for enrichment. Article pages contain JSON-LD with `articleBody`:
```bash
curl -4 -sL --max-time 15 -H "User-Agent: Mozilla/5.0" "ARTICLE_URL" \
  | python3.14 -c "import sys,re; html=sys.stdin.read(); text=re.sub(r'<[^>]+>',' ',html); text=re.sub(r'\s+',' ',text); print(text[:3000])"
```
Or grep for `"articleBody"` in raw HTML to get clean text from JSON-LD structured data.

**Ars Technica article content extraction** (confirmed 2026-05-27):
```python
# Content is in plain <p> tags within the page
matches = re.findall(r'<p[^>]*>([^<]{50,})</p>', html, re.DOTALL)
# Filter out short fragments, take first 6-8 for a good summary
```

**The Decoder article content extraction** (confirmed 2026-05-27):
```python
# Clean <p> tags with substantial content
matches = re.findall(r'<p>([^<]{50,})</p>', html, re.DOTALL)
# Very clean text, no JS artifacts
```

## ⚠️ Pitfall: Browser-Based Search Is Unreliable for News (2026-06-10)

**Do NOT use `browser_navigate` to search for news.** Google times out, Bing returns sparse results or redirects to cn.bing.com, and JS-rendered sites (Reuters, VentureBeat, most article pages) return empty content. Even when pages load, the browser snapshot often misses structured data.

**Confirmed failures (2026-06-10)**:
- Google search: timeout after 60 seconds
- DuckDuckGo: timeout
- TechCrunch article pages: timeout
- The Decoder: timeout
- xix.ai: timeout
- CSDN article pages: 403 Forbidden
- Bing search: works but sparse, redirects to cn.bing.com

**Correct approach**: Use `curl -4` with RSS feeds and HTML scraping per the recommended flow below. This takes ~30 seconds total and covers both English and Chinese sources reliably.

## ⚠️ Pitfall: Subagent Delegation for Web Search (2026-05-24, confirmed 2026-05-31)

**Do NOT use delegate_task for web search gathering.** The subagent consistently fails to actually execute tool calls — returns summaries of memory searches instead of fetching URLs. Confirmed broken across multiple sessions (2026-05-24, 2026-05-26, 2026-05-27, 2026-05-31). Even with `toolsets: ['web']`, the subagent only has memory tools, not browser/curl.

**Correct approach**: Do RSS fetching and HTML scraping directly using `execute_code` or `terminal`. The search approach is fast enough (~30s for all sources) that parallelization via subagents isn't needed.

## ⚠️ Pitfall: Security Scanner Blocks curl | python3 Pipes (2026-06-04)

The tirith security scanner blocks `curl ... | python3 -c "..."` commands in cron mode. The scanner flags this as "Pipe to interpreter" (HIGH risk).

**Workaround**: Download to a temp file first, then process separately:
```bash
# ❌ Blocked: curl -sL URL | python3 -c "import sys; ..."
# ✅ Allowed:
curl -4 -sL --max-time 15 -H "User-Agent: Mozilla/5.0" URL -o /tmp/page.html
grep -oP 'pattern' /tmp/page.html
```

## ⚠️ Pitfall: execute_code Blocked in Cron Mode (2026-06-04)

`execute_code` is disabled in cron jobs (security restriction: "Cron jobs run without a user present to approve it"). Use `terminal` for all shell commands and `read_file`/`write_file`/`patch` for file operations.

**Workaround for RSS XML parsing**: Use `search_files` tool to grep inside saved XML files. This works because search_files uses ripgrep internally and is not blocked in cron mode:
```bash
# 1. Download RSS to file (use curl -4)
curl -4 -sL --max-time 15 "https://techcrunch.com/category/artificial-intelligence/feed/" -o /tmp/tc_ai.xml

# 2. Use search_files to extract titles
search_files(pattern='<title>', path='/tmp/tc_ai.xml', output_mode='content')

# 3. Use read_file to inspect specific sections by line number
read_file(path='/tmp/tc_ai.xml', offset=30, limit=50)
```
For structured extraction, download multiple RSS feeds to `/tmp/`, then use `search_files` with regex patterns to find AI-related items across all files at once. Confirmed working 2026-06-07.

## ⚠️ Pitfall: Always Force IPv4 (2026-05-26)

External HTTP requests frequently timeout or fail with "Network is unreachable" when the system defaults to IPv6.

**Fix**: Always use `curl -4` flag, or in Python:
```python
import socket
orig_getaddrinfo = socket.getaddrinfo
def getaddrinfo_ipv4(host, port, family=0, type=0, proto=0, flags=0):
    return orig_getaddrinfo(host, port, socket.AF_INET, type, proto, flags)
socket.getaddrinfo = getaddrinfo_ipv4
```

## Recommended Search Flow for 午课速报

⚠️ **CRITICAL**: Two mistakes that waste 5+ minutes each session:
1. **NEVER use delegate_task for web search** — subagent only has memory tools, not curl/browser (see pitfall below)
2. **ALWAYS use `curl -4`** — without it, IPv6 causes silent timeouts on many sites (see pitfall below)

Follow this flow directly using terminal/execute_code:

1. **Fetch Chinese sources (start here — richest data)**: 36kr AI listing page (`https://www.36kr.com/information/AI/`) — returns 15-20 articles with structured JSON (widgetTitle, summary, authorName, publishTime, itemId). Use `curl -4 -sL --max-time 15 -H "User-Agent: Mozilla/5.0"` then `grep -oP '"widgetTitle":"[^"]*"'` for titles or `grep -oP '"templateMaterial":\{[^}]*\}'` for full data. Article details: `https://www.36kr.com/p/{itemId}` (meta description works via curl; full content is JS-rendered).
2. **Fetch English sources (RSS)**: TechCrunch MAIN feed (`https://techcrunch.com/feed/`) — filter with AI keywords. Also try Ars Technica, The Verge RSS feeds via `curl -4`
3. **Fetch AI-specific sources (HTML)**: The Decoder homepage via `curl -4` (excellent for research/model news)
4. **Additional Chinese sources**: IT之家 AI tag (`https://www.ithome.com/tag/AI`) via `curl -4` (confirmed 2026-05-30), 36kr newsflashes for breaking items, qbitai.com homepage as backup
4. **Filter**: Scan for AI-related items (keywords: AI, 大模型, GPT, Claude, Gemini, LLM, 人工智能, 融资, 模型, OpenAI, DeepSeek, Google)
5. **Enrich**: Fetch 3-5 top article pages for details (Ars Technica: `<p>` tags; The Decoder: `<p>` tags; qbitai: `<h1>` + `<p>`)
6. **Select**: Pick 4-5 most impactful stories, prioritize: 技术突破 > 融资/合作 > 政策法规 > 行业应用
7. **Fallback**: If RSS fails, try direct HTML scraping. If The Decoder fails, try Ars Technica. If qbitai fails, try 36kr RSS.

## Article Format

- Title: `DayXX——午课 [当日热点关键词]` (pure text, no emoji)
- 4-5 news items: 事实陈述 + 行业影响 + 简短点评
- Structure: 开场白 → 速报摘要 → 新闻详情 → 行业洞察 → 读者互动

### Day Numbering Formula

Day01 = May 18, 2026 (Sunday). DayXX = (date - May 18) + 1.

| Date | Day |
|------|-----|
| May 18 | Day01 |
| May 25 | Day08 |
| Jun 1 | Day15 |
| Jun 7 | Day21 |

Quick calc: `(day_of_month - 18) + 1` for May; `(31 - 18 + 1) + (day_of_month)` = `14 + day_of_month` for June; `(14 + 30) + day_of_month` = `44 + day_of_month` for July; `(44 + 31) + day_of_month` = `75 + day_of_month` for August. Always zero-pad to 2 digits (Day01, Day08, Day21).

### 午间速报 Markdown Template (confirmed 2026-06-07)

```markdown
# DayXX——午课 [关键词]

[开场白：2-3句概括当日主题，制造阅读兴趣]

## 速报摘要

[整体趋势概述，3-4句话提炼当天新闻的底层逻辑，将多条新闻串联]

## 新闻详情

### [新闻标题1]

[事实陈述：2-3句话]

**行业影响**：[1-2句话分析]

**与你的关系**：[1-2句话说明普通用户关联]

### [新闻标题2-5]
[同上结构]

## 行业洞察

[综合分析：将多条新闻串联成趋势判断，3-4段。不要简单重复新闻内容，要提炼出底层逻辑和趋势]

## 读者互动

[设置投票或讨论问题，4个选项 A/B/C/D]

---

*本文信息来源：[列出来源]*
*发布时间：YYYY年M月D日*
```

### Cover Image Generation

Use `scripts/cover_gen.py` with short title + subtitle:
```bash
python3.14 scripts/cover_gen.py 'DayXX——午课 关键词' '关键词1 / 关键词2 / 关键词3' /tmp/cover_dayXX.jpg
```
Title max ~15 chars, subtitle max ~40 chars for best visual result.

## Tested Regex Patterns (confirmed 2026-05-27)

| Site | Pattern | Notes |
|------|---------|-------|
| TechCrunch | `r'<h[23][^>]*>.*?<a[^>]*>([^<]+)</a>'` | Titles only from listing pages |
| TechCrunch articles | `r'<p[^>]*>([^<]{50,})</p>'` | Article body content works via curl (confirmed 2026-06-12) |
| Ars Technica | `r'<p[^>]*>([^<]{50,})</p>'` | Article content works well |
| The Decoder | `r'<p>([^<]{50,})</p>'` | Very clean, no JS artifacts |
| The Verge | `'"headline":"[^"]*"'` via grep | JSON-LD in page source, 15-20 headlines (confirmed 2026-05-31) |
| The Verge RSS | `CDATA\[[^]]*\]` via grep | Atom feed has CDATA-wrapped HTML titles; sed/grep on `<title>` tag returns empty (confirmed 2026-06-13) |
| Ars Technica titles | `r'<h2[^>]*>.*?<a[^>]*>([^<]+)</a>'` | Title extraction from section pages |
| IT之家 tag page | `title="[^"]{10,}"` via grep | Titles in `title` attribute, 20+ items |
| IT之家 article URLs | `href=".../0/\d+/\d+\.htm"` via grep | Article URL pattern |
| IT之家 article content | `browser_snapshot(full=True)` recommended | `<p>` tags work via curl but browser is cleaner |
