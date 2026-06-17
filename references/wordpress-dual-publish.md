# WordPress Dual-Publishing Workflow (climbing.top)

## Requirement
**All articles published to WeChat must also be published to climbing.top WordPress site.**

## ⚠️ Critical: wp-post Uses Positional Arguments

The `wp-post` command on the server uses **positional arguments**, NOT named arguments.

### ✅ Correct syntax:
```bash
wp-post 'Article Title' /path/to/file.html publish 'CategoryName'
```

### ❌ WRONG syntax (will create broken articles):
```bash
wp-post --category 'AI学习' --title 'Title' --file /path/to/file.html
```
Using named arguments creates articles with titles like "--category" or "--title".

## Complete Publishing Flow

### Step 1: Convert Markdown to HTML
```bash
python3.14 ~/.hermes/skills/social-media/wordpress-publisher/scripts/md_to_wp_html.py \
  ~/Documents/Hermes/path/to/article.md \
  /tmp/article.html
```

### Step 2: Copy HTML to server
```bash
cat /tmp/article.html | ssh ubuntu@49.232.220.234 "cat > /tmp/article.html"
```

### Step 3: Publish with wp-post (positional args!)
```bash
ssh ubuntu@49.232.220.234 "wp-post 'Article Title' /tmp/article.html publish 'AI学习'"
```

### Step 4: Update state file with WordPress URL
The returned URL format is: `https://climbing.top/YYYY/MM/DD/slug/`

## Server Architecture

WordPress runs on **nginx + PHP-FPM** directly on the host (port 8080), NOT in a Docker container.

```
Client → Traefik (SSL 443) → nginx (8080) → PHP-FPM → WordPress
```

- Apache was fully removed (2026-06-16)
- Traefik handles SSL termination and routes `climbing.top` + `www.climbing.top` to nginx
- wp-post is a custom PHP script at `/usr/local/bin/wp-post`

## Server Details
- Host: 49.232.220.234 (ubuntu user)
- WordPress DB: wordpress_db on 172.21.0.7 (root/52xuyajing!@#$%^)
- Categories: 'AI学习' for course content, 'AI速报' for news, '攀岩' for climbing, etc.

## Title Requirements for Technical Tutorials

**User preference (2026-06-16)**: Technical tutorial titles must be AI-themed for better SEO and engagement. "现在AI这么火，只有起跟AI相关的名字才有吸引力" (AI is hot right now, only AI-related titles attract attention).

**Pattern**: Frame tutorials around AI use cases, even if the underlying technology isn't AI-specific.

**Examples**:
- ❌ `Netbird 自建 VPN 组网完全指南` (generic, no hook)
- ✅ `AI 工程师都在用的 VPN：Netbird 组网实战` (targets AI audience)
- ❌ `Headscale+Tailscale 部署教程` (bland)
- ✅ `AI 开发者的开源 VPN 方案：Headscale+Tailscale 实战` (targets AI developers)
- ❌ `Paperclip 使用指南` (too generic)
- ✅ `Paperclip：让 AI Agent 组团打工的神器` (vivid, memorable)

**Rules**:
1. Each title must be unique — avoid similar titles across different articles
2. Titles must be engaging and specific, not generic "XX 指南" or "XX 教程"
3. Use metaphors, questions, or audience targeting to create hooks
4. Still follow WeChat title rules (no emoji, 17 chars max for mobile)

## Before Publishing — Always Check Server Reachability

```bash
curl -s -o /dev/null -w "%{http_code}" --connect-timeout 5 https://climbing.top/
```

If it returns `000` (connection failed), **skip WordPress publishing** and record it in the state file as `server_unreachable`. Retry later.

## Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| Article title shows "--category" or "--title" | Used named arguments | Use positional args: `wp-post 'title' file.html publish 'category'` |
| Article shows raw Markdown (# headers, ---) | Published .md instead of .html | Convert to HTML first with md_to_wp_html.py |
| 404 on article URL | Post ID doesn't exist | Check MySQL: `SELECT ID,post_title FROM wp_posts WHERE post_type='post' ORDER BY ID DESC` |
| Duplicate articles | Republished without deleting old | Delete old: `mysql ... -e "DELETE FROM wp_posts WHERE ID=XXX;"` |
| scp Permission Denied | Directory owned by root | Use `cat file | ssh ubuntu@server "sudo tee /path > /dev/null"` |
| Server returns 000 | Server down or network issue | Skip publishing, mark as server_unreachable in state file |

## Deleting and Re-Publishing Articles

### ⚠️ CRITICAL: Always Delete Old Articles Before Re-Publishing

When updating an already-published article (e.g., changing the title), **MUST delete the old WordPress article first**, then publish the new one. Failure to do this creates duplicate articles with different titles.

**User correction (2026-06-16)**: "还有攀岩者网站重新发布的时候记得把废弃的文章删掉"

**Correct workflow**:
```bash
# 1. Delete old article(s) first
ssh ubuntu@climbing.top "cd /var/www/html/wordpress && wp post delete <old-id-1> <old-id-2> --force"

# 2. Then publish new version
python3.14 ~/.hermes/skills/social-media/wordpress-publisher/scripts/md_to_wp_html.py article.md /tmp/article.html
scp -o StrictHostKeyChecking=no /tmp/article.html ubuntu@climbing.top:/tmp/article.html
ssh -o StrictHostKeyChecking=no ubuntu@climbing.top "wp-post 'New Title' /tmp/article.html publish 'Category'"
```

**Finding old article IDs**:
```bash
# List recent articles
ssh ubuntu@climbing.top "cd /var/www/html/wordpress && wp post list --post_type=post --fields=ID,post_title --format=table | head -20"
```

### Deleting Broken Articles
If articles were published with wrong format:
```bash
ssh ubuntu@climbing.top "cd /var/www/html/wordpress && wp post delete <id1> <id2> --force"
```
Then republish with correct format.
