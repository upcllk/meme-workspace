# B 站视频详情可查，UP 主投稿列表仍可能返回 HTTP 412

## 现象与证据

查询 [BV1xESczXEaj](https://www.bilibili.com/video/BV1xESczXEaj/) 时，视频详情接口和 `yt-dlp` 都返回了作者「洗澡很快的人」及 UID `9453271`。`yt-dlp --flat-playlist` 查询该 UID 的空间视频页时收到 HTTP 412。

用 [作者查询脚本](../../.agents/skills/bilibili-download/scripts/author_videos.py) 从原视频链接查询，第 1 页每页 10 条时返回 5 条投稿，总数为 5，所有条目的 `mid` 均与作者 UID 一致。另一次直接用 UID 请求第 2 页、每页 3 条时收到 HTTP 412。两次请求参数和时间不同，无法据此判断拒绝原因。

## 处理与验证

按 [技能说明](../../.agents/skills/bilibili-download/SKILL.md) 先查作者，再查投稿。默认先取一页，已覆盖总数就无需翻页。若投稿请求受限，保留已确认的作者和空间链接，停止重试并说明未能获取的范围。推荐区可能混有其他作者的作品。

实测 412 时脚本以退出码 1 返回 `error.stage=uploads`、`http_status=412` 和 UID，不输出空的投稿列表。正常翻页的参数和结果处理已用本地样例验证，在线第二页仍未验证成功。
