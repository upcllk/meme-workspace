# yt-dlp 下载抖音视频时携带 Edge Cookie 仍返回 HTTP 403

## 问题现象

使用 `yt-dlp 2026.10.21`（macOS）配合本机已登录的 Edge 浏览器 Cookie 读取抖音视频格式时，接口返回 `HTTP Error 403: Forbidden`，随后 `yt-dlp` 抛出 `Fresh cookies (not necessarily logged in) are needed` 并终止。

## 触发条件与影响范围

- 环境：macOS，`yt-dlp 2026.10.21_1`（带 `curl_cffi` impersonation 支持）。
- 输入 URL：`https://www.douyin.com/user/self?from_tab_name=main&modal_id=7708327490587165866&showSubTab=video&showTab=record`（经 `parse_douyin_url.py` 规范化为 `https://www.douyin.com/video/7708327490587165866`）。
- 影响范围：当前版本的 `yt-dlp` 内置 `DouyinIE` 提取器。

## 调查证据

1. `parse_douyin_url.py` 成功提取视频 ID `7708327490587165866` 与标准链接 `https://www.douyin.com/video/7708327490587165866`。
2. 清理代理环境变量后执行：
   ```bash
   yt-dlp --no-playlist --cookies-from-browser edge -F "https://www.douyin.com/video/7708327490587165866"
   ```
   成功提取 `2219 cookies from edge`，但请求 `https://www.douyin.com/aweme/v1/web/aweme/detail/?aweme_id=7708327490587165866` 返回 `HTTP Error 403: Forbidden`。
3. 追加 `--impersonate chrome` 重试，同样提取 `2219 cookies from edge`，仍然返回 `HTTP Error 403: Forbidden`。
4. 查看本机 `yt_dlp/extractor/tiktok.py` 中 `DouyinIE._real_extract` 源码：直接请求 `https://www.douyin.com/aweme/v1/web/aweme/detail/`，未附带动态签名/验证逻辑（源码中含 `# TODO: Run verification challenge code to generate signature cookies`）。

## 根因与证据边界

- **已证实**：不是 `parse_douyin_url.py` URL 解析失败，也不是 Edge Cookie 数据库锁定或读取失败，也不仅仅是 TLS 指纹差异（`--impersonate chrome` 仍 403）。
- **推断（未进一步探测接口内部校验）**：抖音 Web 详情接口对 `yt-dlp` 发起的无前端签名/校验请求返回 403，`yt-dlp` 将 `detail` 为空统一映射为 `Fresh cookies ... are needed` 错误文案。

## 处理与规避方式

- **已验证替代方案**：新增 `.agents/skills/douyin-download/scripts/download_douyin.py`，改为直连公开移动端分享页 `https://www.iesdouyin.com/share/video/<aweme_id>/` 解析 `window._ROUTER_DATA`，再通过 `https://aweme.snssdk.com/aweme/v1/play/?video_id=<uri>&ratio=1080p&line=0` 自动下载无水印 1080p MP4（零 Cookie、零登录、纯标准库）。
- 不绕过抖音反爬或签名校验，也不导出或保存浏览器 Cookie。
- 后续仍可关注 `yt-dlp` 上游对 `DouyinIE` 的修复版本。

## 验证结果

- `parse_douyin_url.py` 规范化：通过。
- `yt-dlp --cookies-from-browser edge`（默认及 `--impersonate chrome`）：均停在 `HTTP Error 403: Forbidden`，未能完成下载。
- `download_douyin.py` 实测下载同一条视频 `7708327490587165866`：**成功**（`play_1080p`，`1072×1920` H.264 30fps + AAC 44.1kHz，`11.97s`，`5,585,610` 字节，经 `ffprobe` 校验可读）。

## 遗留事项

- 仅覆盖单条公开视频；私密/受限视频或图文笔记仍不支持。
- 后续若 `iesdouyin.com` 分享页结构变更，需同步调整 `_ROUTER_DATA` 解析逻辑。
