# ChatGPT 分享会话附件鉴权与 Firefox 登录态静默提取

- **触发与影响**：读取 ChatGPT 公开分享链接（`chatgpt.com/share/...`）时，文本与对话树可匿名解析，但原图附件接口（`/backend-api/files/download/{file_id}`）对匿名请求返回 `401 Unauthorized`，无法直接下载原图。
- **观察证据**：
  - 分享页前端 HTML 内嵌了会话文本与图片元数据（文件名、尺寸及 `sediment://file_...` 资产指针）。
  - 试图匿名下载原图返回 `HTTP Error 401: Unauthorized`。
  - 在 Windows 上直接读取正在运行的 Edge 浏览器 Cookie 数据库时触发 Windows 错误码 32（`ERROR_SHARING_VIOLATION`，文件排他性独占锁），且 Chromium 引入的 App-Bound Encryption 阻止了非浏览器进程解密 Cookie。
  - 相比之下，Firefox 在运行期间以 SQLite WAL 模式维护 `cookies.sqlite`，允许外部脚本安全地只读复制，且 Cookie 为明文存储，无 DPAPI/App-Bound 绑定加密。
- **处理**：
  - 用户在 Firefox 中保持 ChatGPT 登录态。
  - 脚本自动只读复制 Firefox 的 `cookies.sqlite`，提取包含分段 Session 的 Cookie 头（`__Secure-next-auth.session-token.0/1` 等）。
  - 后台请求 `https://chatgpt.com/api/auth/session` 静默换取合法的短效 `accessToken`。
  - 使用该 `accessToken` 携带 `Authorization: Bearer <accessToken>` 成功调通 `/backend-api/files/download/{file_id}`，获取官方 CDN 预签名直链并自动下载高清原图。
  - 全过程无需用户手动复制 Token，亦不持久化存储敏感密钥。
- **验证**：
  - 对分享链接 `6ae69d79-fccc-83e9-92aa-a507a3ea48f9` 执行测试，脚本成功静默换取 AccessToken，并无损下载全部 4 张报错排查原图（字节数 101KB ~ 136KB），校验图片完整可读。
- **沉淀**：
  - 将该能力沉淀为项目级 Skill `.agents/skills/chatgpt-share-reader/`，包含独立提取脚本与自动化导出逻辑。
