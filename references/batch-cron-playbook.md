# Batch Cron Publishing Playbook

## Cron Job Execution Flow

When running as a scheduled cron job (e.g., daily 2 articles), follow this exact sequence:

```
1. Read _state.json → extract queue[0:2]
2. For each article (sequential, one at a time):
   a. Check publish/ for pre-formatted version (same filename + _cover.jpg)
      - If found in publish/, use that version instead of original
      - publish/ versions are pre-reformatted and ready to publish
   b. python3.14 scripts/publish_wechat.py <file> --dry-run
   c. Extract image URLs from preview HTML
   d. vision_analyze each external image URL
   e. python3.14 scripts/publish_wechat.py <file>
   f. IMMEDIATELY update _state.json (don't wait for next article)
3. Write today's date to stamp file
4. Report results
```

## Critical Rules for Cron Execution

### State updates must be per-article
- Update `_state.json` after EACH successful publish, not batched at the end
- Reason: if article 2 fails but state wasn't updated, cron restart will re-publish article 1
- Pattern: `queue.pop(0)` → `published_list.append()` → `published += 1` → write file

### No user interaction possible
- Cron jobs run autonomously — no questions, no clarification, no waiting
- Make reasonable decisions for image quality (see tolerance levels below)
- Report results as final response; system handles delivery

### Image verification tolerance by article type

| Article Type | Image Relevance Standard | Action on Mismatch |
|---|---|---|
| Climbing/outdoor | Strict — must show climbing, mountains, outdoor | Replace before publish |
| Technical tutorial | Strict — only cover + diagram, no paragraph images | N/A (tech articles skip paragraph images) |
| Literary essay / poetry | Relaxed — metaphorical images OK (roads→journey, mountains→goals) | Accept and note in report |
| Business / opinion | Relaxed — abstract imagery acceptable | Accept and note in report |
| Personal / diary | Medium — should evoke the mood, literal match not required | Accept if mood-appropriate |

### Pre-formatted articles (publish/ directory)
- `publish/` contains pre-reformatted `.md` files + `_cover.jpg` cover images
- If both original and publish/ version exist, prefer publish/
- publish/ files have already been through the formatting pipeline

## Script Location
Scripts are in `~/.hermes/skills/wechat-article-publisher/scripts/`:
- `publish_wechat.py` — main publish script
- `smart_images.py` — image selection
- `infocard.py` — summary card generation
- `diagram_gen.py` — flowchart generation
- `section_cards.py` — section summary cards
- `verify_images.py` — image verification helper

## Config Location
`~/.hermes/skills/wechat-article-publisher/config.json`

## Common Cron Errors

| Error | Cause | Fix |
|---|---|---|
| python not found or missing deps | Using `python` instead of `python3.14` | Always use `python3.14` |
| State file out of sync | Forgot to update after each article | Update immediately after each publish |
| Duplicate publish on restart | Updated state only after both articles | Update per-article, not batched |
| Cover image missing (41005) | No _cover.jpg in publish/ and no auto-generation | Let script auto-generate or add --cover-image |
