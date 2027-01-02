---
name: douyin-download
description: 解析抖音/Douyin 分享口令、v.douyin.com 短链、modal_id 参数链接、iesdouyin 分享页或作品 ID，自动识别视频和图文轮播，下载单条视频或按顺序保存图集。不用于绕过登录/验证码/反爬校验。
---

# 抖音视频与图集下载

## 推荐方案：全自动零 Cookie 下载

优先使用本 Skill 自带的 [download_douyin.py](scripts/download_douyin.py)（纯 Python 标准库、`uv run --script` 直接运行，**无需 Cookie、无需登录、无需第三方依赖**）。

原理：
1. 自动调用 [parse_douyin_url.py](scripts/parse_douyin_url.py) 将分享口令、`v.douyin.com` 短链、`modal_id` 链接、标准视频链接或纯数字 ID 规范化为 `aweme_id`。
2. 直连公开移动端分享页 `https://www.iesdouyin.com/share/video/<aweme_id>/`，读取页面内嵌的 `window._ROUTER_DATA` 元数据（作者、发布日期、文案、`video_uri`、分辨率、时长）。
3. 有图片列表时优先按图集处理，即使存在占位播放地址。仅视频优先通过 `https://aweme.snssdk.com/aweme/v1/play/?video_id=<uri>&ratio=1080p&line=0` 下载无水印 1080p MP4（失败依次回退 `720p` 及分享页地址）。

```bash
# 自动下载单条视频或图集（支持口令 / 短链 / modal_id / 网页链接 / 纯 ID）
uv run --script .agents/skills/douyin-download/scripts/download_douyin.py '<分享口令或链接>'

# 仅查看元数据，不下载
uv run --script .agents/skills/douyin-download/scripts/download_douyin.py '<分享口令或链接>' --metadata-only

# 指定输出根目录或画质（1080p / 720p / default）
uv run --script .agents/skills/douyin-download/scripts/download_douyin.py '<分享口令或链接>' --output-dir ~/Downloads/douyin --quality 1080p
```

默认保存路径（自动按作者和发布日期归档，已存在则跳过不覆盖，除非传 `--overwrite`）：
- macOS / Linux：`~/Downloads/douyin/<作者昵称>/<发布日期>/<标题 [视频ID]>/<标题 [视频ID]>.mp4`
- Windows：`%USERPROFILE%\Videos\douyin\<作者昵称>\<发布日期>\<标题 [视频ID]>\<标题 [视频ID]>.mp4`

需要提取独立音轨时，下载后用 `ffmpeg -i <输入> -map 0:a:0 -vn -c:a copy <输出>` 无损复制。

## 图文轮播

直接传入原链接，保留完整查询参数并用引号包裹。支持观看历史、搜索页的 `modal_id` 和 `/note/<id>`。离线解析只能根据链接推测类型，最终以下载器读取的分享页为准。

```bash
python3 .agents/skills/douyin-download/scripts/download_douyin.py 'https://www.douyin.com/user/self?from_tab_name=main&modal_id=7690848818997183994&showTab=record'
```

- 用 `--metadata-only` 查看 `metadata.type` 和图集的 `image_count`。图集按原顺序在作品目录保存为 `001.webp`、`002.webp` 等，扩展名取自实际图片格式。视频画质和水印选项仅适用于视频。
- 核对 `files` 数量、文件大小和可读性。出现缺图时报告序号，已下载文件保留，重新运行默认跳过已保存图片。遇到访问限制立即停止。
- 拿图集做角色参考时逐张查看图片，优先用单张大图核对细节。图集无需转成 MP4 或使用视频提取器。以下 yt-dlp 和 ffprobe 流程仅适用于视频。

## 仅解析链接（不下载）

从工作区根目录运行 [parse_douyin_url.py](scripts/parse_douyin_url.py)。支持直接粘贴整段抖音分享口令、短链、网页链接或纯数字 ID。脚本只做本地正则提取和短链重定向解析（直连、不读取代理环境变量、不读取 Cookie）。

