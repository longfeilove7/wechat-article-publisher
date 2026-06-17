# Keyword Mapping Gaps — ZH_EN without UNSPLASH entry

When a Chinese keyword exists in `ZH_EN` but has no corresponding entry in `UNSPLASH`,
articles about that topic will get zero body images (unless Pexels dynamic search works,
which is currently blocked by Cloudflare 403).

## How to detect gaps

```bash
python3.14 -c "
import sys; sys.path.insert(0, 'scripts')
from smart_images import ZH_EN, UNSPLASH
missing = [k for k in ZH_EN if k not in UNSPLASH]
for k in sorted(missing):
    print(f'  {k} -> {ZH_EN[k]}')
print(f'\nTotal gaps: {len(missing)}')
"
```

## Known gaps (update when found)

| ZH keyword | EN search term | Status | Notes |
|-----------|---------------|--------|-------|
| 攀岩鞋 | climbing shoes | ❌ Missing | 2026-05-10: article `攀岩鞋的保养方法.md` got 0 body images |
| 安全 | safety protection | ❌ Missing | Climbing safety articles |
| 探险 | adventure explore wild | ❌ Missing | Overlaps with "户外" |
| 健康 | health exercise fitness | ❌ Missing | Wellness articles |
| 阅读 | reading book knowledge | ❌ Missing | Overlaps with "书" |
| 做饭 | cooking kitchen | ❌ Missing | No article used yet |
| 钓鱼 | fishing | ❌ Missing | No article used yet |
| 奋斗 | struggle effort hard work | ❌ Missing | Motivation articles |
| 失败 | failure defeat | ❌ Missing | Overlaps with "成功" |
| 旅程 | journey road adventure | ❌ Missing | Overlaps with "路" |
| 知识 | knowledge books library | ❌ Missing | Overlaps with "学习" |

## How to fix a gap

1. Find a verified Unsplash photo ID for the keyword
2. Verify the URL returns 200: `curl -sI "https://images.unsplash.com/photo-XXXXX?w=400&q=60" | head -1`
3. **Visually verify** with `vision_analyze` to confirm actual content matches
4. Add to `UNSPLASH` dict in `scripts/smart_images.py`
5. Optionally add to `THEME_MAP` if it belongs to a specific color theme
6. Update this reference table with status ✅

## Priority gaps (攀岩主题文章常见)

These are most likely to appear in climbing-articles queue:
- 攀岩鞋 (climbing shoes) — multiple shoe-related articles
- 安全 (safety) — climbing safety articles
- 探险 (adventure) — outdoor adventure articles
- 健康 (health) — fitness/wellness articles
