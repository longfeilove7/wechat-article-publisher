# 知乎反爬拦截（2026-06-04）

## 问题

知乎专栏文章（zhuanlan.zhihu.com）对自动化访问有严格反爬：
- curl + 任意UA → 返回JS challenge页面（zse-ck脚本），无实际内容
- browser_navigate → 返回40362错误码"请求存在异常"
- 手机UA同样被拦截
- grep提取initialData → 页面无此标签（challenge页不含文章数据）

## 替代方案

1. **请用户手动复制内容**：最可靠，知乎反爬对真人访问无影响
2. **用户截图**：用vision_analyze识别内容
3. **web_extract工具**：未在本次测试，可能有不同结果
4. **知乎API**：需要登录cookie，且API也有频率限制

## 结论

知乎专栏文章不要尝试自动化抓取，直接请用户复制粘贴或截图。
