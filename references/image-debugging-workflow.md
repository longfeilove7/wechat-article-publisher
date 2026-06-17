# 微信公众号图片调试工作流

## 问题诊断流程

### 1. 检查图片链接格式
```bash
grep '!\[' article.md
```
- ✅ `file:///home/climbing/...` — 正确格式
- ❌ `~/.hermes/...` — 错误格式，`replace_content_images` 会跳过
- ✅ `https://...` — 远程URL，会自动上传

### 2. 验证图片上传
```python
import sys
sys.path.insert(0, 'scripts')
from publish_wechat import *
import markdown

client = WeChatClient(app_id, app_secret)
token = client.get_token()

html = markdown.markdown(md_content, extensions=['tables', 'fenced_code'])
new_html = client.replace_content_images(token, html)

from bs4 import BeautifulSoup
soup = BeautifulSoup(new_html, 'html.parser')
for img in soup.find_all('img'):
    src = img.get('src')
    print(f'  src: {src}')
    # 应该是 http://mmbiz.qpic.cn/... 格式
```

### 3. 创建简单测试草稿
```python
test_html = f'<h1>测试</h1><p>下面应该有一张图片：</p><img src="{img_url}" alt="测试"><p>图片应该能正常显示。</p>'
# 用 draft/add API 创建草稿
```

### 4. 检查草稿中的图片
```python
resp = requests.post(
    'https://api.weixin.qq.com/cgi-bin/draft/batchget',
    params={'access_token': token},
    json={'offset': 0, 'count': 1, 'no_content': 0},
)
data = resp.json()
for item in data['item']:
    html_content = item['content']['news_item'][0]['content']
    soup = BeautifulSoup(html_content, 'html.parser')
    for img in soup.find_all('img'):
        print(f'  src: {img.get("src")}')        # None（懒加载）
        print(f'  data-src: {img.get("data-src")}')  # 微信URL
```

### 5. 在微信中预览
- 公众号后台 → 草稿 → 预览 → 发送到自己微信
- 在微信中打开，确认图片显示

## 关键发现

### 微信懒加载机制
微信存储草稿时，将 `<img src="URL">` 转换为 `<img data-src="URL">`（src 属性被清除）。这是正常的懒加载机制，用户在微信中查看文章时图片会正常显示。

### 预览HTML时机
预览HTML（`preview_path.write_text(article.content)`）在 `replace_content_images` 之前生成，所以预览HTML中的图片仍是本地路径。实际发布到微信的图片已正确上传。

### 圆角图片实现
- ❌ PIL 圆角 + 透明通道：微信不支持 PNG 透明通道，显示白色背景
- ❌ CSS `border-radius` 直接加在 `<img>` 上：微信公众号不生效
- ✅ CSS 容器方式：`<div style="border-radius:16px;overflow:hidden;">` 包裹 `<img>`

**注意**：容器方式需要在 `replace_content_images` 中图片上传成功后创建容器，而不是在 `optimize_for_wechat_html` 中（那时图片还是本地路径）。但如果在 `replace_content_images` 中创建容器，需要注意 `BeautifulSoup` 的 `wrap()` 方法可能影响后续迭代。建议在 `replace_content_images` 之后单独处理。

### 修改脚本后的验证步骤
```bash
# 1. 语法检查
python3.14 -c "from publish_wechat import *"

# 2. 功能测试（用简单图片）
python3.14 -c "
import sys; sys.path.insert(0, 'scripts')
from publish_wechat import *
client = WeChatClient(app_id, app_secret)
token = client.get_token()
html = '<p>测试</p><img src=\"file:///path/to/test.png\">'
new_html = client.replace_content_images(token, html)
from bs4 import BeautifulSoup
soup = BeautifulSoup(new_html, 'html.parser')
for img in soup.find_all('img'):
    print(f'src: {img.get(\"src\")[:50]}')
"

# 3. 创建简单测试草稿验证最终效果
```

## 常见错误

| 症状 | 原因 | 修复 |
|------|------|------|
| 图片不显示 | 路径用 `~/.hermes/...` | 改为 `file:///home/climbing/...` |
| 图片不显示 | 路径用相对路径 | 改为绝对路径 |
| 图片不显示 | 外部URL未上传 | 脚本会自动上传，检查网络 |
| 图片显示直角 | CSS border-radius 不生效 | 用容器包裹方式 |
| 图片显示白色背景 | PIL 圆角 + 透明通道 | 改用 CSS 容器方式 |
