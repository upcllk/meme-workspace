---
name: bilibili-download
description: 根据 Bilibili/B 站 BV 号或视频链接查 UP 主，按 UID 或空间链接列出投稿，分析作者视频特点。也用于下载普通视频、番剧、电影、音频或字幕，以及整理项目素材。
---

# B 站作者查询与素材下载

## 查作者和投稿

用户给出单条视频问“这个 UP 主有什么特点”时，先查该视频的作者和投稿。只要求下载单条视频时，直接走下载流程。

从工作区根目录运行 [author_videos.py](scripts/author_videos.py)。`uv` 会在隔离环境中准备依赖。以下命令分别演示查作者并列出最新投稿、仅查作者、按 UID 翻页。

```bash
uv run --script .agents/skills/bilibili-download/scripts/author_videos.py 'https://www.bilibili.com/video/BV1xESczXEaj/'
uv run --script .agents/skills/bilibili-download/scripts/author_videos.py BV1xESczXEaj --author-only
uv run --script .agents/skills/bilibili-download/scripts/author_videos.py 9453271 --page 2 --page-size 3
```

- 脚本只查公开元数据，不读取浏览器登录态，不下载媒体。通过 `/x/web-interface/view` 的 `data.owner.mid` 和 `name` 确认作者，再由 `bilibili-api-python` 调用 `/x/space/wbi/arc/search` 读取 `data.list.vlist`。已有 UID 或空间链接时可直接查投稿。
- 默认按发布时间倒序取第 1 页 10 条。按需用 `--page` 和 `--page-size`（1–30）翻页，保持每页条数一致。结合 `total` 判断范围，跨页按 BV 号去重。只查到一页时说明取样范围。
- 命令失败时检查退出码和 JSON 的 `error.stage`。`video` 表示视频详情查询失败，`uploads` 表示已知 UID 但未能确认投稿列表。遇到 HTTP 412、业务码 -352 或登录限制时停止重试，保留已核实的作者及空间链接。不能据此断言没有投稿，也不能把相关推荐当成该作者的投稿列表。
- 分析风格时，结合原片和同 UID 的其他代表作。标题、简介能说明选题，镜头、节奏和声音要以实际查看的片段为据。注明哪些作品看过片段、哪些只查了资料，给出有代表性的链接或时间点。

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

单视频，先读取元数据并按上述规则确定 `$DEST`，再下载最高可用视频与音频并合并。普通视频的 Windows PowerShell 示例：

```powershell
yt-dlp --no-playlist --no-overwrites --windows-filenames -f 'bv*+ba/b' --merge-output-format mp4 --write-subs --sub-langs 'all,-danmaku' --convert-subs srt -P $DEST -o '%(title)s [%(id)s].%(ext)s' $URL
```

番剧或电影使用相同命令，但将输出模板改为 `'%(title)s [ep%(id)s].%(ext)s'`。仅当用户明确指定的浏览器里已有登录态时，才加入相应的 `--cookies-from-browser firefox` 或其他浏览器名；不要将 Cookie 写入文件。

下载完成后用 `ffprobe` 核对视频是否可读、编码、分辨率、时长和大小；有字幕时检查其与视频同级、文件非空且包含时间戳和正文。向用户提供视频及字幕的实际保存路径，并简要说明可用画质或失败原因。
