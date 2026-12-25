# Windows 上可灵素材上传与命令提交

## 现象与证据

2026-10-31，使用官方 Kling CLI 0.2.3，提交三张参考图与一段舞蹈视频。

- 直接把多个本地文件交给生成命令自动上传时，一张图片返回 HTTP 400，正文为 `Kling MCP is handling too many requests right now. Please slow down and retry shortly.`；其他图片部分上传成功，未取得生成编号。
- 改为逐个执行官方 `file_upload` 后，四个素材均返回成功。是否因并发触发限流尚未通过对照证明；逐个上传是本次验证成功的规避方式，不保证消除服务端限流。
- 在 PowerShell 中通过 npm 的 `kling.cmd` 传递上传所得 URL，出现 `'pkey' is not recognized` 与 `'cacheKey' is not recognized`，且未返回生成编号。URL 中的 `&` 被命令解释器当作分隔符处理。

## 处理与验证

用户确认后，使用同一官方 npm 安装提供的 `kling.ps1` 入口，继续以 PowerShell 参数传递原 URL；不手动拼接 HTTP 请求，不修改生成参数。

同样的三个图片 URL、一个视频 URL及已确认提示词成功提交到 `kling-video-v3_0_omni`，返回真实生成编号、`QUEUING` 状态及 `creditsConsumed=72`，随后查询转为 `RUNNING`。参数为 720p、8 秒、9:16、1 条、关闭新音频和原声、请求关闭多镜头。

任务随后返回 `COMPLETED` 和一个视频资源，用时约 267 秒。此证据验证提交与生成链路恢复，不代表视频内容质量已通过验收。素材 URL、授权信息和生成资源不存入仓库。

## 操作边界

先确认素材和参数，再上传与生成。报错后遵循可灵 Skill 的确认要求，不自动重投付费任务；上传成功不等同于生成成功，应以生成编号与后续任务状态确认。
