# AI Learning Curriculum Automation

## Project Structure
```
~/Documents/Hermes/
├── ai-learning-curriculum.md    # 70-day course outline
├── ai-learning-state.json       # Progress tracking
├── ai-learning/wechat-collections.json  # WeChat collection IDs
└── ai-learning/articles/        # Generated articles
    ├── day1_morning.md
    ├── day1_evening.md
    ├── ai-news-2026-05-18.md
    └── ...
```

## Daily Schedule (3 articles/day)
- **08:00 早课** — Theory lessons (地铁通勤读)
- **12:00 午课** — AI news brief (午休读)
- **17:00 晚课** — Practice lessons (下班地铁读)

## Title Format (NO emojis!)
- 早课: `DayXX——早课 主题名`
- 晚课: `DayXX——晚课 主题名`
- 午课: `DayXX——午课 AI速报 X月X日`

微信标题正则禁止几乎所有emoji（\u2600-\u27BF, \uD83C\uD83D等），只能用纯文字。

## Article Structure (each article must include)
1. 系列教程说明（第X篇/共140篇）
2. 上篇回顾（总结前一天3个核心要点）
3. 正文内容
4. 今日总结（3个关键要点）
5. 今日行动项（3个小任务）
6. 📖 地铁深读板块（5-10分钟延伸内容，可选阅读）
7. 下篇预告

## WeChat Collections (manual add required)
Collections cannot be created/managed via API (returns 404). Must add articles manually in MP backend.

| 合集 | album_id | URL |
|------|----------|-----|
| AI专家养成计划·早课 | 4522388014890975236 | mp.weixin.qq.com/...album_id=4522388014890975236 |
| AI专家养成计划·晚课 | 4522393809204510724 | mp.weixin.qq.com/...album_id=4522393809204510724 |
| AI专家养成计划·午课 | 4522391678464524290 | mp.weixin.qq.com/...album_id=4522391678464524290 |

After publishing, remind user to add article to corresponding collection.

## Cron Jobs
- Morning (08:00): job_id=b22df12633a9
- Noon (12:00): job_id=e0efa65f8b19  
- Evening (17:00): job_id=044461162c48

## Publishing Command
```bash
# WeChat (draft only)
python3.14 ~/.hermes/skills/wechat-article-publisher/scripts/publish_wechat.py \
  ~/Documents/Hermes/ai-learning/articles/day{N}_{type}.md \
  --template standard --author 攀岩者

# WordPress (climbing.top)
ssh ubuntu@49.232.220.234 "wp-post '标题' /tmp/wp_content.html publish 'AI学习'"
```

## User Context
- 李哥，41岁，19年经验，技术总监，PMP+CKA
- 学习目标：从零成为AI专家
- 早上地铁手机学理论，晚上在家电脑学实践
- 地铁单程30分钟，需要充分利用通勤时间
- 用运维/IT经验做类比帮助理解
