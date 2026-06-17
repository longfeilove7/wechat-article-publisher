# 教程类文章写作工作流

## 用户核心要求（2026-06-16 明确反馈）

**用户原话："你写的什么垃圾文档，具体界面如何操作你有写吗，有功能截图吗"、"每次写的破玩意连个截图都没有"**

### 必须满足的条件
1. **必须有界面截图** — 没有截图的教程 = 垃圾文档
2. **必须有操作步骤** — 不能只写概念，要写具体怎么操作
3. **专业术语必须中文标识** — Relay（中继）、P2P（点对点）
4. **标题必须与 AI 相关** — AI 这么火，相关标题才有吸引力
5. **面向 0 基础读者** — 通俗易懂，风趣幽默
6. **不能泄露敏感信息** — IP、用户名、密码等
7. **Web UI 优先原则**（2026-06-17 用户明确纠正）— 如果软件有 Web 界面，文章必须以 Web 界面操作为主线，CLI 命令只作为补充（安装、故障排除）。用户原话："要求以web界面操作为主，同时提供操作界面截图"。第一版全是 CLI 命令被用户否决重写。
8. **完整软件操作流程**（2026-06-17 用户明确要求）— 教程必须覆盖完整的软件操作流程：系统登录 → 添加 agent/资源 → 各功能模块介绍和操作。用户原话："你重点要写一个完整的软件操作流程，从系统登录，到如何添加agent，如何整个软件各个功能的介绍和操作"
9. **长文拆分为系列**（2026-06-17 用户要求）— 如果一篇文章太长，拆分为 2-3 篇，每篇独立完整。用户原话："如果一篇文章写的太长，就写三篇。一定要把各种功能都演示完整"
10. **禁止使用官方文档截图**（2026-06-17 用户明确否定）— 官方文档截图没什么用，必须使用真实 Web 界面截图。用户原话："不要官方文档的截图，那个没什么用，都使用web截图"

### Web UI 优先的写作策略
当教程对象有 Web 管理界面时：
- **主线**：用 Web 界面截图 + 操作步骤讲解（创建、配置、监控等日常操作）
- **补充**：CLI 命令仅用于安装部署、故障排除、批量操作
- **截图来源优先级**：
  1. 本地运行实例 → `browser_navigate` + `browser_vision` 截取实际界面
  2. 官方 Demo/在线版本 → 浏览器访问截图
  3. GitHub 仓库 doc/screenshots/ 目录 → `curl` 下载官方截图
  4. 官方网站 og:image / 博客文章配图 → `curl` 下载
  5. Unsplash 配图（作为最后手段，不能替代真实界面截图）

### 截图来源优先级（2026-06-17 更新）
用户明确否定官方文档截图，要求使用真实 Web 界面截图。

**正确优先级**：
1. ✅ **真实 Web 界面截图** — 用 `browser_navigate` 访问实际运行的系统，`browser_vision` 截取
2. ✅ **本地运行实例截图** — 用 `terminal` + `curl` 或本地浏览器截取
3. ❌ **官方文档截图** — 用户明确否定："不要官方文档的截图，那个没什么用"
4. ❌ **营销首页截图** — 不是 App 界面，不能用
5. ❌ **Unsplash 配图** — 最后手段，不能替代真实界面截图

**截图获取正确流程**：
```bash
# 1. 确认系统访问地址
# 例如：Paperclip 在 http://100.76.2.155:3100/

# 2. 用浏览器登录系统
browser_navigate(url="http://100.76.2.155:3100/")

# 3. 输入账号密码登录
browser_type(ref="@e3", text="admin@climbing.top")
browser_type(ref="@e4", text="密码")
browser_click(ref="@e5")

# 4. 逐个功能页面截图
browser_navigate(url="http://100.76.2.155:3100/dashboard")
browser_vision(question="Dashboard 界面显示了什么？")

# 5. 保存截图
mkdir -p ~/.hermes/image_cache/<project>
# browser_vision 截图保存在 ~/.hermes/cache/screenshots/
cp ~/.hermes/cache/screenshots/browser_screenshot_*.png ~/.hermes/image_cache/<project>/

# 6. 在 Markdown 中引用（必须用 file:// 格式）
![Dashboard 界面](file:///home/climbing/.hermes/image_cache/<project>/screenshot.png)
```

**⚠️ 重要**：
- 截图必须展示文章正在描述的功能
- 禁止用营销首页/官网截图冒充 App 界面
- 每张截图的 alt 和上下文文字必须准确描述截图内容
- 发布前必须用 `vision_analyze` 验证每张截图的实际内容

