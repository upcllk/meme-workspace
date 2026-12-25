#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Extract and normalize Douyin video URLs / share text for yt-dlp."""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Callable

URL_RE = re.compile(r"https?://[^\s<>\"'，。！？；：、（）【】《》]+")
PURE_ID_RE = re.compile(r"^\d{15,22}$")

DOUYIN_VIDEO_PATH_RE = re.compile(
    r"^/(?:share/)?video/(?P<id>\d{15,22})(?:/|$)"
)
DOUYIN_NOTE_PATH_RE = re.compile(
    r"^/(?:share/)?(?:note|slides)/(?P<id>\d{15,22})(?:/|$)"
)

ALLOWED_DIRECT_HOSTS = {
    "douyin.com",
    "www.douyin.com",
    "m.douyin.com",
    "iesdouyin.com",
    "www.iesdouyin.com",
}
SHORT_LINK_HOSTS = {"v.douyin.com"}

DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/130.0.0.0 Safari/537.36"
)


class ParseError(ValueError):
    """Raised when a Douyin input cannot be normalized cleanly."""

    def __init__(self, stage: str, message: str, *, raw_url: str | None = None):
        super().__init__(message)
        self.stage = stage
        self.message = message
        self.raw_url = raw_url


def _strip_trailing_punct(url: str) -> str:
    return url.rstrip(".,;:!?)])}'\"")


def _canonical_url(item_id: str, item_type: str) -> str:
    if item_type == "note":
        return f"https://www.douyin.com/note/{item_id}"
    return f"https://www.douyin.com/video/{item_id}"


def extract_id_from_url(url: str) -> tuple[str, str] | None:
    """Return (aweme_id, item_type) if the URL directly encodes a Douyin item."""
    parsed = urllib.parse.urlparse(url)
    host = (parsed.hostname or "").lower()
    if host not in ALLOWED_DIRECT_HOSTS:
        return None

    video_match = DOUYIN_VIDEO_PATH_RE.match(parsed.path)
    if video_match:
        return video_match.group("id"), "video"

    note_match = DOUYIN_NOTE_PATH_RE.match(parsed.path)
    if note_match:
        return note_match.group("id"), "note"

    qs = urllib.parse.parse_qs(parsed.query)
    for key in ("modal_id", "item_id", "aweme_id"):
        values = qs.get(key)
        if values and PURE_ID_RE.match(values[0]):
            return values[0], "video"

    return None


def is_short_link(url: str) -> bool:
    parsed = urllib.parse.urlparse(url)
    return (parsed.hostname or "").lower() in SHORT_LINK_HOSTS


def _build_direct_opener() -> urllib.request.OpenerDirector:
    """Build an opener that bypasses environment proxies and stops before body."""

    class _NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None

    return urllib.request.build_opener(
        urllib.request.ProxyHandler({}),
        _NoRedirect(),
    )


def resolve_short_link(
    url: str,
    *,
    timeout: float = 15.0,
    max_hops: int = 5,
    opener: urllib.request.OpenerDirector | None = None,
) -> str:
    """Follow HTTP redirects on a v.douyin.com link directly (no proxies, no cookies)."""
    current = url
    http = opener or _build_direct_opener()

    for _ in range(max_hops):
        if extract_id_from_url(current):
            return current

        req = urllib.request.Request(
            current,
            method="GET",
            headers={"User-Agent": DEFAULT_USER_AGENT},
        )
        location: str | None = None
        try:
            with http.open(req, timeout=timeout) as resp:
                final_url = resp.geturl()
                if final_url and final_url != current:
                    current = final_url
                    continue
                raise ParseError(
                    "resolve",
                    f"短链未发生跳转，可能已失效或被风控拦截: {current}",
                    raw_url=url,
                )
        except urllib.error.HTTPError as exc:
            if exc.code in (301, 302, 303, 307, 308):
                location = exc.headers.get("Location")
                if not location:
                    raise ParseError(
                        "resolve",
                        f"短链返回 HTTP {exc.code} 但缺少 Location 头: {current}",
                        raw_url=url,
                    ) from exc
                current = urllib.parse.urljoin(current, location)
                continue
            raise ParseError(
                "resolve",
                f"短链解析失败 (HTTP {exc.code}): {current}",
                raw_url=url,
            ) from exc
        except urllib.error.URLError as exc:
            raise ParseError(
                "resolve",
                f"短链网络请求失败: {exc.reason}",
                raw_url=url,
            ) from exc

    if extract_id_from_url(current):
        return current
    raise ParseError(
        "resolve",
        f"短链重定向超过 {max_hops} 次仍未得到视频 ID: {current}",
        raw_url=url,
    )


