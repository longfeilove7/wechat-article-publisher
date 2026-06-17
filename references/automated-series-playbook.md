# Automated Daily Content Series — Playbook

When the user wants a recurring content series (e.g., daily tutorials, learning courses) published automatically to WeChat.

## Architecture

```
Curriculum (Markdown) → State Tracker (JSON) → Cron Jobs (2x daily) → WeChat Publisher
```

### Files to Create

1. **Curriculum file** (`~/Documents/Hermes/<series-name>/curriculum.md`)
   - Full outline of all articles with daily topics
   - Morning (theory) + Evening (practice) split
   - Organized in phases/weeks with clear progression

2. **State tracker** (`~/Documents/Hermes/<series-name>/state.json`)
   ```json
   {
     "current_day": 1,
     "total_days": 70,
     "articles_per_day": 2,
     "total_articles_published": 0,
     "last_published": null,
     "history": []
   }
   ```

3. **Articles directory** (`~/Documents/Hermes/<series-name>/articles/`)

## Cron Job Setup

Create cron jobs per series. Default schedule for AI learning series:
- **Morning** (08:00): `0 8 * * *` — theory/concept articles (地铁通勤看)
- **Lunch** (12:00): `0 12 * * *` — AI news brief / 午课速报 (午休看)
- **Evening** (17:00): `0 17 * * *` — practice/hands-on articles (下班地铁看)

**Note**: User preference is 17:00 for evening (matches 5pm下班), not 20:00.

Each cron job prompt must include:
1. Read state JSON to get current_day
2. Read curriculum to find today's topic
3. Generate article content
4. Save to articles directory
5. Publish via `python3.14 ~/.hermes/skills/wechat-article-publisher/scripts/publish_wechat.py --template standard --author 攀岩者`
6. Update state JSON (increment day counter)
7. Error logging path
8. Publish to WordPress (wp-post command)
9. Remind user to add article to WeChat collection manually

## Author Setting

Default author for all WeChat publications: **攀岩者**

Set in config.json: `"author": "攀岩者"`
Or use CLI flag: `--author 攀岩者`

## Title Patterns That Drive Engagement (Bilibili Research 2026)

Proven patterns from high-engagement Chinese AI learning series:

| Pattern | Example | Why It Works |
|---------|---------|--------------|
| **Sequential numbering** | 【Day X/70】 | Progress tracking, FOMO |
| **Time labels** | ☀️早课 / 🌙晚课 | Habit formation |
| **Zero-barrier framing** | 零基础、保姆级 | Removes intimidation |
| **Effort claims** | 耗时30天、修改上百次 | Signals quality |
| **Year tags** | 【2026最新版】 | Freshness |
| **Provocative hooks** | 别瞎学！、别被AI吓到！ | Curiosity gap |
| **Result promises** | 效率提升10倍、成为专家 | Outcome focus |
| **Concrete numbers** | 10行代码、5个公式 | Specificity |

### Title Format Template
```
【Day X/70】☀️早课：[Hook]！[Topic Description]
【Day X/70】🌙晚课：[Action]！[Practical Task]
```

## Curriculum Design Principles

### Difficulty Progression (must follow)
```
Phase 1: Awareness (what is it?) — zero prerequisites
Phase 2: Tool Usage (how to use it?) — only needs Phase 1
Phase 3: Fundamentals (why does it work?) — light math, lots of analogies
Phase 4: Core Technology (deep dive) — builds on fundamentals
Phase 5: Advanced Applications (build things) — needs Phase 4
Phase 6: Industry & Frontier (real world) — needs all previous
```

### Content Rules
- Each article must be self-contained (reader can start any day)
- Use life analogies to explain technical concepts
- Every article ends with an "action item" — something the reader can do NOW
- Morning = theory/concepts, Evening = code/experiments
- Avoid textbook style "definition → pros → cons" lists
- Write in first person with personal experience

## Dynamic Content Adjustment

Build in a mechanism for content freshness:
1. In cron job prompt, add instruction to search for latest AI news
2. If major breakthrough found, incorporate into article naturally
3. Don't break curriculum structure, but add timely examples
4. Check sources: 36氪, 机器之心, arXiv, Bilibili trending

## Common Pitfalls

| Pitfall | Fix |
|---------|-----|
| State not updated after publish | Update state JSON immediately after each article, not batch |
| Titles inconsistent | Enforce strict format in cron prompt with examples |
| Content too textbook-like | Require first-person voice and personal analogies |
| No action items | Every article must end with something reader can do |
| Skipping prerequisites | Never reference concepts not yet covered |
| Cron job fails silently | Include error logging path in prompt |
| State file stale/reverted | Verify disk files + session history before trusting state; see ai-learning-series.md "State File Recovery" |
| Morning article missing when evening runs | If both jobs triggered in sequence, evening may start before morning file is saved; fall back to curriculum topic for recap |
| State file overwritten by concurrent sessions | Read-merge-write pattern; never blindly overwrite with only your session's data |
