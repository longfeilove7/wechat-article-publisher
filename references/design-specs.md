# 设计规范详细说明

## 天气动态配色系统（2026-05-28 集成）

天气 palette 默认对所有模板生效（`--no-weather` 可禁用）。

### palette 结构
```python
{
    "name": "暮色紫",
    "primary": "#9370db",    # 主色
    "accent": "#ffd700",     # 强调色
    "gradient": [...],       # 渐变色列表
    "glow": "rgba(...)",     # 发光色
    "bg_tint": "rgba(...)",  # 背景色调
    "text_accent": "#...",   # 强调文字色（深色背景用）
}
```

### palette 应用的组件（standard 模板）

| 组件 | 颜色来源 | 对比度保障 |
|------|---------|-----------|
| h2 大数字 | `primary` rgba 0.4 | 装饰色，不需要 |
| h2 主标题 | `text_accent` | `_ensure_contrast(..., 4.5)` |
| CHAPTER标签 | `primary` 暗化 10% | `_ensure_contrast(..., 3.0)` |
| 分割线 | `primary` rgba 0.4 | 装饰色 |
| 引导语文字 | `text_accent` | `_ensure_contrast(..., 4.5)` on #f5f8ff |
| 引用块左边框 | `primary` | 装饰色 |
| 文末图标圈 | `primary` 与 #e8ecf1 混合 | 装饰色 |
| 文末标签 | `primary` | `_ensure_contrast(..., 4.5)` on #f5f8ff |
| infocard | `primary` / `accent` | 深色背景上，白色文字 |

### 对比度辅助函数
- `_ensure_contrast(fg, bg, min_ratio)` — 自动加深颜色直到达标
- `_darken(hex, factor)` — 按比例加深（0.25 = 暗25%）
- `_hex_to_rgb(hex)` — hex 转 (r, g, b)
- `_contrast_ratio(c1, c2)` — WCAG 2.0 对比度计算

## 代码块样式（VS Code 深色编辑器风格）
- 深色背景 #1e1e1e（唯一保持深色的元素）
- 顶部红黄绿三色圆点
- 等宽字体（Menlo/Monaco/Courier New）
- 蓝色左边框 #00bfff

## 引用块样式（standard）
- 浅蓝底 #f4f7ff + 左边框 `primary`（天气主色）
- 文字颜色 #43506a
- 4px 圆角

## h2 标题样式（standard + 天气 palette）
- 无背景，无边框
- CHAPTER 标签：`primary` 暗化版，11px 大写（**不带编号**，显示"CHAPTER"而非"CHAPTER 01"）
- 大数字：`primary` rgba 0.4，48px（**必须保留**，这是视觉装饰元素）
- 主标题：`text_accent`（保障对比度），22px
- 副标题：灰色 rgba(150,150,150,0.7)，11px（**不带编号**，如"PRACTICE"而非"PRACTICE 01"）

> ⚠️ "CHAPTER后不加编号" ≠ "删除大数字"。用户明确区分：CHAPTER文字不带编号，但大数字视觉元素必须保留。

## 文末互动引导（standard）
- 背景 #f5f8ff，边框 #dce9ff，圆角 16px
- 图标圈：`primary` 浅色 tint
- 标签：`primary`（保障对比度）
- 文字 #1f2937

## 所有图片样式
```
border-radius:12px;border:1px solid #e2e8f0;box-shadow:0 2px 8px rgba(0,0,0,0.08)
```

## 流程图
统一使用 light 主题（白底+蓝色节点）。

## 段首缩进
- `text-indent: 2em`
- `letter-spacing: 1.2px`（参考优质公众号排版，之前0.01em太紧凑）
- 清理不可见字符：`\xa0`、`\xad`、`\u3000`、`\u200b`、`\ufeff`

## DESIGN.md 版本历史
- v1 (standard)：蓝色科技感，浅色背景
- v2 (dark)：CHAPTER风格，白色背景
- v3 (cyber-shrimp)：赛博霓虹风，彩虹渐变
- v4 (dynamic-weather)：天气+时间动态配色（24种方案）
- v5 (integrated)：天气 palette 集成到 standard 模板（2026-05-28）
