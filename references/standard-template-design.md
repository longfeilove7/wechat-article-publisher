# Standard Template Design Reference (v3 - 天气动态配色)

## 模板概述
Standard 模板是默认的公众号文章模板，采用 CHAPTER 风格标题 + 浅色引导 + 天气动态配色。

**与 dark 模板的区别**：
- standard：白底 + 浅色 h2 + CHAPTER 风格 + 天气 palette
- dark：白底 + 彩虹渐变边框 + 玻璃效果

## 设计迭代历史
1. **v1 初版**：浅蓝背景h2 + 蓝色左边框 + 浅蓝渐变文末引导
2. **v2 CHAPTER风格**（2026-05-28）：深色背景标题卡片 + 深色文末引导
3. **v3 天气动态配色**（2026-05-28 定稿）：
   - h2 标题改为浅色风格（天气 palette 主色左边框 + 浅蓝背景）
   - 文末引导改为浅色（#f5f8ff 背景 + 天气主色图标）
   - CHAPTER 标签不带编号（仅 "CHAPTER"）
   - 副标题不带编号（仅 "PRACTICE"）
   - 大数字已删除
   - 作者简介自动包裹圆角矩形框
   - 天气 banner 在文章最顶部

## 当前配色方案（v3）

| 用途 | 色值 | 说明 |
|------|------|------|
| h2背景 | #f5f8ff | 浅蓝色 |
| h2左边框 | 天气 palette primary | 自动对比度保障 |
| h2标题色 | #333 | 深灰色 |
| CHAPTER标签 | 天气 palette primary | `_ensure_contrast` 保障 |
| 文末背景 | #f5f8ff | 浅蓝色 |
| 文末图标 | 天气 palette primary | 自动配色 |
| 作者简介背景 | #f8fafc | 极浅灰 |
| 作者简介边框 | #e2e8f0 | 浅灰边框 |
| 代码块 | #1e1e1e | 唯一保持深色的元素 |

## 组件样式

### CHAPTER 风格 h2 标题（无编号）
```html
<h2 style="margin:50px 0 32px;padding:0;text-indent:0;background:transparent;border:none;border-radius:0;box-shadow:none;">
  <div style="display:flex;align-items:center;gap:16px;margin-bottom:8px;">
    <span style="font-size:11px;font-weight:400;letter-spacing:3px;text-transform:uppercase;color:{safe_label};white-space:nowrap;">CHAPTER</span>
    <span style="flex:1;height:1px;background:{num_rgba};"></span>
  </div>
  <div style="display:flex;align-items:stretch;gap:16px;margin-bottom:4px;">
    <div style="display:flex;flex-direction:column;justify-content:center;">
      <span style="font-size:22px;font-weight:700;color:{safe_title};line-height:1.4;">主标题文字</span>
      <span style="font-size:11px;font-weight:400;color:rgba(150,150,150,0.7);letter-spacing:1px;margin-top:4px;">ENGLISH · 中文概括</span>
    </div>
  </div>
</h2>
```

**关键变化（v3）**：
- ❌ 不带章节编号（"CHAPTER" 而非 "CHAPTER 01"）
- ❌ 不带大数字（已删除 "01" 大字）
- ❌ 副标题不带编号（"PRACTICE" 而非 "PRACTICE 01"）
- ✅ 颜色跟随天气 palette（`safe_label`, `safe_title`, `num_rgba`）

### 作者简介圆角框
```html
<div style="margin:24px 0;padding:16px 20px;background:#f8fafc;border:1px solid #e2e8f0;border-radius:12px;">
  <p>作者：攀岩者，技术总监...</p>
  <p>主导过多个千万级...</p>
</div>
```

### 文末互动引导（浅色风格）
```html
<section style="margin:32px 0 16px;padding:24px 20px;background:#f5f8ff;border-radius:16px;text-align:center;">
  <p style="color:#333;">既然看到这里了...</p>
  <div><!-- 天气 palette 主色图标 --></div>
</section>
```

## 天气 Banner

位置：文章最顶部（section 开标签之后）
结构：
- 顶部：引导文字"👆 点击上方蓝字关注我"
- 天气 icon + 城市/温度/描述 + 天气文案
- 外层：overflow:hidden, border-radius:16px

有天气 banner 时跳过独立引导卡片（`skip_lead=True`）。

## vs dark 模板对比

| 元素 | standard (v3) | dark (v3.2) |
|------|---------------|-------------|
| 背景 | 白色 | 白色 |
| h2标题 | CHAPTER+浅色背景+天气palette | CHAPTER+彩虹渐变左边框 |
| 引用块 | 浅蓝背景 | 实色蓝色左边框 |
| 互动引导 | 浅蓝背景+天气palette图标 | 彩虹渐变边框+三连图标 |
| infocard | 天气palette渐变头部 | 彩虹渐变头部 |
| 作者简介 | 圆角矩形框 | 圆角矩形框 |

## 实现文件
- publish_wechat.py：`--template standard` 参数
- weather.py：天气 palette + banner 生成
- 函数：`_style_author_bio()` 作者简介圆角框
- 函数：`_ensure_contrast()` 对比度保障

## 调试方法（PDCA）
1. **Plan**：明确要改哪个组件
2. **Do**：修改一处CSS/HTML
3. **Check**：`--dry-run` 生成预览 → `browser_vision` 检查
4. **Action**：继续 / 修复 / 回滚

**⚠️ 每次只改一个组件！**
