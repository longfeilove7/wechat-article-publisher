# 微信公众号图片上传完整方案

## 两个关键上传接口

### 1. 永久素材上传（封面图专用）

- **接口**：`POST https://api.weixin.qq.com/cgi-bin/material/add_material`
- **参数**：`access_token`、`type=image`
- **返回**：`media_id`（必填给草稿接口 `thumb_media_id`）+ `url`
- **限制**：单图≤2M，jpg/png/gif，占用素材库10万上限
- **用途**：文章封面、次条封面

### 2. 正文内图片上传（文章插图专用）

- **接口**：`POST https://api.weixin.qq.com/cgi-bin/media/uploadimg`
- **参数**：仅 `access_token`，无type
- **返回**：微信CDN图片URL（直接写进HTML `<img src="xxx">`）
- **优势**：不占用素材库容量，无10万限制
- **限制**：单图≤1M，仅jpg/png
- **用途**：正文所有配图、截图、分割图

**致命坑**：外网/OSS本地图片链接直接写HTML会被微信过滤，所有图片必须上传微信拿到内部URL

## 完整自动化流程

1. 获取 `access_token`（2小时有效期，缓存复用）
2. 处理封面图：调用永久素材接口 → 保存 `thumb_media_id`
3. 处理正文所有图片：
   - 扫描HTML/Markdown里全部本地图片路径
   - 循环调用 `uploadimg` 上传每张图，拿到wx CDN链接
   - 替换原文里本地路径为微信URL
4. 组装完整HTML `content`（所有图片已替换成微信地址）
5. 调用草稿新增接口 `draft/add`，传入封面media_id+正文HTML
6. 可选：草稿提交群发审核

## 图片路径格式要求

公众号脚本 `replace_content_images` 支持的格式：
- `file:///absolute/path/to/image.png` — 本地文件
- `http://` / `https://` — 远程URL
- `~/.hermes/...` — **不支持**，必须转为 `file:///home/user/...`

## 常见踩坑

1. **图片不显示、空白**
   - 原因：正文图用了永久素材media_id，或外链未上传
   - 解决：正文统一用 `uploadimg` 拿URL，`<img>` 只填URL

2. **封面报错53404**
   - 原因：thumb_media_id是正文上传接口返回的链接，不是永久素材media_id
   - 解决：封面必须调用 `add_material` 获取media_id

3. **40127 access_token无效**
   - 解决：检查IP白名单、AppID/Secret正确，token缓存2小时刷新

4. **图片超限报错**
   - 封面≤2M、正文图≤1M，gif仅能做封面，正文不支持gif

5. **素材库满10万**
   - 正文图走uploadimg，不占用容量；封面定期删除无用永久素材

## 验证图片是否正确上传

```python
# 1. 检查 replace_content_images 返回值
new_html = client.replace_content_images(token, html_content)
soup = BeautifulSoup(new_html, 'html.parser')
for img in soup.find_all('img'):
    src = img.get('src')
    assert 'mmbiz.qpic.cn' in src, f'图片未上传: {src}'

# 2. 检查草稿中的图片（懒加载机制）
resp = requests.post(
    'https://api.weixin.qq.com/cgi-bin/draft/batchget',
    params={'access_token': token},
    json={'offset': 0, 'count': 1, 'no_content': 0},
)
data = resp.json()
for item in data['item']:
    html = item['content']['news_item'][0]['content']
    soup = BeautifulSoup(html, 'html.parser')
    for img in soup.find_all('img'):
        data_src = img.get('data-src')
        assert 'mmbiz.qpic.cn' in data_src, f'草稿中图片未上传: {img.attrs}'
```

## 微信懒加载机制

微信公众号存储草稿时使用懒加载：
- `src` 属性被清除（设为 `None`）
- `data-src` 属性包含真实的微信CDN URL
- 用户在微信中查看文章时，图片从 `data-src` 加载

这是正常行为，不是bug。
