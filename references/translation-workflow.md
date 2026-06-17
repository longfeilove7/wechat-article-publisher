# Document Translation + Publishing Workflow

When the user sends a document (PDF, etc.) and asks to translate and publish to WeChat:

## Translation Style Preferences (2026-05-21 用户明确要求)

**用户原话："每一个章节加一个总结就可以"**

- ✅ 每个章节结尾加一个总结（用引用块格式 `>`）
- ❌ 不要每段都加【阅读总结】——太啰嗦，影响阅读流畅性
- 章节总结格式：`> **本章总结：** 用2-3句话概括核心要点`

## Required Attribution

翻译类文章必须注明来源：
```markdown
> 来源：[原文标题]
> 原文下载：[URL]
> 发布日期：[日期]
> 翻译：攀岩者
```

## Workflow

1. **提取内容**：用 `pdftotext` 或 Python PDF 库提取文本
2. **分章节**：按章节分割，用 `delegate_task` 并行翻译
3. **合并**：添加来源说明 + 章节总结 + 译者手记
4. **发布**：
   - 微信公众号：`python3.14 scripts/publish_wechat.py`
   - 攀岩者网站：`wp-post '标题' /tmp/file.md publish 'AI学习'`（注意位置参数！）

## Translation Quality

- 专业术语保留英文原文（如 AI、MVP、SaaS、GTM）
- 使用中文标点符号
- 语言流畅自然，适合公众号阅读
- 添加"译者手记"板块，分享个人见解

## Content Size Warning

微信公众号内容限制：
- Markdown 约 18KB（HTML 约 44KB）会被拒（错误码 45166）
- 长文档需要精简，删除"资源推荐"等非核心章节
- 用 `--dry-run` 预览，检查大小
- 超限时提供精简版给用户选择（"三篇都发需精简" vs "先发最精华的一篇"）

## Region-Blocked Sites (OpenAI, Anthropic, etc.)

从中国大陆服务器抓取 OpenAI/Anthropic 等网站时：
- **curl**：OpenAI 被 Cloudflare 拦截，Anthropic 返回"App unavailable in region"
- **browser_navigate**：同样被拦截（无代理）
- **web.archive.org / Google cache**：通常也不可用

**降级策略**（按顺序尝试）：
1. `curl -sL --max-time 30 URL` 直接抓取
2. `browser_navigate` 尝试 JS 渲染
3. web.archive.org 缓存版本
4. 子代理用训练知识编写概要（标注"非原文翻译"）
5. 告知用户需梯子自行抓取 HTML

**重要**：子代理默认没有 web_extract/browser 工具。抓取任务必须由主代理执行，或在 goal 中明确要求用 `terminal` + `curl`。

## Parallel Translation for Large Documents

单个子代理翻译超过 ~30K 字符的文档容易超时（600s限制）。

**解决方案**：将源文件按章节拆分为 2-3 个 part（每 part ~15-20K 字符），用 `delegate_task` 并行翻译，最后合并。

```python
# 拆分示例
lines = content.split('\n')
mid = len(lines) // 2
# 找到 mid 附近的章节标题作为切分点
part1 = '\n'.join(lines[:mid])
part2 = '\n'.join(lines[mid:])
```

合并时添加统一的文件头（标题、来源链接、翻译说明）。

## Translation + Study Notes Format

用户要求翻译+学习笔记的格式：
- **翻译**：忠实原文，不遗漏任何段落
- **学习笔记**：每个主要章节后添加 `📝 学习笔记` 区块
- **重点标注**：关键要点用 **粗体** 标记
- **术语处理**：专业术语保留英文原文（如 CoT、RAG、Few-Shot）
- **清理 HTML 原文**：移除 `[#](#...)` 锚点链接、`&ldquo;` 等 HTML 实体
