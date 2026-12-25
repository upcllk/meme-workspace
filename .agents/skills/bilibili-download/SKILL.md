---
name: bilibili-download
description: 批量或单独查询 Bilibili/B 站 BV 号或视频链接对应的 UP 主和合集，按 UID 或空间链接查投稿及近期视频动态，核对连续投稿表现。也用于下载普通视频、番剧、电影、音频或字幕，以及整理项目素材。
---

# B 站作者查询与素材下载

## 查作者和投稿

从工作区根目录运行 [author_videos.py](scripts/author_videos.py)。按目标选一条命令。已知 BV 时保留原 BV 输入，投稿受限时仍能利用详情中的合集。脚本只查公开元数据，不读取浏览器登录态。只要求下载单条视频时，直接走下载流程。

```bash
uv run --script .agents/skills/bilibili-download/scripts/author_videos.py 'https://www.bilibili.com/video/BV1xESczXEaj/'
uv run --script .agents/skills/bilibili-download/scripts/author_videos.py BV1xESczXEaj --author-only
uv run --script .agents/skills/bilibili-download/scripts/author_videos.py 9453271 --page 1 --page-size 10
uv run --script .agents/skills/bilibili-download/scripts/author_videos.py BV1HYHN6rELx --season-only
uv run --script .agents/skills/bilibili-download/scripts/author_videos.py 695259875 --recent
uv run --script .agents/skills/bilibili-download/scripts/author_videos.py BV1HYHN6rELx 695259875 --delay 4 8
```

- **批量查询** 同一模式下将多个来源传给同一条命令，避免并行启动脚本。按解析出的 BV 或 UID 去重，依次查询。相邻两项之间独立随机等待 3 到 6 秒，`--delay MIN MAX` 可指定正数秒数范围。单条查询、首项之前和末项之后不等待。另写搜索或翻页循环时也按此节奏串行查询。
- **批量结果** 单项输入保持原 JSON 格式。多项输入逐条读 `results`，`input` 为解析后的来源。某一项失败时退出码为 1，仍保留成功结果。遇到 `stop_retry` 立即结束整批，`skipped` 列出未查询的来源，不自动补查。
- **连续投稿** 用默认模式。按发布时间倒序取第 1 页 10 条。仅顶层 `videos` 和 `total` 来自投稿列表。按需用 `--page` 和 `--page-size`（1–30）翻页，保持每页条数一致，跨页按 BV 去重。保留低播放、跨题材和新投稿，说明日期范围和排除条件。
- **同一系列** 用 `--season-only`，只读取 BV 详情 `ugc_season`。检查 `season.reported_count`、`skipped` 和 `videos` 条数，按标题核对期号。合集可能经过筛选或跨栏目。不能把合集当成作者连续投稿。
- **近期视频动态** 用 `--recent`，只读第一页公开动态。查看 `feed.videos`，排除转发、其他 UID 和重复 BV。`shared_at` 是动态时间。`views_display` 含“万”等缩写时 `views` 为空，勿按零计算。空页只表示未取得样本。
- **失败处理** 检查退出码和 `error.stage`。若 `uploads` 失败，保留作者和空间链接，已有的 `season.videos` 可单独分析。`error.step` 区分空间页面初始化、请求准备和投稿响应。遇到 HTTP 412、业务码 -352、登录限制或 `stop_retry` 时停止重试，不换参数重发。说明缺失范围，不猜测具体拦截原因，不把相关推荐或动态补进投稿序列。
- 分析风格时，结合原片和同 UID 的其他代表作。标题、简介能说明选题，镜头、节奏和声音要以实际查看的片段为据。注明哪些作品看过片段、哪些只查了资料，给出有代表性的链接或时间点。

## 直连下载与代理规避规范

1. **必须优先直连**：
   - Windows 环境常有代理客户端（如 Clash/Mihomo）写入 WinINet 系统代理（如 `127.0.0.1:7897`）。`yt-dlp` 底层 Python 库默认会读取系统代理，导致 B 站 CDN 请求被转发至本地代理或海外节点，触发 B 站严格的防盗链与单流 QoS 限速（降至 100~200 KB/s）甚至断流重试。
   - **执行任何探测或下载前，必须在当前 PowerShell 会话中设置 `$env:no_proxy="*"; $env:NO_PROXY="*"`**，并清理 `HTTP_PROXY`、`HTTPS_PROXY`、`ALL_PROXY` 等变量，强制直连。
2. **多并发分片加速**：
   - B 站 CDN 服务端对单个未分片连接有限速策略，下载命令中**必须默认携带 `-N 4`（或 `-N 8`）并发分片连接**，以拉满物理网卡直连带宽。
3. **TUN 虚拟网卡环境说明**：
   - 当系统开启 TUN 时，只要不经过本地代理端口（如 7897）转发，TUN 的分流规则对大陆直连域名（`*.bilibili.com`、`*.bilivideo.com` 等）会默认判定为 DIRECT 从物理网卡出站。
   - 若需严格指定物理出口，可动态确认物理网卡 IPv4 地址后追加 `--source-address <物理网卡IPv4>`。

## 下载流程

使用现有的 `yt-dlp` 下载，使用 `ffmpeg` 合并音视频或做用户明确要求的简单处理。不要为单次下载另造下载器。

