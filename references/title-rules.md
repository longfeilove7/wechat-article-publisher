# 公号标题字符限制与 Emoji 规则

## 概述

公众号标题中大部分 emoji 被禁止。API 创建草稿**不校验标题**，手动发布时才报错"标题中不能含有特殊字符"。
总 emoji 数 1847，仅 396 个（21%）可用。来源：[CSDN 分析](https://blog.csdn.net/m0_46163918/article/details/133277312)

## 禁止的 Unicode 范围

从微信 JS 源码提取的正则：
```javascript
/[\u2600-\u27BF]|[\u2B00-\u2BFF]|[\u3291-\u32B0]|[\uD83C\uD83D][\uDC00-\uDFFF]/
```

| 范围 | 包含 | 状态 |
|------|------|------|
| \u2600-\u27BF | ☀☁☂等杂项符号 | ❌ 禁止 |
| \u2B00-\u2BFF | 杂项符号和箭头 | ❌ 禁止 |
| \u3291-\u32B0 | CJK兼容 | ❌ 禁止 |
| \uD83C\uD83D开头 | 大部分emoji表情 | ❌ 禁止 |

## 实测可用符号（发布验证）

仅限 U+2500-25FF（Box Drawing / Block Elements）及少量安全范围，**不含任何 emoji**：

| 符号 | Unicode | 说明 |
|------|---------|------|
| ● | U+25CF | 黑圆点 |
| ◆ | U+25C6 | 菱形 |
| ■ | U+25A0 | 方块 |
| ▲ | U+25B2 | 三角 |
| ★ | U+2605 | 黑色星 |
| ► | U+25BA | 播放键 |
| ▶ | U+25B6 | 播放键 |
| ▸ | U+25B8 | 小三角 |
| → | U+2192 | 箭头 |
| ※ | U+203B | 米字号 |
| ① | U+2460 | 带圈数字 |
| —— | — | 中文破折号 |

## 发布时被禁的符号（API 草稿可创建但发布报错）

| 符号 | Unicode | 原因 |
|------|---------|------|
| ✅ | U+2705 | 在 \u2600-\u27BF 范围 |
| ❤ | U+2764 | 在 \u2600-\u27BF 范围 |
| ⭐ | U+2B50 | 在 \u2B00-\u2BFF 范围 |
| 🔥 | U+1F525 | 代理对范围 |
| 💡 | U+1F4A1 | 代理对范围 |
| ☀ | U+2600 | 在 \u2600-\u27BF 范围 |
| 🌙 | U+1F319 | 代理对范围 |
| 📱 | U+1F4F1 | 代理对范围 |
| 🔍 | U+1F50D | 代理对范围 |
| 【】 | — | 方括号被拦截 |

## 标题最佳实践

- **长度**：17 字以内（手机端不截断），最大 64 字
- **格式**：`DayXX——早课/晚课 主题名`
- **emoji**：每标题最多 1 个
- **标点**：用中文 ！：、，。
- **禁止**：【】及大部分 emoji

## 推荐标题格式

```
❌ 【Day 01/70】☀️早课：别被AI吓到！
✅ ●Day01 别被AI吓到！用3个例子彻底搞懂人工智能
✅ Day01——早课 别被AI吓到！
```

## 系列教程标题差异化 (2026-06-16)

When publishing multiple tutorials in a series (e.g., two VPN tutorials), titles must be:
1. **差异化** — avoid similar structures like "AI 时代的 X 指南" and "AI 时代的 Y 指南"
2. **与 AI 相关** — user requires all tutorial titles to connect to AI
3. **有吸引力** — use action words, contrast, or curiosity hooks

**Bad examples** (too similar):
- ❌ "AI 时代的 Netbird 自建 VPN 组网实战：从零到企业级安全防护"
- ❌ "AI 时代的 Headscale+Tailscale 开源 VPN 部署指南：企业级安全实践"

**Good examples** (differentiated + attractive):
- ✅ "Netbird 实战：AI 工程师的私有网络搭建指南"
- ✅ "告别第三方 VPN：Headscale+Tailscale 开源组网实战"

**Pattern**: Each title should have a unique hook — one targets the audience (AI 工程师), the other targets the pain point (告别第三方).

## 测试方法

```bash
# 检查字符是否在禁止范围
python3.14 -c "
char = '💡'
code = ord(char)
in_range = (0x2600 <= code <= 0x27BF) or (0x2B00 <= code <= 0x2BFF) or (0x3291 <= code <= 0x32B0)
print(f'{char} = U+{code:04X}, forbidden: {in_range}')
"
```

## 踩坑：API 草稿 vs 发布校验

- **创建草稿**：标题不校验，任何 emoji 都能存
- **发布时**：标题被校验，禁止字符报错

**必须实际发布测试，不能只看草稿创建成功。**
