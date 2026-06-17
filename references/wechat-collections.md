# WeChat Collection (合集) Management

## Overview

WeChat collections allow grouping articles into series (e.g., "AI专家养成计划·早课", "AI专家养成计划·晚课"). **The WeChat API does NOT support collection operations** — all collection management must be done manually through the MP web interface.

## Workflow

1. User creates collections in WeChat MP backend (合集管理)
2. User shares collection links (format: `https://mp.weixin.qq.com/mp/appmsgalbum?__biz=...&action=getalbum&album_id=...`)
3. Store collection info in `wechat-collections.json` alongside the series files
4. After each article publish, remind user to manually add the article to the correct collection

## Collection Config Format

```json
{
  "collections": {
    "早课": {
      "album_id": "4522388014890975236",
      "name": "AI专家养成计划·早课",
      "url": "https://mp.weixin.qq.com/mp/appmsgalbum?__biz=...&action=getalbum&album_id=4522388014890975236#wechat_redirect"
    },
    "晚课": {
      "album_id": "4522393809204510724",
      "name": "AI专家养成计划·晚课",
      "url": "https://mp.weixin.qq.com/mp/appmsgalbum?__biz=...&action=getalbum&album_id=4522393809204510724#wechat_redirect"
    },
    "午课": {
      "album_id": "4522391678464524290",
      "name": "AI专家养成计划·午课",
      "url": "https://mp.weixin.qq.com/mp/appmsgalbum?__biz=...&action=getalbum&album_id=4522391678464524290#wechat_redirect"
    }
  }
}
```

## API Attempts (All Failed with 404)

```
POST /cgi-bin/album/add → 404
POST /cgi-bin/album/get → 404
POST /cgi-bin/album/operate → 404
POST /cgi-bin/article/album/add → 404
POST /cgi-bin/article/album/operate → 404
```

**Conclusion**: Collection management is web-only as of 2026-05.

## After Publish Checklist

After publishing each article:
1. ✅ Article published as draft
2. ✅ Article published to WordPress (if applicable)
3. ⚠️ **Remind user**: "请在公众号后台把这篇文章添加到「XXX」合集"
4. ✅ Update state JSON

## Pitfall

Cannot auto-add articles to collections via API. Always remind user to do it manually after each publish.
