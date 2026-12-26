# 2026-12-26 gdrive 插件限流、子进程鉴权丢失与 JSON 输出差异

## 1. 现象与触发条件
通过 Antigravity gdrive 插件批量上传 3 支终版 MP4 时依次遇到三类问题：1) Python subprocess.run(['gdrive', ...]) 报 no credentials found；2) gdrive mutate mkdir --json 输出纯文本 Created... 导致 JSON 解析失败；3) 短时连续调用触发 403 RATE_LIMIT_EXCEEDED，且 readonly info --json 未返回 md5Checksum。

## 2. 影响范围
所有使用 gdrive CLI 自动化建目录、上传大视频并校验回写元数据的脚本与工作流。

## 3. 证据链条
1) Python 子进程报错：no credentials found: run 'gdrive auth login' to log in, or set GCLI_ACCESS_TOKEN；2) PowerShell ConvertFrom-Json 报错：Invalid JSON primitive: Created；3) 限流报错：Error 403 Quota exceeded (project_number:282635748054, quota_limit: defaultPerMinutePerProject = 12000, reason: RATE_LIMIT_EXCEEDED)；4) info --json 字段仅含 createdTime/id/mimeType/modifiedTime/name/owners/parents/permissions/size/webViewLink，无 md5Checksum。

## 4. 根因分析
1) 插件登录态由 Shell 侧的 gdrive 包装器注入，Python subprocess 直接执行底层二进制绕过了认证上下文；2) mutate mkdir 子命令未按 --json 输出 JSON；3) 插件使用共享 OAuth 项目配额，高峰期全局 per-minute 请求配额易触顶；4) CLI info 接口未投影 md5Checksum 字段。

## 5. 解决与规避措施
1) 改在 Shell 中直接调用裸 gdrive 命令（不经 Python subprocess 转发）；2) 先用 readonly ls 复用已有目录避免重复创建，对 mkdir/upload 用正则提取文件或目录 ID 而非直接 ConvertFrom-Json；3) 封装带退避重试的函数（如 12s/20s/30s/45s/60s），仅对 RATE_LIMIT_EXCEEDED/403 自动重试；4) 上传后严格核对远端与本地字节数一致，README 中如实将本地计算的哈希标为「本地 MD5」，不声称远端 MD5 已校验。

## 6. 验证结果与未决事项
3 支终版成片（8640496 / 13643282 / 51134199 字节）在退避重试后全部成功上传至 meme-workspace/MJ-Universe/episodes/ 下对应目录，远端字节数与本地 100% 一致，权限均为仅 owner 可见，README 回写与本地提交 a7d6cdb 完成。
