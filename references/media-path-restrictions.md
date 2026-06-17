# MEDIA: 路径限制（2026-06-02）

## 问题

通过 `send_message` 发送文件时，`MEDIA:<path>` 标签中的文件路径**必须在允许的媒体目录内**，否则网关会静默拒绝：

```
WARNING gateway.platforms.base: Skipping unsafe MEDIA directive path outside allowed roots
```

`send_message` 返回 `message_id: null` 表示文件未实际发送。

## 允许的目录

| 目录 | 用途 |
|------|------|
| `~/.hermes/image_cache/` | 图片（推荐） |
| `~/.hermes/cache/images/` | 图片（备用） |
| `~/.hermes/cache/screenshots/` | 浏览器截图 |
| `~/.hermes/cache/documents/` | 文档 |
| `~/.hermes/cache/audio/` | 音频 |
| `~/.hermes/cache/video/` | 视频 |

## 正确做法

```bash
# ❌ 错误：文件在任意路径
MEDIA:/home/climbing/Documents/Hermes/海报.jpg

# ✅ 正确：先复制到允许目录
cp ~/Documents/Hermes/海报.jpg ~/.hermes/image_cache/
MEDIA:/home/climbing/.hermes/image_cache/海报.jpg
```

## 代码位置

- 允许目录定义：`gateway/platforms/base.py` → `MEDIA_DELIVERY_SAFE_ROOTS`
- 环境变量扩展：`HERMES_MEDIA_ALLOW_DIRS`（冒号分隔多个路径）
- 路径检查：`filter_media_delivery_paths()` → `_media_delivery_allowed_roots()`

## 排查方法

1. 检查网关日志：`journalctl --user -u hermes-gateway --since "1 minute ago"`
2. 如果看到 "Skipping unsafe MEDIA directive path"，说明路径不在允许范围内
3. 将文件复制到 `~/.hermes/image_cache/` 后重试
