# 本节要点卡片样式参考（2026-05-28 定稿）

## 位置
`scripts/section_cards.py` 中的 `generate_card()` 函数

## 标签样式

### 当前样式（2026-05-28 用户确认）
```html
<span style="display:inline-block;margin:2px 4px;padding:3px 10px;color:#333333;font-size:13px;">✦ 要点文字</span>
```

**关键属性**：
- 文字颜色：`#333333`（黑色）
- **无背景色**（background 已删除）
- **无圆角**（border-radius 已删除）
- 保留内边距和 margin

### 卡片容器样式
```html
<div style="margin:1em 0;padding:0.8em 1em;background:linear-gradient(135deg,rgba(240,244,255,0.9),rgba(230,238,255,0.95)) padding-box,linear-gradient(90deg,{gradient_str}) border-box;border:2px solid transparent;border-left:4px solid {rc};border-radius:12px;box-shadow:0 4px 20px {glow},0 0 10px {rc}40;">
    <div style="font-size:13px;color:{rc};margin-bottom:0.5em;font-weight:700;">📌 本节要点</div>
    <div style="line-height:2;">{items}</div>
</div>
```

## ⚠️ 教训

1. **标签文字颜色不要用主题前景色** → 用户要求黑色 `#333333`
2. **标签不要有背景色** → 用户明确要求删除
3. **后期颜色跟随天气变化** → 当前硬编码，待集成