```bash
uv run --script .agents/skills/douyin-download/scripts/parse_douyin_url.py '7.12 复制打开抖音，看看【示例】 https://v.douyin.com/xxxx/ ...'
uv run --script .agents/skills/douyin-download/scripts/parse_douyin_url.py 'https://www.douyin.com/jingxuan?modal_id=7412345678901234567'
uv run --script .agents/skills/douyin-download/scripts/parse_douyin_url.py 'https://www.iesdouyin.com/share/video/7412345678901234567/'
uv run --script .agents/skills/douyin-download/scripts/parse_douyin_url.py 7412345678901234567
uv run --script .agents/skills/douyin-download/scripts/parse_douyin_url.py '<链接1>' '<链接2>' --delay 2 4
```

- **离线解析**：仅提取已知长链/ID 而不想发任何网络请求时，加 `--no-resolve`。
- **结果字段**：单项输入返回单个 JSON 对象；多项输入返回 `{ "results": [...], "duplicates_skipped": [...] }`。
  - `type: "video"`：可交给 `download_douyin.py` 或 `yt-dlp`。
  - `type: "note"` 表示图文链接，直接交给 `download_douyin.py`。
  - 遇到短链重定向失败、验证码页或风控拦截时，脚本会记录 `error` 并退出码为 1，不自动重试或绕过。

## 备选方案：`yt-dlp` 与已知限制

`yt-dlp` 内置了 `Douyin` 提取器，但有两处限制：

1. **只匹配标准网页视频 URL**：仅接受 `https://www.douyin.com/video/<aweme_id>`，不直接识别 App 分享口令、`v.douyin.com` 短链、`iesdouyin.com/share/video/<id>`、`modal_id=<id>` 参数链接和纯数字 ID。
2. **已知实测 403 问题**：`yt-dlp 2026.10.21` 请求 `https://www.douyin.com/aweme/v1/web/aweme/detail/` 时未附带前端签名校验，即使成功读取本机 Edge Cookie（以及开启 `--impersonate chrome`），仍可能返回 `HTTP Error 403: Forbidden`（并统一报错 `Fresh cookies (not necessarily logged in) are needed`）。详见 `docs/issues/2026-12-25-yt-dlp-douyin-edge-cookies-403.md`。

因此常规下载优先走 `download_douyin.py`；仅在需要对比或排查时再尝试 `yt-dlp`。

## 直连下载与代理规避规范

1. **优先直连**：抖音 CDN 与接口在走本地代理/海外节点时更容易触发风控、限速或断流。执行解析和下载前，清理 `HTTP_PROXY`/`HTTPS_PROXY`/`ALL_PROXY` 并设置 `NO_PROXY="*"`（`no_proxy="*"`）。
2. **Cookie 使用原则**：
   - 先尝试不带 Cookie 调用 `yt-dlp`。
   - 仅当报错提示需要 Fresh cookies，且**用户明确指定某个本机浏览器**时，才追加 `--cookies-from-browser <browser>`（如 `firefox`、`chrome`、`edge`、`safari`）。
   - **已知实测限制**：`yt-dlp 2026.10.21` 即使成功读取本机 Edge Cookie（以及开启 `--impersonate chrome`），请求 `/aweme/v1/web/aweme/detail/` 仍可能返回 `HTTP Error 403: Forbidden`（随后统一提示 `Fresh cookies are needed`）。遇到该情况说明当前 `yt-dlp` 的 `DouyinIE` 未通过抖音接口校验，不要反复重试或尝试绕过反爬，直接如实报告失败阶段与报错；详见工作区 `docs/issues/2026-12-25-yt-dlp-douyin-edge-cookies-403.md`。
   - 不要索要、打印、导出、保存或提交 Cookie 文件、密码或验证码。
3. **风控与合规边界**：
   - 遇到验证码、登录墙、私密作品、区域限制或反爬拦截时，如实说明并停止。
   - 不绕过付费/私密权限，不自动求解验证码，不自动安装来源不明的第三方下载/签名脚本。

## 下载流程

使用现有的 `yt-dlp` 下载，使用 `ffmpeg` 合并音视频或无损提取音轨。不要为单次下载另造下载器。

1. 检查 `yt-dlp`、`ffmpeg`、`ffprobe` 是否可用。用户未指定保存位置时：
   - macOS / Linux 默认使用 `~/Downloads/douyin`
   - Windows 默认使用 `$env:USERPROFILE\Videos\douyin`
   - 保存到项目时，先检查目标项目的 `AGENTS.md` 和 Git 状态，遵循其素材目录规则；`meme-workspace` 根仓库不存放独立素材库。
