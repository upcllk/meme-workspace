#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Fully automated Douyin video and gallery downloader via public iesdouyin share page.

No cookies, no login, no third-party dependencies. Accepts share copy text,
v.douyin.com short links, modal_id URLs, iesdouyin/douyin URLs, or numeric IDs.
"""

from __future__ import annotations

import argparse
import datetime
import http.client
import json
import os
import pathlib
import re
import sys
import tempfile
import urllib.error
import urllib.request
from typing import Any

# Allow importing parse_douyin_url from the same directory.
_SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

import parse_douyin_url  # noqa: E402

MOBILE_USER_AGENT = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) "
    "Version/16.0 Mobile/15E148 Safari/604.1"
)

ROUTER_DATA_RE = re.compile(
    r"window\._ROUTER_DATA\s*=\s*(\{.*?\})\s*</script>",
    re.DOTALL,
)
INVALID_FILENAME_RE = re.compile(r'[\\/:*?"<>|\x00-\x1f]')
WHITESPACE_RE = re.compile(r"\s+")


class DownloadError(RuntimeError):
    """Raised when fetching share metadata or downloading media fails."""

    def __init__(self, stage: str, message: str):
        super().__init__(message)
        self.stage = stage
        self.message = message


def build_direct_opener() -> urllib.request.OpenerDirector:
    """Bypass environment proxies completely."""
    return urllib.request.build_opener(urllib.request.ProxyHandler({}))


def default_output_root() -> pathlib.Path:
    if os.name == "nt":
        profile = os.environ.get("USERPROFILE") or str(pathlib.Path.home())
        return pathlib.Path(profile) / "Videos" / "douyin"
    return pathlib.Path.home() / "Downloads" / "douyin"


def sanitize_filename(name: str, *, max_len: int = 80, fallback: str = "未命名") -> str:
    cleaned = WHITESPACE_RE.sub(" ", name or "").strip()
    cleaned = INVALID_FILENAME_RE.sub("_", cleaned)
    cleaned = cleaned.rstrip(". ")
    if not cleaned:
        return fallback
    if len(cleaned) > max_len:
        cleaned = cleaned[:max_len].rstrip(". ")
    return cleaned or fallback


def extract_router_data(html: str) -> dict[str, Any]:
    match = ROUTER_DATA_RE.search(html)
    if not match:
        raise DownloadError(
            "metadata",
            "分享页中未找到 window._ROUTER_DATA，可能页面结构变化或触发风控",
        )
    try:
        return json.loads(match.group(1))
    except json.JSONDecodeError as exc:
        raise DownloadError("metadata", f"解析 _ROUTER_DATA JSON 失败: {exc}") from exc


def parse_item_from_router_data(data: dict[str, Any], aweme_id: str) -> dict[str, Any]:
    loader = data.get("loaderData") or {}
    page = None
    for key in ("video_(id)/page", "note_(id)/page"):
        if key in loader and isinstance(loader[key], dict):
            page = loader[key]
            break
    if not page:
        # Fallback: locate any entry containing videoInfoRes.
        for value in loader.values():
            if isinstance(value, dict) and "videoInfoRes" in value:
                page = value
                break
    if not page:
        raise DownloadError("metadata", f"分享页缺少作品页面数据: {aweme_id}")

    item_list = (page.get("videoInfoRes") or {}).get("item_list") or []
    if not item_list:
        raise DownloadError(
            "metadata",
            f"分享页未返回作品详情 (aweme_id={aweme_id})，可能为私密、已删除或受限作品",
        )

    item = item_list[0]
    images = item.get("images") or []
    if not images and str(item.get("aweme_type")) == "2":
        raise DownloadError("metadata", "图文作品缺少图片列表")

    video = item.get("video") or {}
    play_addr = video.get("play_addr") or {}
    video_uri = play_addr.get("uri")
    url_list = play_addr.get("url_list") or []
    if not images and not video_uri and not url_list:
        raise DownloadError("metadata", f"作品缺少视频播放地址: {aweme_id}")

    create_time = item.get("create_time")
    if isinstance(create_time, (int, float)) and create_time > 0:
        date_str = datetime.datetime.fromtimestamp(create_time).strftime("%Y-%m-%d")
    else:
        date_str = "未知日期"

    author = (item.get("author") or {}).get("nickname") or "未知发布者"
    desc = (item.get("desc") or "").strip() or aweme_id

    meta = {
        "id": aweme_id,
        "type": "note" if images else "video",
        "title": desc,
        "author": str(author),
        "date": date_str,
        "create_time": create_time,
        "share_url": f"https://www.iesdouyin.com/share/video/{aweme_id}/",
    }
    if images:
        # 图集也有占位 play_addr，必须先处理图片。
        return {**meta, "image_count": len(images), "images": images}
    return {
        **meta,
        "video_uri": video_uri,
        "playwm_urls": list(url_list),
        "width": video.get("width"),
        "height": video.get("height"),
        "duration_ms": video.get("duration"),
    }


def build_candidate_urls(
    meta: dict[str, Any],
    *,
    quality: str = "1080p",
    watermark: bool = False,
) -> list[tuple[str, str]]:
    """Return ordered (label, url) candidates to try."""
    candidates: list[tuple[str, str]] = []
    video_uri = meta.get("video_uri")
    playwm_urls = meta.get("playwm_urls") or []

    if watermark:
        for i, u in enumerate(playwm_urls):
            candidates.append((f"playwm_{i}", u))
        return candidates

    if video_uri:
        ratios = ["1080p", "720p"] if quality == "1080p" else ["720p"]
        if quality == "default":
            ratios = ["720p"]
        for ratio in ratios:
            candidates.append(
                (
                    f"play_{ratio}",
                    f"https://aweme.snssdk.com/aweme/v1/play/?video_id={video_uri}&ratio={ratio}&line=0",
                )
            )
    for i, u in enumerate(playwm_urls):
        # Convert playwm -> play as an extra fallback if URI was missing.
        if "/playwm/" in u:
            candidates.append((f"play_fallback_{i}", u.replace("/playwm/", "/play/", 1)))
        candidates.append((f"playwm_fallback_{i}", u))
    return candidates


def fetch_share_metadata(
    aweme_id: str,
    *,
    opener: urllib.request.OpenerDirector | None = None,
    timeout: float = 20.0,
) -> dict[str, Any]:
    share_url = f"https://www.iesdouyin.com/share/video/{aweme_id}/"
    http = opener or build_direct_opener()
    req = urllib.request.Request(share_url, headers={"User-Agent": MOBILE_USER_AGENT})
    try:
        with http.open(req, timeout=timeout) as resp:
            html = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        raise DownloadError("metadata", f"请求分享页失败 (HTTP {exc.code}): {share_url}") from exc
    except urllib.error.URLError as exc:
        raise DownloadError("metadata", f"请求分享页网络失败: {exc.reason}") from exc

    router_data = extract_router_data(html)
    return parse_item_from_router_data(router_data, aweme_id)


def compute_output_path(root: pathlib.Path, meta: dict[str, Any]) -> pathlib.Path:
    author_dir = sanitize_filename(meta["author"], max_len=60, fallback="未知发布者")
    date_dir = sanitize_filename(meta["date"], max_len=20, fallback="未知日期")
    title_part = sanitize_filename(meta["title"], max_len=80, fallback=meta["id"])
    folder_name = f"{title_part} [{meta['id']}]"
    filename = f"{folder_name}.mp4"
    return root / author_dir / date_dir / folder_name / filename


def download_stream(
    candidates: list[tuple[str, str]],
    dest_path: pathlib.Path,
    *,
    opener: urllib.request.OpenerDirector | None = None,
    timeout: float = 60.0,
) -> tuple[str, int]:
    http = opener or build_direct_opener()
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    part_path = dest_path.with_suffix(dest_path.suffix + ".part")
    errors: list[str] = []

    for label, url in candidates:
        req = urllib.request.Request(url, headers={"User-Agent": MOBILE_USER_AGENT})
        try:
            with http.open(req, timeout=timeout) as resp:
                content_type = (resp.headers.get("Content-Type") or "").lower()
                if "text/html" in content_type or "application/json" in content_type:
                    errors.append(f"{label}: 非视频响应 ({content_type})")
                    continue
                total = 0
                with open(part_path, "wb") as fh:
                    while True:
                        chunk = resp.read(256 * 1024)
                        if not chunk:
                            break
                        fh.write(chunk)
                        total += len(chunk)
                if total == 0:
                    errors.append(f"{label}: 空响应")
                    part_path.unlink(missing_ok=True)
                    continue
                part_path.replace(dest_path)
                return label, total
        except (urllib.error.HTTPError, urllib.error.URLError, OSError) as exc:
            part_path.unlink(missing_ok=True)
            errors.append(f"{label}: {exc}")

    raise DownloadError("download", "所有候选播放地址均下载失败: " + " | ".join(errors))


def image_suffix(header: bytes) -> str:
    if header.startswith(b"\xff\xd8\xff"):
        return ".jpg"
    if header.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png"
    if header.startswith(b"RIFF") and header[8:12] == b"WEBP":
        return ".webp"
    if header.startswith((b"GIF87a", b"GIF89a")):
        return ".gif"
    if header[4:12] in (b"ftypavif", b"ftypavis"):
        return ".avif"
    return ""


def save_image(http, image: dict, base: pathlib.Path, overwrite: bool) -> dict:
    for file in sorted(base.parent.glob(base.name + ".*")):
        if file.is_file() and not overwrite:
            with file.open("rb") as stream:
                if image_suffix(stream.read(16)) == file.suffix:
                    return {"path": str(file), "status": "skipped_exists", "size_bytes": file.stat().st_size}

    urls = (image.get("url_list") or []) + (image.get("download_url_list") or [])
    reason = "缺少可用图片地址"
    for url in dict.fromkeys(urls):
        if not isinstance(url, str) or not url.startswith(("https://", "http://")):
            continue
        req = urllib.request.Request(url, headers={"User-Agent": MOBILE_USER_AGENT})
        try:
            with http.open(req, timeout=30) as response:
                content = response.read()
        except urllib.error.HTTPError as exc:
            reason = f"HTTP {exc.code}"
            if exc.code in (401, 403, 429):
                break
            continue
        except (OSError, http.client.HTTPException) as exc:
            reason = type(exc).__name__
            continue
        suffix = image_suffix(content[:16])
        if not suffix:
            reason = "响应为空或格式不是受支持的图片"
            continue
        target = base.with_suffix(suffix)
        out = tempfile.NamedTemporaryFile(dir=base.parent, delete=False)
        temp = pathlib.Path(out.name)
        try:
            with out:
                out.write(content)
            temp.replace(target)
        finally:
            temp.unlink(missing_ok=True)
        return {"path": str(target), "status": "downloaded", "size_bytes": len(content)}
    raise DownloadError("download", f"第 {base.name} 张图片下载失败，{reason}")


def download_gallery(root: pathlib.Path, meta: dict, overwrite: bool) -> dict:
    folder = compute_output_path(root, meta).parent
    folder.mkdir(parents=True, exist_ok=True)
    http = build_direct_opener()
    files = []
    for index, image in enumerate(meta["images"], 1):
        if not isinstance(image, dict):
            raise DownloadError("metadata", f"第 {index} 张图片数据异常")
        files.append(save_image(http, image, folder / f"{index:03d}", overwrite))
    changed = any(f["status"] == "downloaded" for f in files)
    return {"status": "downloaded" if changed else "skipped_exists",
            "path": str(folder), "files": files}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="全自动下载单条抖音视频或图集（通过公开 iesdouyin 分享页，无需 Cookie 或登录）。"
    )
    parser.add_argument("input", help="抖音分享口令、短链、网页链接或纯数字作品 ID")
    parser.add_argument(
        "--output-dir",
        type=pathlib.Path,
        default=None,
        help="保存根目录（默认：macOS/Linux ~/Downloads/douyin，Windows %%USERPROFILE%%\\Videos\\douyin）",
    )
    parser.add_argument(
        "--quality",
        choices=("1080p", "720p", "default"),
        default="1080p",
        help="首选清晰度（默认 1080p）",
    )
    parser.add_argument(
        "--watermark",
        action="store_true",
        help="显式使用分享页带水印地址",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="允许覆盖已存在的同名文件",
    )
    parser.add_argument(
        "--metadata-only",
        action="store_true",
        help="仅解析并输出元数据 JSON，不下载素材",
    )
    args = parser.parse_args(argv)

    try:
        parsed = parse_douyin_url.parse_input(args.input, resolve=True)
        meta = fetch_share_metadata(parsed["id"])
        root = args.output_dir if args.output_dir is not None else default_output_root()
        if meta["type"] == "note":
            # 不向终端输出临时签名地址。
            summary = {k: v for k, v in meta.items() if k != "images"}
            result = {"status": "ok"} if args.metadata_only else download_gallery(root, meta, args.overwrite)
            print(json.dumps({**result, "metadata": summary}, ensure_ascii=False, indent=2))
            return 0
        if args.metadata_only:
            print(json.dumps({"status": "ok", "metadata": meta}, ensure_ascii=False, indent=2))
            return 0

        dest_path = compute_output_path(root, meta)
        if dest_path.exists() and not args.overwrite:
            print(
                json.dumps(
                    {
                        "status": "skipped_exists",
                        "path": str(dest_path),
                        "size_bytes": dest_path.stat().st_size,
                        "metadata": meta,
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )
            return 0

        candidates = build_candidate_urls(meta, quality=args.quality, watermark=args.watermark)
        quality_used, size_bytes = download_stream(candidates, dest_path)
        print(
            json.dumps(
                {
                    "status": "downloaded",
                    "path": str(dest_path),
                    "size_bytes": size_bytes,
                    "quality_used": quality_used,
                    "metadata": meta,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0
    except OSError as exc:
        print(json.dumps({"status": "error", "stage": "io", "message": str(exc)}, ensure_ascii=False))
        return 1
    except parse_douyin_url.ParseError as exc:
        print(
            json.dumps(
                {"status": "error", "stage": exc.stage, "message": exc.message},
                ensure_ascii=False,
                indent=2,
            )
        )
        return 1
    except DownloadError as exc:
        print(
            json.dumps(
                {"status": "error", "stage": exc.stage, "message": exc.message},
                ensure_ascii=False,
                indent=2,
            )
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