def parse_input(
    raw_input: str,
    *,
    resolve: bool = True,
    resolver: Callable[[str], str] | None = None,
) -> dict:
    """Parse a single Douyin input (share text, URL, or numeric ID)."""
    text = raw_input.strip()
    if not text:
        raise ParseError("input", "输入为空")

    if PURE_ID_RE.match(text):
        return {
            "id": text,
            "type": "video",
            "canonical_url": _canonical_url(text, "video"),
            "raw_url": None,
            "source": "id",
        }

    candidates = [_strip_trailing_punct(u) for u in URL_RE.findall(text)]
    if not candidates:
        raise ParseError("input", "未在输入中找到抖音链接或视频 ID")

    # Prefer direct Douyin links first, then short links.
    direct_urls = [u for u in candidates if extract_id_from_url(u)]
    if direct_urls:
        raw_url = direct_urls[0]
        item_id, item_type = extract_id_from_url(raw_url)  # type: ignore[misc]
        return {
            "id": item_id,
            "type": item_type,
            "canonical_url": _canonical_url(item_id, item_type),
            "raw_url": raw_url,
            "source": "url",
        }

    short_urls = [u for u in candidates if is_short_link(u)]
    if short_urls:
        raw_url = short_urls[0]
        if not resolve:
            raise ParseError(
                "resolve",
                "检测到 v.douyin.com 短链，当前设置了 --no-resolve，无法展开",
                raw_url=raw_url,
            )
        resolve_fn = resolver or resolve_short_link
        resolved = resolve_fn(raw_url)
        extracted = extract_id_from_url(resolved)
        if not extracted:
            raise ParseError(
                "resolve",
                f"短链跳转目标中未识别到视频 ID: {resolved}",
                raw_url=raw_url,
            )
        item_id, item_type = extracted
        return {
            "id": item_id,
            "type": item_type,
            "canonical_url": _canonical_url(item_id, item_type),
            "raw_url": raw_url,
            "resolved_url": resolved,
            "source": "short_link",
        }

    raise ParseError(
        "input",
        f"未识别为抖音链接: {candidates[0]}",
        raw_url=candidates[0],
    )


def _error_payload(raw_input: str, exc: ParseError) -> dict:
    payload: dict = {
        "input": raw_input,
        "error": {
            "stage": exc.stage,
            "message": exc.message,
        },
    }
    if exc.raw_url:
        payload["raw_url"] = exc.raw_url
    return payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="解析抖音分享口令、短链或网页链接，输出可供 yt-dlp 使用的标准视频 URL。"
    )
    parser.add_argument(
        "inputs",
        nargs="+",
        help="抖音分享口令、v.douyin.com 短链、网页链接或纯数字视频 ID",
    )
    parser.add_argument(
        "--no-resolve",
        action="store_true",
        help="仅做本地解析，不对短链发起重定向请求",
    )
    parser.add_argument(
        "--delay",
        nargs=2,
        type=float,
        metavar=("MIN", "MAX"),
        default=(1.5, 3.0),
        help="批量展开短链时相邻请求的随机等待秒数范围（默认: 1.5 3.0）",
    )
    args = parser.parse_args(argv)

    delay_min, delay_max = args.delay
    if delay_min < 0 or delay_max < delay_min:
        parser.error("--delay 需要满足 0 <= MIN <= MAX")

    single = len(args.inputs) == 1
    results: list[dict] = []
    seen_ids: set[str] = set()
    duplicates_skipped: list[str] = []
    had_error = False
    last_did_network = False

    for index, raw_input in enumerate(args.inputs):
        # Polite jitter only between consecutive short-link network resolutions.
        needs_resolve = (
            not args.no_resolve
            and any(is_short_link(_strip_trailing_punct(u)) for u in URL_RE.findall(raw_input))
            and not any(extract_id_from_url(_strip_trailing_punct(u)) for u in URL_RE.findall(raw_input))
        )
        if index > 0 and last_did_network and needs_resolve and delay_max > 0:
            time.sleep(random.uniform(delay_min, delay_max))

        try:
            item = parse_input(raw_input, resolve=not args.no_resolve)
            if item["source"] == "short_link":
                last_did_network = True
            item_id = item["id"]
            if not single and item_id in seen_ids:
                duplicates_skipped.append(item_id)
                continue
            seen_ids.add(item_id)
            if not single:
                item = {"input": raw_input, **item}
            results.append(item)
        except ParseError as exc:
            had_error = True
            if raw_input and any(is_short_link(_strip_trailing_punct(u)) for u in URL_RE.findall(raw_input)):
                last_did_network = True
            results.append(_error_payload(raw_input, exc))

    if single:
        print(json.dumps(results[0], ensure_ascii=False, indent=2))
    else:
        print(
            json.dumps(
                {
                    "results": results,
                    "duplicates_skipped": duplicates_skipped,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    return 1 if had_error else 0


if __name__ == "__main__":
    raise SystemExit(main())
