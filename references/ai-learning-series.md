# AI Learning Series Article Structure

## Article Types

### 早课 (Morning - 8:00)
- 理论为主，概念讲透
- 标题格式：`DayXX——早课 主题名`

### 午课 (Noon - 12:00)
- AI新闻速报，每日更新
- 标题格式：`DayXX——午课 AI速报 X月X日`
- 内容：2-3条精选AI新闻，每条含摘要+解读

### 晚课 (Evening - 17:00)
- 实践为主，手把手教学
- 标题格式：`DayXX——晚课 主题名`

## Required Structure (每篇必须包含)

```markdown
## 系列教程说明
这是「AI专家养成计划」系列教程的第X篇，共140篇。
[系列简介和适合人群]

## 上篇回顾
[总结前一篇的3个核心要点，第1篇写"这是第1篇"]

[正文内容 - 10-15分钟阅读]

## 📖 地铁深读：[主题]
> 这个板块专为地铁通勤设计，每篇5-10分钟。不想深读可以跳过，不影响主线学习。

[延伸内容：行业动态、技术趣闻、深度思考题]

## 今日总结
[3个关键要点]

## 今日行动项
[3个小任务]

## 下篇预告
**明天早上8点**：明天早课主题
**明天下午5点**：明天晚课主题
```

## Publishing Workflow

1. 写 Markdown 到 ~/Documents/Hermes/ai-learning/articles/
2. 发布到公众号（--template standard --author 攀岩者）
3. 发布到攀岩者网站（wp-post，加 <!--more--> 标签）
4. 更新 ~/Documents/Hermes/ai-learning/_state.json
5. 提醒用户手动添加到对应合集

> **Cron job 详细执行流程**：见 `references/cron-job-patterns.md`

## ⚠️ 技术选型原则（2026-05-20 用户明确要求）

**用户原话："我倾向于使用开源的技术，所以以后的教程要倾向使用开源产品，特别是国外主流的开源产品"**

### 开源优先（首选）
- 框架：PyTorch、HuggingFace Transformers、LangChain、LlamaIndex
- 生成：Stable Diffusion、Ollama、vLLM、AutoGPT、MetaGPT
- 平台：Google Colab（免费GPU）、Kaggle（数据集+竞赛）、GitHub
- 如果需要科学上网，在文中注明"此工具需要科学上网访问"

### 国内替代（备选）
- 百度飞桨EasyDL、阿里ModelScope、智谱AI、华为ModelArts
- 仅在无法使用开源方案时提及，不要作为首选

### ⚠️ 禁止：机械替换工具名称（2026-05-20 教训）

**用户原话："你再胡乱写吗？百度的平台操作步骤跟谷歌的压根不一样"**

**错误做法**：把文章中所有"Google Teachable Machine"替换为"百度EasyDL"，但操作步骤完全没改。

**正确做法**：当需要替换教程中的工具/平台时：
1. 先研究新平台的实际界面和操作流程
2. 根据新平台的真实步骤重写整个操作章节
3. 不能只改名字，必须改内容
4. 验证：搜索旧工具名，确认文章中零残留
5. 用 --dry-run 验证渲染效果

## Dual-Publish (公众号+攀岩者网站)

公众号发布后，同步到攀岩者网站。

### ⚠️ 必须先转换Markdown为HTML再发布！（2026-05-21 严重教训）

**错误做法（会导致WordPress上显示Markdown源码，格式错乱）：**
```bash
ssh -o StrictHostKeyChecking=no ubuntu@climbing.top "wp-post '标题' /tmp/article.md publish 'AI学习'"
```

**正确流程（3步）：**
```bash
# 1. 转换Markdown为HTML（必须！）
python3.14 ~/.hermes/skills/social-media/wordpress-publisher/scripts/md_to_wp_html.py \
  ~/Documents/Hermes/ai-learning/articles/day{N}_morning.md /tmp/day{N}_morning.html

# 2. 传HTML到服务器（scp 比 ssh cat 更可靠）
scp -o StrictHostKeyChecking=no /tmp/day{N}_morning.html ubuntu@climbing.top:/tmp/day{N}_morning.html

# 3. 发布HTML文件（注意：位置参数！）
ssh -o StrictHostKeyChecking=no ubuntu@climbing.top "wp-post '标题' /tmp/day{N}_morning.html publish 'AI学习'"
```

**验证方法**：发布后检查文章，确认HTML标签正确（`<h2>`、`<p>`、`<hr>`），而不是Markdown源码（`##`、`---`）。

### ⚠️ wp-post 命令是位置参数，不是命名参数！（2026-05-21 教训）

**错误做法（会导致文章标题变成"--category"）：**
```bash
wp-post --category 'AI学习' --title 'Day04——早课...' --file /tmp/article.md
```

**正确用法（位置参数，顺序固定）：**
```bash
wp-post '文章标题' /tmp/article.html publish 'AI学习'
```

参数顺序：`wp-post <title> <content_file> [status] [category] [image_file]`
- 第1个参数：标题（必须）
- 第2个参数：内容文件路径（必须，必须是HTML）
- 第3个参数：状态，默认 publish
- 第4个参数：分类，逗号分隔
- 第5个参数：特色图片路径

