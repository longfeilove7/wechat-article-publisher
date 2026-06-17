# Config Recovery

## WeChat 公众号配置

配置文件路径：`~/skills/wechat-article-publisher/config.json`

```json
{
  "wechat": {
    "app_id": "wx6bf7e9916b647876",
    "app_secret": "07d774742be08889feae75ac1e2138b2",
    "author": ""
  }
}
```

## 备份位置

如果 config.json 被清空或丢失，可从以下位置恢复：

- **OpenClaw workspace**：`~/.openclaw/workspace/skills/wechat-article-publisher/config.json`
  - 这是 OpenClaw 的独立 skill 副本，不受 Hermes 侧操作影响

## 教训

- 重构 SKILL.md 时不要碰 config.json（凭据文件）
- config.json 应视为用户数据，不是 skill 代码的一部分
