---
name: bilibili-download
description: 当用户提供 Bilibili/B 站普通视频、番剧或电影链接，并要求下载视频、音频或整理成项目素材时使用。
---

# B 站视频与音频下载

使用现有的 `yt-dlp` 下载，使用 `ffmpeg` 合并音视频或做用户明确要求的简单处理。不要为单次下载另造下载器。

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

1. 检查 `yt-dlp` 是否可用；需要合并或处理时检查 `ffmpeg`。用户未指定保存位置时，Windows 上以 `$env:USERPROFILE\Videos\bilibili` 为根目录；其他系统沿用 `~/Downloads`。下载前按下方规则确定目标目录，使用标题和视频编号命名，避免覆盖已有文件。用户指定的保存位置优先。
2. 默认按用户要求下载单个视频，不跟随合集或播放列表。用户要最高画质时，先查询该视频实际可用格式，再选择可访问的最高视频流和音频流并合并为 MP4；不要臆测分辨率。用户已指定画质、视频或音频时，不重复询问。
3. 只有在用户明确指出某个已登录浏览器可用时，才用 `--cookies-from-browser <browser>` 读取其本机登录态。不要索要或输出密码、验证码或 Cookie；不要导出、保存或提交 Cookie 文件。
4. 仅下载当前账号有权访问的内容。若登录态、会员权限或站点风控阻止访问，说明实际限制并停止；不绕过付费限制或反爬保护，不自动安装第三方下载脚本。普通网络中断可让 `yt-dlp` 按默认策略重试，重复失败后报告错误。
5. 下载独立音频时优先保留来源音频编码。若用户要从已下载视频另提音轨，先检查音频编码，再用 `ffmpeg -map 0:a:0 -vn -c:a copy` 无损复制；目标容器不兼容时才转码，并说明这一点。
6. 只在用户要求时做裁切、转码、抠像等处理，并保留原始下载。竖屏裁切默认保留原背景；白色背景若已烘焙进画面，无法无损恢复透明通道。先说明透明格式的兼容性和文件体积取舍。
7. 保存到项目时，检查目标项目的 `AGENTS.md` 和 Git 状态，遵循其素材目录和提交规则。当前 `meme-workspace` 根仓库不存放独立素材库；素材应进入对应项目或 Skill 目录。不要自动推送。

## 默认目录结构

- 普通 BV 视频：`根目录/发布者/发布日期/BV号/标题 [BV号].mp4`。从 `yt-dlp` 元数据取 `uploader`、`upload_date` 和 `id`；日期写成 `YYYY-MM-DD`，不要用下载日期代替。缺失字段应先从视频页面核对；仍无法确定时用明确的“未知发布者”或“未知日期”，不要猜测。
- 番剧和电影：`根目录/作品名/标题 [ep号].mp4`，只建作品名这一层。优先使用 `yt-dlp` 的 `series` 字段；缺失时从页面核对作品名。此类链接的 `id` 通常是 `ep` 号，不要求另查 BV 号，也不建立日期或编号子目录。
- 对目录名中的 Windows 禁用字符进行清理，保持原有中文名称；单视频使用 `--no-playlist --no-overwrites --windows-filenames`。若同名文件已存在，先核对，不覆盖。用户明确要求保存到项目时，以项目规则和用户指定位置为准。

## 常用命令

先探测元数据并确定 `$DEST`，再下载最高可用音视频并合并。必须强制直连并开启并发连接（PowerShell 压缩为单行）：

**普通视频直连高速下载**：
```powershell
$DEST = "$env:USERPROFILE\Videos\bilibili\<发布者>\<发布日期>\<BV号>"; $env:no_proxy="*"; $env:NO_PROXY="*"; yt-dlp -N 4 --no-playlist --no-overwrites --windows-filenames -f "bv*+ba/b" --merge-output-format mp4 -P $DEST -o "%(title)s [%(id)s].%(ext)s" "<视频URL>"
```

**番剧或电影直连高速下载**：
```powershell
$DEST = "$env:USERPROFILE\Videos\bilibili\<作品名>"; $env:no_proxy="*"; $env:NO_PROXY="*"; yt-dlp -N 4 --no-playlist --no-overwrites --windows-filenames -f "bv*+ba/b" --merge-output-format mp4 -P $DEST -o "%(title)s [ep%(id)s].%(ext)s" "<视频URL>"
```

仅当用户明确指定的浏览器里已有登录态时，才在命令中追加 `--cookies-from-browser firefox` 或对应浏览器名；不要将 Cookie 写入文件。

下载完成后用 `ffmpeg -i <输出文件>`（或 `ffprobe`）核对文件是否可读、编码、分辨率、时长和大小；向用户提供实际保存路径，并简要说明可用画质或失败原因。
