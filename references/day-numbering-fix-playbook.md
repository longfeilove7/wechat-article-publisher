# Day Numbering Fix Playbook

## When to Use
When the course day number (Day01, Day02, ...) is out of sync with the calendar date. This happens when:
- Cron job's `current_day` counter advanced ahead of the actual date
- The computer was off and cron jobs missed runs, then caught up incorrectly
- A day was skipped (e.g., weekend) but the counter still incremented

## Root Cause Pattern
The cron job reads `current_day` from state file, publishes content, then increments `current_day`. If the job runs twice in one day (catch-up), or if the computer was off for a day, the counter gets ahead of the calendar.

**Example**: Course starts May 18 = Day01. By May 23, it should be Day06. But if the counter got ahead by one, May 23 shows Day07.

## Detection
```python
import json
state = json.load(open("~/Documents/Hermes/ai-learning-state.json"))
# Check: what day should today be?
from datetime import datetime, date
start = date(2026, 5, 18)  # Course start date
today = date.today()
correct_day = (today - start).days + 1
actual_day = state["current_day"] - 1  # current_day is NEXT to publish
print(f"Calendar says Day{correct_day:02d}, state says Day{actual_day:02d}")
```

## Fix Steps (6-step cascade)

### 1. Rename local files
```python
transforms = [
    ("day7_morning.md", "day6_morning.md", 7, 6, 13, 11),
    ("day7_evening.md", "day6_evening.md", 7, 6, 14, 12),
    # ... (old_file, new_file, old_day, new_day, old_article_num, new_article_num)
]
for old_name, new_name, old_day, new_day, old_art, new_art in transforms:
    content = open(old_path).read()
    content = content.replace(f"Day{old_day:02d}", f"Day{new_day:02d}")
    content = content.replace(f"第{old_art}篇", f"第{new_art}篇")
    open(new_path, "w").write(content)
    os.remove(old_path)
```

### 2. Update state file
- Shift `day` numbers in `history` entries
- Update `title` strings (Day07→Day06, etc.)
- Update `file` paths in entries
- Set `current_day` to correct next day
- Update `last_published`

### 3. Delete old WeChat drafts
```python
# Use WeChat API to delete drafts with wrong day numbers
delete_url = f"https://api.weixin.qq.com/cgi-bin/draft/delete?access_token={token}"
body = json.dumps({"media_id": old_media_id}).encode()
req = urllib.request.Request(delete_url, data=body, headers={"Content-Type": "application/json"})
result = json.loads(urllib.request.urlopen(req).read())
```

### 4. Republish to WeChat
```bash
python3.14 scripts/publish_wechat.py day6_morning.md --config config.json --template standard
python3.14 scripts/publish_wechat.py day6_evening.md --config config.json --template standard
```

### 5. Update WordPress posts
```bash
# Convert MD to HTML, upload, update existing post
python3.14 md_to_wp_html.py day6_morning.md /tmp/day6_morning.html
ssh server "cat > /tmp/day6_morning.html" < /tmp/day6_morning.html
ssh server "wp post update 262 /tmp/day6_morning.html --path=/var/www/html/wordpress"
```

### 6. Update state file media IDs
After republishing, update `wechat_media_id` in history entries and `last_published`.

## Pitfalls
- **Don't forget earlier articles**: If Day05→Day04, you also need to update Day05 morning/evening on WordPress (they got new article numbers)
- **Article numbering cascade**: When you rename day5_evening→day4_evening, the article number changes too. Recalculate ALL article numbers from the beginning.
- **WeChat合集**: Deleted drafts lose their collection membership. User must re-add to collections manually.
- **WordPress post IDs**: Keep track of which post ID corresponds to which file. Don't assume sequential IDs.

## Prevention
- Add a date check to the cron job prompt: "Today is {date}. The course started on {start_date}. Today should be Day{N}. Verify current_day matches before publishing."
- Never let the cron job blindly trust `current_day` without calendar verification.