1. 检查 `yt-dlp` 是否可用；需要合并或处理时检查 `ffmpeg`。用户未指定保存位置时，Windows 上以 `$env:USERPROFILE\Videos\bilibili` 为根目录；其他系统沿用 `~/Downloads`。下载前按下方规则确定目标目录，使用标题和视频编号命名，避免覆盖已有文件。用户指定的保存位置优先。
2. 默认按用户要求下载单个视频，不跟随合集或播放列表。用户要最高画质时，先查询该视频实际可用格式，再选择可访问的最高视频流和音频流并合并为 MP4；不要臆测分辨率。用户已指定画质、视频或音频时，不重复询问。
3. 只有在用户明确指出某个已登录浏览器可用时，才用 `--cookies-from-browser <browser>` 读取其本机登录态。不要索要或输出密码、验证码或 Cookie；不要导出、保存或提交 Cookie 文件。
4. 仅下载当前账号有权访问的内容。若登录态、会员权限或站点风控阻止访问，说明实际限制并停止；不绕过付费限制或反爬保护，不自动安装第三方下载脚本。普通网络中断可让 `yt-dlp` 按默认策略重试，重复失败后报告错误。
5. 下载独立音频时优先保留来源音频编码。若用户要从已下载视频另提音轨，先检查音频编码，再用 `ffmpeg -map 0:a:0 -vn -c:a copy` 无损复制；目标容器不兼容时才转码，并说明这一点。
6. 只在用户要求时做裁切、转码、抠像等处理，并保留原始下载。竖屏裁切默认保留原背景；白色背景若已烘焙进画面，无法无损恢复透明通道。先说明透明格式的兼容性和文件体积取舍。
7. 保存到项目时，检查目标项目的 `AGENTS.md` 和 Git 状态，遵循其素材目录和提交规则。当前 `meme-workspace` 根仓库不存放独立素材库；素材应进入对应项目或 Skill 目录。不要自动推送。

## 默认目录结构

- 普通 BV 视频：`根目录/发布者/发布日期/标题 [BV号]/标题 [BV号].mp4`。视频所在文件夹使用当前视频的完整标题，末尾追加空格和 `[BV号]`，不再仅用 BV 号命名。从 `yt-dlp` 元数据取 `uploader`、`upload_date`、`title` 和 `id`；日期写成 `YYYY-MM-DD`，不要用下载日期代替。缺失字段应先从视频页面核对；仍无法确定时用明确的“未知发布者”或“未知日期”，不要猜测。
- 番剧和电影：`根目录/作品名/标题 [ep号].mp4`，只建作品名这一层。优先使用 `yt-dlp` 的 `series` 字段；缺失时从页面核对作品名。此类链接的 `id` 通常是 `ep` 号，不要求另查 BV 号，也不建立日期或编号子目录。
- 对目录名中的 Windows 禁用字符进行清理，保持原有中文名称；单视频使用 `--no-playlist --no-overwrites --windows-filenames`。若同名文件已存在，先核对，不覆盖。用户明确要求保存到项目时，以项目规则和用户指定位置为准。

## 同步下载字幕

- 下载视频时，默认将可获取的字幕（包括 AI 字幕）保存到视频的同级目录，使用相同的文件名主体和语言后缀。例如 `标题 [BV号].mp4` 对应 `标题 [BV号].ai-zh.srt`。仅下载音频时不默认附带字幕；用户只要字幕时使用 `--skip-download`。
- 使用 `--write-subs --sub-langs 'all,-danmaku' --convert-subs srt` 下载可用字幕并统一为 SRT，排除弹幕。B 站的 AI 中文字幕以 `ai-zh` 出现在普通字幕列表中，不能只依赖 `--write-auto-subs`；需要检查时用 `--list-subs` 列出实际可用语言。字幕转换需要 `ffmpeg`。
- 若提示字幕需要登录，沿用用户已明确指定的浏览器登录态；未指定时说明需要登录并询问浏览器。没有字幕或字幕权限不足时继续完成可访问的视频下载，并说明字幕未取得的实际原因；不将空字幕列表直接解释为视频没有 AI 字幕。

## 常用命令

先探测元数据并确定 `$DEST`，再下载最高可用音视频并合并。必须强制直连并开启并发连接（PowerShell 压缩为单行）：

**普通视频直连高速下载**：
```powershell
$DEST = "$env:USERPROFILE\Videos\bilibili\<发布者>\<发布日期>\<标题 [BV号]>"; $env:no_proxy="*"; $env:NO_PROXY="*"; yt-dlp -N 4 --no-playlist --no-overwrites --windows-filenames -f "bv*+ba/b" --merge-output-format mp4 --write-subs --sub-langs "all,-danmaku" --convert-subs srt -P $DEST -o "%(title)s [%(id)s].%(ext)s" "<视频URL>"
```

**番剧或电影直连高速下载**：
```powershell
$DEST = "$env:USERPROFILE\Videos\bilibili\<作品名>"; $env:no_proxy="*"; $env:NO_PROXY="*"; yt-dlp -N 4 --no-playlist --no-overwrites --windows-filenames -f "bv*+ba/b" --merge-output-format mp4 -P $DEST -o "%(title)s [ep%(id)s].%(ext)s" "<视频URL>"
```

仅当用户明确指定的浏览器里已有登录态时，才在命令中追加 `--cookies-from-browser firefox` 或对应浏览器名；不要将 Cookie 写入文件。

下载完成后用 `ffprobe`（或 `ffmpeg -i <输出文件>`）核对视频是否可读、编码、分辨率、时长和大小；有字幕时检查其与视频同级、文件非空且包含时间戳和正文。向用户提供视频及字幕的实际保存路径，并简要说明可用画质或失败原因。
