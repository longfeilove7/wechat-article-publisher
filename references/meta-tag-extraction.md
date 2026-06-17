## Meta Tag Extraction for Article Details (confirmed 2026-06-06)

For quick article enrichment without full page parsing, extract og:title and og:description from meta tags. Works for The Verge, TechCrunch, and most sites using Open Graph protocol:

```bash
curl -sL -A "Mozilla/5.0" "ARTICLE_URL" 2>/dev/null | grep -oP '<meta[^>]*(description|title)[^>]*>' | head -5
```

Returns lines like:
```
<meta property="og:title" content="Article Title Here"/>
<meta property="og:description" content="Short summary of the article"/>
```

This is faster and more reliable than parsing full article bodies (which are often JS-rendered).

## The Verge Article URLs from Section Pages (confirmed 2026-06-06)

Extract recent article links by filtering high-numbered IDs:
```bash
curl -sL -A "Mozilla/5.0" "https://www.theverge.com/ai-artificial-intelligence" 2>/dev/null \
  | grep -oP 'href="/[^"]*94[0-9]*/[^"]*"' | head -20
```
The `94` prefix filters for recent 2026 articles (IDs increment over time). Then fetch each with meta tag extraction.

## TechCrunch Article URLs from Category Pages (confirmed 2026-06-06)

Extract both URLs and titles in one pass:
```bash
curl -sL -A "Mozilla/5.0" "https://techcrunch.com/category/artificial-intelligence/" 2>/dev/null \
  | grep -oP 'href="https://techcrunch.com/2026/06/[^"]*"[^>]*>[^<]+' \
  | sed 's/href="//;s/"[^>]*>/\n/'
```
Returns interleaved URLs and titles. Note: the date portion (`2026/06`) in the pattern needs updating for different months.