2. 先用 `parse_douyin_url.py` 得到 `canonical_url`（`https://www.douyin.com/video/<aweme_id>`）。
3. 下载前可先用 `yt-dlp --no-playlist -F "<canonical_url>"` 查看实际可用格式（注意区分是否有水印格式、编码和分辨率），默认选择最高可用音视频并合并为 MP4。
4. 默认只下载单条视频，不跟随合集/用户主页播放列表（`--no-playlist --no-overwrites --windows-filenames`）。
5. 抖音 `yt-dlp` 元数据差异：
   - `channel` 通常是作者昵称（推荐用于目录名）。
   - `uploader` 有时是抖音号/内部 ID（如 `6897520xka`），可作为 `channel` 缺失时的回退。
   - `title` 可能包含换行、话题 `#tag` 和 emoji，使用 `--windows-filenames` 并结合目录模板清理非法字符。
6. 独立音频提取：优先保留来源音频编码。若已下载视频，先检查音轨编码，再用 `ffmpeg -i <输入> -map 0:a:0 -vn -c:a copy <输出>` 无损提取；容器不兼容时才转码并说明。

## 默认目录结构

- 普通抖音视频：`根目录/<作者昵称>/<发布日期>/<标题 [视频ID]>/<标题 [视频ID]>.mp4`
  - 目录名优先取 `channel`（缺失回退 `uploader`，再缺失用“未知发布者”）。
  - 发布日期取 `upload_date` 并格式化为 `YYYY-MM-DD`（缺失用“未知日期”）。
  - 避免覆盖已有文件；同名文件已存在时先核对。

## 常用命令

**macOS / Linux（bash/zsh）**：

```bash
# 1. 先解析短链或口令拿到 canonical_url
URL=$(uv run --script .agents/skills/douyin-download/scripts/parse_douyin_url.py '<分享口令或链接>' | python3 -c 'import json,sys; print(json.load(sys.stdin)["canonical_url"])')

# 2. 直连探测可用画质（需要时加 --cookies-from-browser <browser>）
env -u HTTP_PROXY -u HTTPS_PROXY -u ALL_PROXY -u http_proxy -u https_proxy -u all_proxy NO_PROXY="*" no_proxy="*" \
  yt-dlp --no-playlist -F "$URL"

# 3. 下载最高画质单条视频
DEST="$HOME/Downloads/douyin"
env -u HTTP_PROXY -u HTTPS_PROXY -u ALL_PROXY -u http_proxy -u https_proxy -u all_proxy NO_PROXY="*" no_proxy="*" \
  yt-dlp --no-playlist --no-overwrites --windows-filenames \
  -f "bv*+ba/b" --merge-output-format mp4 \
  -P "$DEST" \
  -o "%(channel,uploader|未知发布者)s/%(upload_date>%Y-%m-%d|未知日期)s/%(title).80s [%(id)s]/%(title).80s [%(id)s].%(ext)s" \
  "$URL"
```

**Windows（PowerShell）**：

```powershell
$env:no_proxy="*"; $env:NO_PROXY="*"; Remove-Item Env:HTTP_PROXY,Env:HTTPS_PROXY,Env:ALL_PROXY -ErrorAction SilentlyContinue
$DEST = "$env:USERPROFILE\Videos\douyin"
yt-dlp --no-playlist --no-overwrites --windows-filenames -f "bv*+ba/b" --merge-output-format mp4 -P $DEST -o "%(channel,uploader|未知发布者)s/%(upload_date>%Y-%m-%d|未知日期)s/%(title).80s [%(id)s]/%(title).80s [%(id)s].%(ext)s" "<canonical_url>"
```

仅在用户明确指定本机已访问过抖音的浏览器时追加 `--cookies-from-browser <browser>`（如 `firefox`、`chrome`、`edge`、`safari`）。若提示浏览器 Cookie 数据库被占用，可提示用户关闭对应浏览器或改用其他已指定浏览器。

## 下载后核验

下载完成后用 `ffprobe` 核对文件是否可读、视频/音频编码、分辨率、时长和大小，并向用户报告实际保存路径与可用画质。若遇到失败，明确说明失败阶段（短链解析 / 元数据提取 / Cookie 缺失 / 媒体下载）和实际报错，不猜测原因。
