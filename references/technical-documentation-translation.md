# 技术文档翻译发布工作流

## 场景
将完整的英文技术文档翻译成中文，发布为公众号系列文章 + 攀岩者网站。

## 工作流

### 1. 获取文档结构
```bash
curl -s -L "https://docs.example.com/sitemap.md" > /tmp/sitemap.md
```
分析 sitemap，按功能模块分组。

### 2. 批量获取页面（并行）
用 delegate_task 并行获取，每组 10-15 个页面：
```python
# 每个子任务获取一批页面，保存到 /tmp/docs_partN.txt
curl -s -L "https://docs.example.com/path/page.md" >> /tmp/docs_partN.txt
```
使用 `.md` 后缀获取 Markdown 格式（GitBook 站点支持）。

### 3. 并行翻译
每个子任务翻译一个 part：
- 技术术语保留英文原文（OpenVPN、WireGuard、SELinux 等）
- 代码块和命令不翻译
- 保持原文结构和格式
- 翻译成流畅中文

### 4. 合并完整文档
```bash
cat > ~/Documents/Hermes/完整文档_中文版.md << 'EOF'
# 标题
> 原文：URL
> 翻译日期：日期
EOF
cat /tmp/docs_part1_cn.txt >> 完整文档.md
cat /tmp/docs_part2_cn.txt >> 完整文档.md
```

### 5. 拆分为系列文章
每篇 8000-15000 字，按功能模块拆分：
- 每篇开头：系列说明 + 第几篇共几篇
- 正文：完整命令、配置、故障排除
- 结尾：下一篇预告

### 6. 双平台发布
```bash
# 公众号
python3.14 ~/.hermes/skills/wechat-article-publisher/scripts/publish_wechat.py article.md --template standard --author "攀岩者"

# WordPress
python3.14 ~/.hermes/skills/social-media/wordpress-publisher/scripts/md_to_wp_html.py article.md /tmp/output.html
scp /tmp/output.html ubuntu@climbing.top:/tmp/
ssh ubuntu@climbing.top "wp-post '标题' /tmp/output.html publish '分类'"
```

## 关键教训
- **不要精简技术内容**：用户明确反馈"精简根本没法用"
- **每篇必须有实用价值**：读者看完就能操作
- **保留完整命令和配置**：这是读者最需要的部分
- **故障排除不能省**：实际部署一定会遇到问题

## 并行策略
- 获取：3 个子任务，每个 10-15 页面
- 翻译：3 个子任务，每个翻译一个 part
- 发布：逐篇串行（公众号 API 有频率限制）
