# B 站视频详情可查，UP 主投稿列表仍可能返回 HTTP 412

## 现象与证据

查询 [BV1xESczXEaj](https://www.bilibili.com/video/BV1xESczXEaj/) 时，视频详情接口和 `yt-dlp` 都返回了作者「洗澡很快的人」及 UID `9453271`。`yt-dlp --flat-playlist` 查询该 UID 的空间视频页时收到 HTTP 412。

用 [作者查询脚本](../../.agents/skills/bilibili-download/scripts/author_videos.py) 从原视频链接查询，第 1 页每页 10 条时返回 5 条投稿，总数为 5，所有条目的 `mid` 均与作者 UID 一致。另一次直接用 UID 请求第 2 页、每页 3 条时收到 HTTP 412。两次请求参数和时间不同，无法据此判断拒绝原因。

## 处理与验证

按 [技能说明](../../.agents/skills/bilibili-download/SKILL.md) 先查作者，再查投稿。默认先取一页，已覆盖总数就无需翻页。若投稿请求受限，保留已确认的作者和空间链接，停止重试并说明未能获取的范围。推荐区可能混有其他作者的作品。

实测 412 时脚本以退出码 1 返回 `error.stage=uploads`、`http_status=412` 和 UID，不输出空的投稿列表。正常翻页的参数和结果处理已用本地样例验证，在线第二页仍未验证成功。

## 同日复查与修正

在 `bilibili-api-python==17.4.2` 中，`get_videos` 先读取空间初始化信息，再准备请求并处理投稿响应。原脚本只记录 `uploads`，而且在确认作者后丢掉了视频详情自带的合集。新脚本将失败步骤细分为 `space_initialization`、`request_preparation`、`uploads_response`。无法判断时保留原阶段。诊断只检查函数名和错误码，不记录响应正文、请求参数或凭据。

2026 年 12 月 22 日用两个 BV 分别查第 1 页，每页 30 条。[皮皮派蒙](https://www.bilibili.com/video/BV1KRhf6bE9w/) 返回 30 条，接口总数 256。[梦绯世](https://www.bilibili.com/video/BV17Cy6z3EiZ/) 在投稿响应阶段返回 HTTP 412，程序保留了同作者合集的 6 条视频，退出码为 1。单凭同一页码、页大小下的不同结果，不能确认 IP、登录态、访问频率或账号因素。未确认服务端拦截条件。

- 投稿受限后停止请求，仅解析本次 BV 详情里已有的合集。UID 输入没有视频详情，受限时不自动改查其他接口。
- 只看系列时使用 `--season-only`。实测[米哈游音乐榜](https://www.bilibili.com/video/BV1E9kaz1EDU/) 取得 25 条。只看近期视频动态可独立使用 `--recent`。UID `695259875` 的第一页 12 条动态中有 9 条视频。另有账号的动态页返回空列表，而投稿列表有数据，因此空页不能证明零投稿。两种样本均不能代替完整投稿时间线。
- 本地执行 [离线测试](../../.agents/skills/bilibili-download/scripts/test_author_videos.py)，覆盖失败步骤、跨作者过滤、去重、空页、播放数缩写、分页及参数校验。测试命令如下。

```bash
uv run --with bilibili-api-python==17.4.2 --with httpx python .agents/skills/bilibili-download/scripts/test_author_videos.py
```

## 批量查询间隔

批量查作者时将多个来源传给一个进程。脚本在相邻两项之间随机等待 3 到 6 秒，可用 `--delay` 调整。间隔按来源计算，同一个 BV 的详情与投稿查询属于一项。单独多次启动命令不会共享计时。

离线测试确认 HTTP 412 或 429 会停止整批，保留已完成项和受限项的诊断信息，未查询的来源列入 `skipped`。随机等待用于降低连续请求的密度，尚无证据表明它能消除 412。
