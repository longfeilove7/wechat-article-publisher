# CHAPTER 标题样式参考（2026-05-28 最新）

## 布局结构（三层，有大数字）

```
CHAPTER  ———————————    ← 第一层：标签 + 分割线
01  主标题                ← 第二层：大数字 + 主标题
    ENGLISH · 中文概括    ← 第三层：副标题（缩进对齐主标题）
```

**关键规则**：
- ✅ "CHAPTER" 标签不带编号文字（"CHAPTER" 而非 "CHAPTER 01"）
- ✅ 大数字视觉元素（01、02、03...）保留在标题左侧，48px半透明色
- ✅ 副标题不带编号（"PRACTICE" 而非 "PRACTICE 01"）

## 第一层：CHAPTER 标签 + 分割线

```html
<div style="display:flex;align-items:center;gap:16px;margin-bottom:8px;">
  <span style="font-size:11px;font-weight:400;letter-spacing:3px;text-transform:uppercase;color:{safe_label};white-space:nowrap;">CHAPTER</span>
  <span style="flex:1;height:1px;background:{num_rgba};"></span>
</div>
```

## 第二层：大数字 + 主标题 + 副标题

```html
<div style="display:flex;align-items:stretch;gap:16px;margin-bottom:4px;flex-wrap:nowrap;">
  <span style="font-size:48px;font-weight:900;line-height:1;color:{num_rgba};font-style:italic;min-width:50px;">{chapter_num:02d}</span>
  <div style="display:flex;flex-direction:column;justify-content:center;min-width:0;flex:1;">
    <span style="font-size:22px;font-weight:700;color:{safe_title};line-height:1.4;">主标题文字</span>
    <span style="font-size:11px;font-weight:400;color:{subtitle_color};letter-spacing:1px;margin-top:4px;">ENGLISH · 中文概括</span>
  </div>
</div>
```

## 容器

```html
<h2 style="margin:50px 0 32px;padding:0;text-indent:0;background:transparent;border:none;border-radius:0;box-shadow:none;">
  <!-- 两层内容 -->
</h2>
```

## 副标题内容规则

### 格式
`英文关键词 · 中文概括`

### 关键规则
- **中文概括不能重复主标题！** 必须是主标题的**属性概括**
- **英文关键词不带编号**（PRACTICE，不是 PRACTICE 01）
- **副标题颜色动态化**（2026-05-28 修复）：基于 primary 色降低饱和度和亮度，而非硬编码灰色

### 副标题颜色实现
```python
# 使用动态灰色：基于primary色降低饱和度和亮度
subtitle_color = f"rgba({_hex_to_rgb(primary)[0]},{_hex_to_rgb(primary)[1]},{_hex_to_rgb(primary)[2]},0.5)"
subtitle_tag["style"] = f"font-size:11px;font-weight:400;color:{subtitle_color};letter-spacing:1px;margin-top:4px;"
```

**好处**：副标题颜色随天气palette变化，保持视觉一致性（如晴天金色系、雨天蓝色系）

### 映射表（可扩展）

| 主标题关键词 | 英文 | 中文概括 |
|---|---|---|
| 回顾 | REVIEW | 知识回顾 |
| 练习一 | PRACTICE | 扩写技巧 |
| 练习二 | PRACTICE | 快速上手 |
| 练习三 | PRACTICE | 自我诊断 |
| 行动项 | ACTION | 动手实践 |
| 深读 | DEEP READ | 延伸阅读 |
| 预告 | PREVIEW | 明日预告 |
| 总结 | SUMMARY | 核心总结 |

### 示例

| 主标题 | 副标题 |
|---|---|
| 上篇回顾：结构化提示词的四个零件 | REVIEW · 知识回顾 |
| 练习一：把一句话扩写成结构化提示词 | PRACTICE · 扩写技巧 |
| 练习二：填空模板，5分钟上手 | PRACTICE · 快速上手 |
| 今日行动项 | ACTION · 动手实践 |
| 下篇预告 | PREVIEW · 明日预告 |

## ⚠️ 关键教训

