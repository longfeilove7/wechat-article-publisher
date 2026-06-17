# Unicode 编码调试参考

## 问题描述

微信公众号文章中中文内容显示为乱码（Unicode转义序列如 `\u56fe\u7247\u6d4b\u8bd5`），而非正常中文。

## 根因分析

### 错误的实现方式

```python
def decode_escaped_unicode(text: str) -> str:
    """Convert literal \\uXXXX sequences to real Unicode characters."""
    if not text or "\\u" not in text:
        return text or ""
    if not re.search(r"\\u[0-9a-fA-F]{4}", text):
        return text
    try:
        return text.encode("utf-8").decode("unicode_escape")  # ← 这里有问题！
    except Exception:
        return text
```

**问题**：`text.encode("utf-8").decode("unicode_escape")` 会把正常的中文文本搞乱。

**执行过程**：
1. 输入：`"测试"`（正常的中文文本）
2. `text.encode("utf-8")` → `b'\xe6\xb5\x8b\xe8\xaf\x95'`（UTF-8字节序列）
3. `.decode("unicode_escape")` → `'æµ\x8bè¯\x95'`（乱码！）

**原因**：`unicode_escape` 解码器会把 UTF-8 字节序列误解为 Latin-1 字符，导致乱码。

### 正确的实现方式

```python
def decode_escaped_unicode(text: str) -> str:
    """Convert literal \\uXXXX sequences to real Unicode characters."""
    if not text or "\\u" not in text:
        return text or ""
    if not re.search(r"\\u[0-9a-fA-F]{4}", text):
        return text
    try:
        # 只处理真正的Unicode转义序列，不处理正常的中文文本
        # 使用re.sub逐个替换\\uXXXX为对应的Unicode字符
        def replace_unicode_escape(match):
            hex_str = match.group(1)
            return chr(int(hex_str, 16))
        
        return re.sub(r"\\u([0-9a-fA-F]{4})", replace_unicode_escape, text)
    except Exception:
        return text
```

**执行过程**：
1. 输入：`"测试"`（正常的中文文本）
2. `re.search(r"\\u[0-9a-fA-F]{4}", text)` → 无匹配
3. 直接返回 `"测试"`（保持不变）

**关键区别**：
- 错误方式：对所有文本都执行 `encode("utf-8").decode("unicode_escape")`
- 正确方式：只对包含 `\uXXXX` 模式的文本执行替换

## 测试用例

```python
import re

def decode_escaped_unicode(text: str) -> str:
    if not text or "\\u" not in text:
        return text or ""
    if not re.search(r"\\u[0-9a-fA-F]{4}", text):
        return text
    try:
        def replace_unicode_escape(match):
            hex_str = match.group(1)
            return chr(int(hex_str, 16))
        return re.sub(r"\\u([0-9a-fA-F]{4})", replace_unicode_escape, text)
    except Exception:
        return text

# 测试1: 正常中文文本
text1 = '测试'
print('测试1 - 正常中文:')
print('  输入:', repr(text1))
print('  输出:', repr(decode_escaped_unicode(text1)))
# 预期: '测试' (保持不变)

# 测试2: Unicode转义序列
text2 = '\\u6d4b\\u8bd5'
print('测试2 - Unicode转义序列:')
print('  输入:', repr(text2))
print('  输出:', repr(decode_escaped_unicode(text2)))
# 预期: '测试' (正确解码)

# 测试3: 混合文本
text3 = '这是\\u6d4b\\u8bd5文本'
print('测试3 - 混合文本:')
print('  输入:', repr(text3))
print('  输出:', repr(decode_escaped_unicode(text3)))
# 预期: '这是测试文本' (正确处理)

# 测试4: 无Unicode转义
text4 = '没有转义序列'
print('测试4 - 无Unicode转义:')
print('  输入:', repr(text4))
print('  输出:', repr(decode_escaped_unicode(text4)))
# 预期: '没有转义序列' (保持不变)

# 测试5: 只有\u但不是有效转义
text5 = '这是\\u文本'
print('测试5 - 无效转义:')
print('  输入:', repr(text5))
print('  输出:', repr(decode_escaped_unicode(text5)))
# 预期: '这是\\u文本' (保持不变)
```

## 影响范围

`decode_escaped_unicode` 函数被以下地方调用：
1. `markdown_to_html()` - Markdown转HTML时
2. `normalize_wechat_title()` - 标题规范化时
3. `add_draft()` 中的 digest 处理

## 调试步骤

1. 检查文章内容是否包含正常的中文字符
2. 检查 `decode_escaped_unicode` 函数是否正确处理中文
3. 检查 `_post_json_utf8` 函数的 JSON 编码设置（`ensure_ascii` 参数）
4. 创建简单测试草稿验证中文显示

## 相关错误码

- 45110: `author size out of limit` - 作者名称长度超限
- 45003: 标题长度超限
- 45004: 摘要长度超限

## _post_json_utf8 函数的 ensure_ascii 问题（2026-06-17 关键修复）

**问题**：`_post_json_utf8` 函数使用 `ensure_ascii=True` 时，`json.dumps` 会把所有中文字符编码为 `\uXXXX` 转义序列。微信API收到后**不会自动解码**这些序列，直接以字面形式存储，导致文章中显示 `\u70b9\u51fb` 而非"点击"。

```python
# 错误：ensure_ascii=True
body = json.dumps({"content": "你好"}, ensure_ascii=True).encode("utf-8")
# → b'{"content": "\\u4f60\\u597d"}'
# 微信存储后用户看到的是 \u4f60\u597d

# 正确：ensure_ascii=False
body = json.dumps({"content": "你好"}, ensure_ascii=False).encode("utf-8")
# → b'{"content": "\xe4\xbd\xa0\xe5\xa5\xbd"}'
# 微信正确解析为"你好"
```

**修复**：`_post_json_utf8` 必须使用 `ensure_ascii=False`：
```python
def _post_json_utf8(self, url, params, payload):
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    ...
```

**影响范围**：所有调用 `_post_json_utf8` 的地方，包括 `add_draft`、`submit_publish`、`get_publish_status`。

**调试方法**：在 `_post_json_utf8` 中添加临时调试输出，检查发送的JSON字节：
```python
print(f"DEBUG: {body[:200]}", file=sys.stderr)
```
- 如果看到 `\xe4\xbd\xa0`（UTF-8字节）→ 正确
- 如果看到 `\\u4f60`（ASCII字面量）→ 错误，改用 `ensure_ascii=False`

## 微信API编码注意事项

1. **JSON编码**：`_post_json_utf8` 必须使用 `ensure_ascii=False`（中文以UTF-8字节发送，不是Unicode转义序列）
2. **HTTP头**：设置 `Content-Type: application/json; charset=utf-8`
3. **响应解码**：使用 `resp.content.decode("utf-8")` 解析响应
