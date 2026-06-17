# 本地图片路径规范

## 本地图片必须用 file:// 前缀（2026-06-17 关键修复）

**问题**：markdown 中引用本地截图 `~/.hermes/image_cache/paperclip/login-page.png`，发布后图片全部不显示。

**根因**：`replace_content_images()` 函数只处理两种路径格式：
- `file://` 开头的本地路径 → 读取文件并上传
- `http://` / `https://` 开头的远程URL → 下载并上传

`~/.hermes/...` 既不是 `file://` 也不是 `http://`，被完全跳过。

**修复**：本地图片必须用 `file:///home/climbing/.hermes/...` 格式（三个斜杠，绝对路径）。

```markdown
<!-- ❌ 错误：~ 路径 -->
![截图](~/.hermes/image_cache/paperclip/login-page.png)

<!-- ✅ 正确：file:// 绝对路径 -->
![截图](file:///home/climbing/.hermes/image_cache/paperclip/login-page.png)
```

**验证**：`grep -oP 'src="[^"]*"' preview.html` 检查图片是否被替换为 `mmbiz.qpic.cn` URL。

**教训**：公众号脚本不会自动展开 `~` 路径。任何本地文件引用都必须用完整的 `file:///absolute/path` 格式。

---

## 微信图片懒加载机制（2026-06-17）

**现象**：通过API查询草稿内容时，图片的 `src` 属性为 `None`，但 `data-src` 属性包含真实的微信图片URL。

**原因**：微信公众号使用懒加载（lazy loading）机制，`src` 是占位符，`data-src` 是实际图片地址。

**验证方法**：检查 `data-src` 属性是否包含 `mmbiz.qpic.cn`：
```python
for img in soup.find_all('img'):
    data_src = img.get('data-src')
    if data_src and 'mmbiz.qpic.cn' in data_src:
        print('✓ 图片已上传')
```

**这不是bug**：用户在手机上查看文章时，图片会正常显示。

---

## 图片上传工作流

1. 截图保存到 `~/.hermes/image_cache/` 目录
2. 在 markdown 中用 `file:///home/climbing/.hermes/image_cache/xxx.png` 引用
3. 发布时脚本自动上传到微信服务器
4. 预览HTML中图片仍是本地路径（因为预览在上传之前生成）
5. 实际草稿中图片已替换为微信URL（存在 `data-src` 属性中）