### 标题设计原则
- 必须与 AI（人工智能）相关
- 不能太相似（多篇教程时要有差异化）
- 要有吸引力（用"都在用"、"必备"、"告别"等词汇）
- 示例：
  - ✅ "AI 工程师都在用的 VPN：Netbird 组网实战"
  - ✅ "AI 开发者的开源 VPN 方案：Headscale+Tailscale 实战"
  - ✅ "Paperclip：让 AI Agent 组团打工的神器"
  - ❌ "Netbird 自建 VPN 组网完全指南"（太平淡）
  - ❌ "Headscale+Tailscale 自建 VPN 组网完全指南"（与第一篇太相似）

### 文章结构模板（Web UI 优先版）
```markdown
# 标题（与AI相关，有吸引力）

![封面图/官方截图](url)

> 作者简介

---

## 为什么需要 XXX？
（用生活化比喻引入）

## 什么是XXX？
（通俗解释核心概念）

## 核心概念：用大白话讲术语
（每个术语用类比解释，如"Company=你的创业公司"）

## 界面功能介绍
（**重点章节**：逐个界面介绍，每个配截图）
- Dashboard/仪表盘
- Agent管理/任务管理
- 组织架构/设置

## 实战教程：用Web界面操作
（**主线章节**：Web界面操作步骤 + 截图）
- 第一步：安装部署（CLI）
- 第二步：登录并创建账号（Web）
- 第三步：核心操作1（Web + 截图）
- 第四步：核心操作2（Web + 截图）
- ...

## 进阶功能
（CLI批量操作、API调用等补充内容）

## 故障排除
（CLI命令为主）

## 总结
```

### 完整软件操作流程模板（2026-06-17 新增）

用户明确要求：教程必须覆盖完整的软件操作流程，不能只写部分功能。

**完整流程结构**（以 Paperclip 为例）：
```markdown
# Part 1：入门篇
## 系统介绍
## 安装部署（CLI）
## 系统登录（Web + 截图）
## 界面总览（Web + 截图）

# Part 2：核心功能篇
## 添加 Agent（Web + 截图）
## 配置 Agent（Web + 截图）
## 任务管理（Web + 截图）
## 监控面板（Web + 截图）

# Part 3：进阶篇
## 组织架构管理（Web + 截图）
## 成本控制（Web + 截图）
## API 集成（CLI）
## 故障排除（CLI）
```

**拆分规则**：
- 每篇 8000-12000 字，有独立实用价值
- 每篇开头说明是第几篇，共几篇
- 每篇结尾预告下一篇
- 每篇必须有截图，不能纯文字

**⚠️ 禁止只写部分功能**：用户原话"一定要把各种功能都演示完整"。如果一篇写不完，拆分为 2-3 篇，但必须覆盖所有主要功能。

### 发布流程
```bash
# 1. 先发布公众号草稿
python3.14 ~/.hermes/skills/wechat-article-publisher/scripts/publish_wechat.py article.md --template standard

# 2. 转换为 HTML
python3.14 ~/.hermes/skills/social-media/wordpress-publisher/scripts/md_to_wp_html.py article.md /tmp/article.html

# 3. 传到服务器
scp /tmp/article.html ubuntu@climbing.top:/tmp/article.html

# 4. 发布到攀岩者网站
ssh ubuntu@climbing.top "wp-post '标题' /tmp/article.html publish 'AI教程'"

# 5. 保存到知识库
cp article.md ~/Documents/Hermes/knowledge-base/
```

### 重新发布时必须删除旧文章
```bash
# 先删除旧文章
ssh ubuntu@climbing.top "cd /var/www/html/wordpress && wp post delete <old-id> --force"

# 再发布新文章
ssh ubuntu@climbing.top "wp-post '新标题' /tmp/article.html publish 'AI教程'"
```

### 已知系统访问地址（用户环境）

用户部署的系统地址（写作时可直接使用）：

| 系统 | 地址 | 说明 |
|------|------|------|
| Paperclip | http://100.76.2.155:3100/ | AI Agent 编排平台，需登录 |
| OpenClaw | http://localhost:18789/ui/ | 本地运行 |
| Vaultwarden | https://vault.climbing.top/ | 密码管理器，仅 VPN |
| WordPress | https://climbing.top/ | 博客网站 |

**⚠️ 截图时使用这些地址**，不要问用户要地址。

**⚠️ Paperclip 登录**：用户说"浏览器应该已经登录的"，说明之前有登录过。如果浏览器 session 过期，需要问用户要密码。不要自己猜测密码。