1. **CHAPTER 标签不带编号文字**：`chapter_label.string = "CHAPTER"` 而非 `f"CHAPTER {chapter_num:02d}"`
2. **大数字视觉元素必须保留**：`{chapter_num:02d}` 显示在标题左侧（48px，半透明色，italic）
3. **副标题不带编号**：`"PRACTICE"` 而非 `"PRACTICE 01"`
4. **副标题不能重复主标题**：是属性概括，不是截取
5. **颜色跟随天气 palette**：`safe_label`, `safe_title`, `num_rgba` 都从 palette 计算
6. **删除独立 `<hr>` 分割线**：markdown 的 `---` 会生成 `<hr>`，必须删除
7. **保留 CHAPTER 标签旁边的分割线**：这是 flex 布局的 span，不是 `<hr>`
8. **"CHAPTER后不加编号" ≠ "删除大数字"**：用户说的是CHAPTER文字后面不加编号（如"CHAPTER 01"→"CHAPTER"），不是要把左侧的大数字视觉元素删掉。这是两个不同的东西！
9. **title_row 必须 `flex-wrap:nowrap`**：手机端窄屏下，大数字（48px）+标题可能超出容器宽度导致换行。`flex-wrap:nowrap` 强制不换行，配合 `min-width:50px` 确保数字始终可见
10. **CHAPTER 标签必须 `white-space:nowrap`**：旧版HTML中"CHAPTER 03"在单个`<span style="display:block">`内，`letter-spacing:3px`导致窄屏下文字变宽换行。新版已将"CHAPTER"和大数字分离到不同元素，"CHAPTER"标签加`white-space:nowrap`防止换行
11. **修改代码后必须重新生成HTML**：旧的preview文件不会自动更新，必须重新运行脚本才能看到效果
12. **right_col 需要 `min-width:0;flex:1`**（2026-05-28 修复）：防止长标题在极窄屏幕上溢出flex容器。`min-width:0` 允许flex子元素收缩到内容宽度以下，`flex:1` 让它占据剩余空间

## 手机端换行问题修复（2026-05-28）

### 问题
用户反馈"03"等章节号在手机端换行。

### 根因
旧版HTML中"CHAPTER 03"在单个`<span style="display:block">`内，`letter-spacing:3px`导致窄屏下文字变宽换行。

### 修复方案
1. **"CHAPTER"标签单独一行**：加 `white-space:nowrap` 防止换行
2. **大数字在独立span中**：加 `min-width:50px` 确保数字始终可见
3. **title_row 加 `flex-wrap:nowrap`**：防止数字和标题换行

### 代码实现
```python
# CHAPTER 标签 + 分割线（同一行）
chapter_row = soup.new_tag("div")
chapter_row["style"] = "display:flex;align-items:center;gap:16px;margin-bottom:8px;"
chapter_label = soup.new_tag("span")
chapter_label.string = "CHAPTER"
chapter_label["style"] = f"font-size:11px;font-weight:400;letter-spacing:3px;text-transform:uppercase;color:{safe_label};white-space:nowrap;"
chapter_row.append(chapter_label)
chapter_line = soup.new_tag("span")
chapter_line["style"] = f"flex:1;height:1px;background:{num_rgba};"
chapter_row.append(chapter_line)
h2.append(chapter_row)

# 添加标题区（大数字+标题+副标题）
title_row = soup.new_tag("div")
title_row["style"] = "display:flex;align-items:stretch;gap:16px;margin-bottom:4px;flex-wrap:nowrap;"
# 左侧大数字
num_tag = soup.new_tag("span")
num_tag.string = f"{chapter_num:02d}"
num_tag["style"] = f"font-size:48px;font-weight:900;line-height:1;color:{num_rgba};font-style:italic;min-width:50px;"
title_row.append(num_tag)
# 右侧标题区（主标题+副标题垂直排列）
right_col = soup.new_tag("div")
right_col["style"] = "display:flex;flex-direction:column;justify-content:center;min-width:0;flex:1;"
# 中文标题（天气强调色，已保障对比度）
text_tag = soup.new_tag("span")
text_tag.string = h2_text
text_tag["style"] = f"font-size:22px;font-weight:700;color:{safe_title};line-height:1.4;"
right_col.append(text_tag)
# 英文副标题（动态灰色，基于primary色）
subtitle_color = f"rgba({_hex_to_rgb(primary)[0]},{_hex_to_rgb(primary)[1]},{_hex_to_rgb(primary)[2]},0.5)"
subtitle_tag = soup.new_tag("span")
subtitle_tag.string = f"{en_text} · {cn_text}"
subtitle_tag["style"] = f"font-size:11px;font-weight:400;color:{subtitle_color};letter-spacing:1px;margin-top:4px;"
right_col.append(subtitle_tag)
h2.append(title_row)
```

### 教训
- 修改代码后必须重新生成HTML才能看到效果，旧的preview文件不会自动更新
- 手机端窄屏下，`letter-spacing` 会导致文字变宽，需要 `white-space:nowrap` 防止换行
- flex 布局中，`flex-wrap:nowrap` 可以防止子元素换行
