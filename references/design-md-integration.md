# DESIGN.md Integration

公众号有两个模板（standard 和 viral），都必须遵守 DESIGN.md 规范。

## 规范位置
- DESIGN.md: ~/Documents/Hermes/DESIGN.md
- 颜色规范: 蓝色系（primary=#2457c5, accent=#3b6dd8, blockquote=#7aa2ff）

## 模板对齐规则
- standard 模板: 蓝色系，已对齐规范
- viral 模板: 也必须用蓝色系（不能用橙红色系），已对齐规范
- 所有新模板必须先写 DESIGN.md，再实现代码

## 关键样式值（来自DESIGN.md）
- 正文颜色: #333333
- h2: background=#f5f8ff, border-left=4px solid #3b6dd8, border-radius=4px
- blockquote: background=#f4f7ff, border-left=4px solid #7aa2ff, border-radius=8px, padding=1.2em 1.5em
- code-block: background=#1e1e1e, border-left=4px solid #00bfff, border-radius=12px
- 强调色: #2457c5（标签、链接等）

## 教训
用户明确指出：规范是源头，实现必须对齐规范。不能反过来修改规范去迁就实现。