**排查方法**：如果WordPress上文章标题显示为"--category"或"--title"，说明用了命名参数，需要删除错误文章后用正确语法重新发布。

### WordPress错误文章清理

当发现WordPress上有错误文章时：
```bash
# 查看所有文章
ssh -o StrictHostKeyChecking=no ubuntu@climbing.top "mysql -h 172.21.0.7 -u root -p'52xuyajing!@#$%^' wordpress_db \
  -e \"SELECT ID, post_title, post_status, post_date FROM wp_posts WHERE post_type='post' ORDER BY ID;\""

# 删除错误文章
ssh -o StrictHostKeyChecking=no ubuntu@climbing.top "mysql -h 172.21.0.7 -u root -p'52xuyajing!@#$%^' wordpress_db \
  -e \"DELETE FROM wp_posts WHERE ID IN (xxx, yyy);\""
```

## Cron Jobs

- 早课：0 8 * * *
- 午课：0 12 * * *
- 晚课：0 17 * * *

## State File Recovery (CRITICAL)

The state file (`~/Documents/Hermes/ai-learning/_state.json`) can become stale or revert due to concurrent cron job access. **Always verify actual progress before writing.**

### Recovery procedure (when state file seems wrong)

1. **Check disk files**: `search_files(path=~/Documents/Hermes/ai-learning/articles, pattern='day*', target='files')` — this is ground truth
2. **Search session history**: `session_search(query='DayXX OR dayN')` — session logs record what was actually published
3. **Reconcile**: Set state to match what's actually on disk + published. Don't blindly trust the state file.
4. **Calculate article number**: Count actual published articles. Formula: `article_number = (completed_days × 2) + current_day_articles + 1`
   - Day01 morning = #1, Day01 evening = #2, Day02 morning = #3, Day02 evening = #4, etc.
   - 午课 (AI速报) does NOT count toward article numbering

### Pitfall: State file overwritten by concurrent sessions

Multiple cron jobs or manual triggers can write to the state file simultaneously. The `20260518` session noted "A sibling subagent modified the state file concurrently, causing a warning during state update."

**Mitigation**: When updating state, read the file first, merge your changes with existing data, then write. Don't blindly overwrite with just your session's data.

### Pitfall: State file notes drift from curriculum (2026-06-12 confirmed)

**Problem**: The `notes` field in `_state.json` contained "Day26晚课——视觉AI实战项目" but the curriculum outline says Day26 = "AI视频：动态内容创作" (视觉AI实战项目 is Day28). A previous cron job wrote the wrong topic into notes, and subsequent jobs trusted it without cross-checking.

**Root cause**: The notes field is free-text and can be written with incorrect topic names. Later jobs that read notes instead of the curriculum will publish the wrong article.

**Verification step (mandatory before writing)**:
1. Read the curriculum outline (user's prompt or `ai-learning-curriculum.md`)
2. Confirm the topic for today's day number matches the curriculum
3. If state file notes disagree with curriculum, use the curriculum as source of truth
4. Fix the state file notes when publishing

**Key rule**: NEVER trust the state file `notes` field for topic names. ALWAYS cross-reference against the curriculum outline. The curriculum is the single source of truth.

### Pitfall: Morning article missing when evening job runs

If both 早课 and 晚课 are manually triggered in quick succession, the evening job may start before the morning job finishes writing its file. Result: `dayN_morning.md` doesn't exist on disk.

**Fallback for 上篇回顾 section**: When the morning article file is missing:
1. Read the curriculum topic from `ai-learning-curriculum.md` for that day's morning topic
2. Write the 3 key points based on the curriculum description (e.g., for "数据：AI的粮食" → write about data quality, quantity, and labeling)
3. This is acceptable — the recap doesn't need to be a direct quote of the morning article

### Pitfall: Catch-up after missed cron runs (2026-05-20 lesson)

**Scenario**: Computer was off all day, user says "发今天的两篇教程" or similar catch-up request.

**What goes wrong**: Simply triggering the cron jobs (`cronjob action=run`) causes them to read a stale state file. The morning cron job sees `current_day: 1` and publishes Day02 morning instead of Day03, because it increments from the stale state. The evening cron job may produce the correct day by coincidence. Result: **wrong day published, correct day skipped**.

**Root cause**: State file (`~/Documents/Hermes/ai-learning/_state.json`) doesn't update when cron jobs don't run. A stale `current_day` value causes the next run to publish the wrong day.

**Correct catch-up workflow** (never just blindly trigger cron jobs):
1. **Read state file first** to see what `current_day` actually is
2. **Check disk** for existing articles (`search_files` in articles directory)
3. **Search session history** for what was actually published recently
4. **Manually write and publish** the missing articles (don't rely on cron jobs for catch-up)
5. **Update state file** with correct `current_day` and history entries
6. After catch-up is done, cron jobs will resume correctly from the updated state

**Key rule**: Cron jobs are for scheduled runs. Manual catch-up should always be done by hand — read state, verify disk, write article, publish, update state. Never assume cron jobs will "figure out" the right day from stale state.

## 合集配置

早课/午课/晚课各有独立合集，需用户手动添加文章。
合集信息存储在 ~/Documents/Hermes/ai-learning/wechat-collections.json
