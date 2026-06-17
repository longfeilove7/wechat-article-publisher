# WeChat Draft Deletion via API

## When to use
When incorrect articles were uploaded as drafts (wrong topic, wrong numbering, duplicate) and need to be removed from the WeChat material library before publishing.

## API Endpoint
```
POST https://api.weixin.qq.com/cgi-bin/draft/delete?access_token=TOKEN
Body: {"media_id": "..."}
```

## Error codes
- `errcode: 0` — Success
- `errcode: 40001` — Invalid access token (expired, get a new one)
- `errcode: 45009` — API quota exceeded (retry later)
- `errcode: 40007` — Invalid media_id (already deleted or wrong ID)

## Delete specific drafts

```python
import json, urllib.request

appid = "wx6bf7e9916b647876"
secret = "07d774742be08889feae75ac1e2138b2"

token_url = f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={appid}&secret={secret}"
access_token = json.loads(urllib.request.urlopen(token_url).read())["access_token"]
delete_url = f"https://api.weixin.qq.com/cgi-bin/draft/delete?access_token={access_token}"

drafts_to_delete = [
    ("media_id_1", "description_1"),
    ("media_id_2", "description_2"),
]
for media_id, desc in drafts_to_delete:
    body = json.dumps({"media_id": media_id}).encode("utf-8")
    req = urllib.request.Request(delete_url, data=body, headers={"Content-Type": "application/json"})
    try:
        result = json.loads(urllib.request.urlopen(req).read())
        status = "✅" if result.get("errcode", 0) == 0 else "⚠️"
        print(f"{status} {desc}: {result}")
    except Exception as e:
        print(f"❌ {desc}: {e}")
```

## Delete ALL drafts (loop required)

`batchget` returns max **20 items per call**. To delete all drafts, loop until empty:

```python
import json, urllib.request

appid = "wx6bf7e9916b647876"
secret = "07d774742be08889feae75ac1e2138b2"

token_url = f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={appid}&secret={secret}"
access_token = json.loads(urllib.request.urlopen(token_url).read())["access_token"]

total_deleted = 0
while True:
    draft_url = f"https://api.weixin.qq.com/cgi-bin/draft/batchget?access_token={access_token}"
    body = json.dumps({"offset": 0, "count": 20, "no_content": 1}).encode("utf-8")
    req = urllib.request.Request(draft_url, data=body, headers={"Content-Type": "application/json"})
    result = json.loads(urllib.request.urlopen(req).read())
    items = result.get('item', [])
    if not items:
        break
    delete_url = f"https://api.weixin.qq.com/cgi-bin/draft/delete?access_token={access_token}"
    for item in items:
        media_id = item.get('media_id', '')
        body = json.dumps({"media_id": media_id}).encode("utf-8")
        req = urllib.request.Request(delete_url, data=body, headers={"Content-Type": "application/json"})
        try:
            resp = json.loads(urllib.request.urlopen(req).read())
            if resp.get('errcode', 0) == 0:
                total_deleted += 1
        except Exception as e:
            print(f"❌ {media_id}: {e}")
print(f"✅ 共删除 {total_deleted} 个草稿")
```

> ⚠️ Verified 2026-05-28: with 79 drafts, single-pass only deleted 20. Must loop.

## Full correction workflow (when republishing a series)
1. Scan all .md files for article numbers → compare with correct sequence
2. Fix all numbering errors in local .md files
3. Delete wrong WeChat drafts via API (above code)
4. Re-publish corrected articles via `publish_wechat.py`
5. Update WordPress posts via `wp post update <id> /tmp/file.html --path=...`
6. Update state file (media_ids, article numbers)

## ⚠️ batchdelete API 不可用（2026-06-17 确认）

**问题**：`POST /cgi-bin/draft/batchdelete` 接口返回 `errcode: 40066, errmsg: invalid url`，即使传入正确的 media_ids 数组也一样失败。

**测试结果**：
- `batchdelete` + 20个media_ids → 40066
- `batchdelete` + 单个media_id数组 → 40066
- `delete` + 单个media_id → ✅ 成功

**解决方案**：只使用 `draft/delete`（单个删除），逐个删除：
```python
for item in items:
    r = requests.post(
        f"https://api.weixin.qq.com/cgi-bin/draft/delete?access_token={token}",
        json={"media_id": item["media_id"]},
        timeout=30,
    )
```

## Notes
- Each access token is valid for 7200 seconds (2 hours)
- Deletion is permanent and cannot be undone
- The draft is removed from the material library; if already published as an article, the published article is NOT affected
- To list all drafts first: `POST /cgi-bin/draft/batchget` with `{"offset":0,"count":20,"no_content":1}`
