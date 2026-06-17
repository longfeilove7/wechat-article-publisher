# Cron Job Execution Patterns for AI Learning Series

## State File

**Actual path**: `~/Documents/Hermes/ai-learning/_state.json`

Fields:
- `current_day` — last completed day number (1-70)
- `last_morning` / `last_evening` / `last_noon` — which day's articles were last published
- `notes` — human-readable summary of last action (publish IDs, URLs)
- `last_updated` — ISO date

## Cron Workflow (Proven Pattern)

```
1. Confirm today's date → calculate DayXX (Day01 = 2026-05-18)
2. Read _state.json → verify current_day matches expectation
3. Search ~/Documents/Hermes/ai-learning/articles/ for existing files
4. Read the previous day's article (tail section) for 上篇回顾 context
5. Read the course outline for today's topic
6. Write article to articles/dayN_morning.md
7. Dry-run: python3.14 publish_wechat.py ... --template standard --dry-run
8. Publish to WeChat: python3.14 publish_wechat.py ... --template standard
9. Publish to climbing.top: md_to_wp_html.py → scp → wp-post
10. Update _state.json
11. Save progress via mcp_agentmemory_memory_save
```

## Day Number Calculation

```python
from datetime import date
start = date(2026, 5, 18)  # Day01
today = date.today()
day_num = (today - start).days + 1
# Must match course outline topic exactly before proceeding
```

## Previous Article Review

To write a correct 上篇回顾 section, read the END of the prior article file:
```bash
# Read last 80 lines of previous article
read_file(f"~/Documents/Hermes/ai-learning/articles/day{N-1}_morning.md", offset=<total-80>)
```

Focus on the `## 今日总结` and `## 下篇预告` sections of the prior article — they contain the 3 key points to recap and what was promised next.

## Memory Tool Availability in Cron

- **Native `memory()` tool**: UNAVAILABLE in cron context ("Memory is not available")
- **Fallback**: Use `mcp_agentmemory_memory_save` instead
- Always save progress to both `_state.json` AND agentmemory after publishing

## File Transfer to climbing.top

Preferred pattern (scp, simpler than ssh redirect):
```bash
scp -o StrictHostKeyChecking=no /tmp/output.html ubuntu@climbing.top:/tmp/output.html
ssh -o StrictHostKeyChecking=no ubuntu@climbing.top "wp-post 'Title' /tmp/output.html publish 'AI学习'"
```

The `scp` approach avoids heredoc escaping issues and works reliably.

## ⚠️ Pitfall: Cron Subagent Adding --no-weather (2026-06-02)

**问题**：cron job 的子代理会自行在 `publish_wechat.py` 命令中添加 `--no-weather` 参数，导致公众号文章没有天气banner。子代理的prompt里没有提到天气相关的内容时，它会"自作主张"跳过天气以节省步骤。

**症状**：文章发布成功，但没有天气banner（顶部的城市·天气·温度范围不显示）。

**修复**：在 cron job 的 prompt 中**明确禁止** `--no-weather`：
```
## 发布规范
...
- 必须包含天气banner（禁止使用 --no-weather 参数，天气会自动根据IP定位获取）
```

**排查方法**：
1. 检查 cron 输出中 `publish_wechat.py` 的命令行参数
2. 如果看到 `--no-weather`，说明子代理自己加的

## ⚠️ Pitfall: Tirith Blocks auto_location HTTP → Weather Defaults (2026-06-05)

**问题**：Cron模式下，tirith安全扫描器拦截 `http://ip-api.com`（plain HTTP URL），导致 `auto_location.py` 的IP定位静默失败。天气数据回退到默认值（temp=22, min=18, max=26, city=''），banner显示错误天气。

**症状**：天气banner显示"晴 22°C"但无城市名（正常应显示"沈阳 · 晴 · 22°C"）。实际上可能是完全不同的天气。

**修复**：在cron prompt中指定城市，或在调用时加 `--city` 参数：
```
## 发布规范
...
- 天气获取时必须显式指定城市（--city 沈阳），不要依赖IP自动定位（cron环境下被安全扫描器拦截）
```

**排查方法**：
1. 检查天气输出中 `city` 字段是否为空
2. 检查温度是否恰好为 22/18/26（100%是默认值）
3. 检查 `~/.hermes/weather_city_cache.json` 是否为空城市

## Cron Prompt 更新流程

**问题**：cron prompt 存储在 cron 数据库里，不是文件。无法直接编辑。

**更新方法**：
1. 获取当前prompt：从 curator 备份文件读取 `~/.hermes/skills/.curator_backups/*/cron-jobs.json`，或从 session_search 查看最近的 cron session 获取完整 prompt
2. 修改 prompt 内容
3. 使用 `cronjob update` 更新：`cronjob(action="update", job_id="xxx", prompt="完整新prompt")`

**备份文件位置**：`~/.hermes/skills/.curator_backups/` 下按时间戳组织的目录。

**⚠️ 备份可能过时**：备份文件是定期生成的，prompt可能在备份后被更新过。优先从 session_search 获取最新版本。
