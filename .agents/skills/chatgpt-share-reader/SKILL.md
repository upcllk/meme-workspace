---
name: chatgpt-share-reader
description: 当用户提供 ChatGPT 公开分享链接（chatgpt.com/share/...）并要求读取完整对话、提取排查分析、或下载对话中的全部高清原图附件时使用。通过本机已登录的 Firefox 浏览器静默获取登录凭证。
---

# ChatGPT 分享链接读取与原图下载 (chatgpt-share-reader)

本技能用于解析 ChatGPT 的公开分享页面（`https://chatgpt.com/share/<share_id>`），提取结构化对话正文、代码块与诊断引用，并**借助本机已登录的 Firefox 浏览器自动静默获取 AccessToken**，实现会话内全部高清图片附件的无感批量下载。

## 为什么依赖 Firefox 浏览器获取凭证？

OpenAI 的公开分享链接具有以下安全特性：
1. **公开只读文本**：文本对话通过 React Router 流式序列化内嵌在 HTML 中，任何访客均可直接解析。
2. **原图附件强制鉴权**：对话中用户上传的照片和截图位于 `/backend-api/files/download/{file_id}`，该接口对匿名访客强制返回 `401 Unauthorized`，必须携带有效账号的 `Authorization: Bearer <accessToken>` 才能换取 CDN 预签名下载链接。
3. **为什么选 Firefox 而不是 Edge/Chrome**：
   * **无排他锁冲突**：Edge 运行时对其 SQLite 数据库加系统级排他锁（Windows Error 32），外部进程无法读取；Firefox 使用 SQLite WAL 模式，**浏览器运行期间允许外部脚本直接只读复制 `cookies.sqlite`**。
   * **无机器绑定加密**：Windows 上的 Firefox Cookie 为明文存储，不依赖 Windows DPAPI 或 Chromium 进程绑定的 App-Bound Encryption。
   * **全自动换取 Token**：脚本直接从 Firefox 读取 `__Secure-next-auth.session-token`，后台向 `https://chatgpt.com/api/auth/session` 静默换取合法的短效 `accessToken`，**全程无需用户按 F12 或手动复制任何 Token**。

## 适用场景

* 用户发送类似 `https://chatgpt.com/share/6ae69d79-fccc-83e9-92aa-a507a3ea48f9` 的链接。
* 用户要求查看 ChatGPT 链接内的故障排查分析、诊断建议或代码。
* 用户要求获取或分析该 ChatGPT 链接内包含的报错截图、设备照片或排查图片。

## 使用方法

### 1. 核心解析与下载脚本

使用内置 Python 脚本快速导出：

```powershell
python .agents/skills/chatgpt-share-reader/scripts/reader.py "<ChatGPT_Share_URL>" -o "<输出目录>"
```

### 2. 仅提取文本与元数据（不下载图片）

若无需下载原图或在未配置 Firefox 的环境中：

```powershell
python .agents/skills/chatgpt-share-reader/scripts/reader.py "<ChatGPT_Share_URL>" -o "<输出目录>" --no-images
```

## 输出规范

* **输出目录结构**：
  * `<输出目录>/conversation.md`：规范整理的 Markdown 交付文档，包含会话标题、原链接、提取的正文、代码块及图片关联展示。
  * `<输出目录>/images/`：下载的全部高清原图（以 `image_序号_文件ID.jpg` 命名）。
* **路径与脱敏规范**：所有保存路径与引用严禁涉及开发机真实用户名与绝对路径，一律使用相对路径或标准环境变量。
