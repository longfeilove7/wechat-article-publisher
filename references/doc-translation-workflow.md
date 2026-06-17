# 技术文档翻译与多平台发布工作流

> 从 Pritunl VPN 文档翻译项目（2026-06-07）中提取的工作流。

---

## 工作流概述

将英文技术文档完整翻译成中文，然后拆分为系列文章发布到公众号和网站。

## 步骤

### 1. 获取文档结构

```bash
# 获取站点地图
curl -s -L "https://example.com/sitemap.md" > /tmp/sitemap.txt

# 分析文档结构，规划翻译批次
```

### 2. 批量获取文档内容

将文档按主题分批，每批 8-12 个页面：

```bash
# 每批用 curl 获取 .md 格式内容
curl -s -L "https://example.com/page1.md" >> /tmp/docs_part1.txt
curl -s -L "https://example.com/page2.md" >> /tmp/docs_part1.txt
```

**技巧**：
- 优先获取 `.md` 格式（比 HTML 干净）
- 每个页面用分隔线隔开
- 标注来源 URL

### 3. 并行翻译（delegate_task）

使用 delegate_task 并行翻译多个批次：

```python
# 每个子任务翻译一个批次
# 保存到 /tmp/docs_partN_cn.txt
```

**翻译规则**：
- 技术术语保留英文原文（OpenVPN、WireGuard、SELinux 等）
- 代码块和命令不翻译
- 保持原文的 Markdown 结构
- 移除文档系统的元数据（如 "Agent Instructions"）

### 4. 合并为完整文档

```bash
cat > output.md << 'HEADER'
# 完整文档标题
> 翻译日期：YYYY-MM-DD
HEADER

cat /tmp/docs_part1_cn.txt >> output.md
cat /tmp/docs_part2_cn.txt >> output.md
# ...
```

### 5. 拆分为系列文章

**关键原则**（用户明确要求）：
- 系列名称必须体现"开源"
- 用编号（一）（二）（三）体现系列递进
- 每篇 10000-18000 字，保持实用深度
- 不能为了"适合公众号"而精简内容

**标题格式**：`开源XXX实战（一）：主题名`

**文章结构**：
```markdown
# 开源XXX实战（N）：主题名

## 系列文章回顾
- 列出已发布篇目
- 本篇主题介绍

## 正文
- 完整的配置命令
- 详细的参数说明
- 故障排除 Q&A

## 下一篇预告
```

### 6. 双平台发布

```bash
# 公众号
python3.14 scripts/publish_wechat.py article.md --template standard --author "攀岩者"

# 转 HTML
python3.14 scripts/md_to_wp_html.py article.md /tmp/article_wp.html

# 传到服务器
scp /tmp/article_wp.html ubuntu@climbing.top:/tmp/

# 发布
ssh ubuntu@climbing.top "wp-post '标题' /tmp/article_wp.html publish '分类'"
```

## 注意事项

1. **SSH 必须用域名** `climbing.top`，不能用裸 IP
2. **公众号模板必须显式指定** `--template standard`
3. **SSH 连接可能中断**，失败后重试即可
4. **系列文章发布顺序**：公众号草稿 → WordPress，保持同步
5. **翻译质量**：技术术语准确、代码完整、结构清晰

## 参考案例

- Pritunl VPN 文档翻译（2026-06-07）
  - 原文：60+ 页面，262KB
  - 翻译：5 篇系列文章，共 69,000 字
  - 发布：公众号草稿 + 攀岩者网站（ID 345-349）
