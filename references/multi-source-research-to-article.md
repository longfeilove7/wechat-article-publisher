# Multi-Source Research to Article Pattern

> Pattern used repeatedly in 2026-06-11 session: user sends research results from multiple AI tools/sources, agent merges + writes engaging article + dual-publishes.

## Workflow

### Step 1: Collect All Sources
User typically sends 3-6 rounds of research from different sources:
- Their own web searches
- Results from other AI assistants (DeepSeek, Kimi, etc.)
- GitHub searches
- Community posts

### Step 2: Build Unified Database
Create a comparison table merging ALL sources. For each project:
- Name, GitHub URL, Stars
- Key features (verified vs unverified)
- MCP support level (native/plugin/none/claimed-but-unverified)
- Open source license
- Platform support

### Step 3: Credibility Assessment
Flag claims that can't be verified:
- "X supports MCP" — check GitHub repo for MCP mentions, check mcp.so/mcpmarket.cn
- Stars count — may be stale from different time periods
- "Open source" — verify actual license on GitHub

**Key lesson**: AI-generated research often contains hallucinated MCP support claims for well-known tools. Always cross-check.

### Step 4: Write Article
Style: first person, conversational, with personality hooks:
- "灵魂评分" (soul rating) metaphor
- "一句话画像" (one-line portrait) for each tool
- Decision tree at the end
- "灵魂选择" recommendation section

### Step 5: Publish
1. Save markdown to `~/Documents/Hermes/`
2. WeChat: `python3.14 scripts/publish_wechat.py article.md --template standard`
3. WordPress: convert → scp → wp-post

### Step 6: Handle Server Downtime
If climbing.top unreachable (HTTP returns 000):
- Publish WeChat first
- Note WordPress as pending in report
- Retry when server is back (user may prompt)
- Max 2 retries before giving up

## Anti-Patterns
- Don't present unverified claims as facts
- Don't write "精简版" — user explicitly complained about this
- Don't forget to strip manual numbering from titles (template auto-generates CHAPTER numbers)
