# /// script
# requires-python = ">=3.10"
# dependencies = ["bilibili-api-python==17.4.2", "httpx>=0.27,<1"]
# ///
"""从 B 站视频或 UID 查询 UP 主及一页公开投稿，只输出 JSON。"""

import argparse
import asyncio
import json
import re
from datetime import datetime, timedelta, timezone

from bilibili_api import request_settings, user, video


def parse_source(value):
    value = value.strip()
    bv = re.fullmatch(
        r"(?:https?://(?:www\.|m\.)?bilibili\.com/video/)?(BV[0-9A-Za-z]{10})/?(?:[?#].*)?", value
    )
    if bv:
        return bv[1]
    space = re.fullmatch(r"https?://space\.bilibili\.com/([1-9][0-9]*)(?:[/?#].*)?", value)
    if space:
        return int(space[1])
    if re.fullmatch(r"[1-9][0-9]*", value):
        return int(value)
    raise argparse.ArgumentTypeError("请输入 BV 号、视频链接、数字 UID 或空间链接")


def video_entry(item):
    bvid = item["bvid"]
    return {
        "bvid": bvid,
        "title": item["title"],
        "url": f"https://www.bilibili.com/video/{bvid}/",
        "published": datetime.fromtimestamp(
            item["created"], timezone(timedelta(hours=8))
        ).isoformat(),
        "duration": item.get("length"),
        "views": item.get("play"),
    }


async def lookup(args, result):
    if isinstance(args.source, str):
        info = await video.Video(bvid=args.source).get_info()
        uid = int(info["owner"]["mid"])
        result["source"] = {"bvid": info["bvid"], "title": info["title"]}
        result["author"] = info["owner"]["name"]
    else:
        uid = args.source
    result.update(uid=uid, space=f"https://space.bilibili.com/{uid}/upload/video")
    if args.author_only:
        return

    data = await user.User(uid).get_videos(pn=args.page, ps=args.page_size)
    page = data["page"]
    items = data["list"]["vlist"]
    if any(int(item["mid"]) != uid for item in items):
        result["error"] = {"stage": "uploads", "type": "UIDMismatch"}
        return
    if items and "author" not in result:
        result["author"] = items[0]["author"]
    result.update(
        page=page["pn"], page_size=page["ps"], total=page["count"],
        videos=[video_entry(item) for item in items],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=parse_source, help="BV 号、视频链接、UID 或空间链接")
    parser.add_argument("--author-only", action="store_true", help="仅从视频查作者")
    parser.add_argument("--page", type=int, default=1, help="页码，默认 1")
    parser.add_argument("--page-size", type=int, default=10, help="每页条数，默认 10，最多 30")
    args = parser.parse_args()
    if args.page < 1 or not 1 <= args.page_size <= 30:
        parser.error("页码应为正数，每页可查 1 到 30 条")
    if args.author_only and isinstance(args.source, int):
        parser.error("--author-only 需要 BV 号或视频链接")

    request_settings.set_timeout(15)
    request_settings.set_wbi_retry_times(1)
    result = {}
    try:
        asyncio.run(lookup(args, result))
    except Exception as exc:
        # 只报告阶段和错误码，避免把带凭据的请求或原始响应写入输出。
        result["error"] = {
            "stage": "uploads" if "uid" in result else "video",
            "type": type(exc).__name__,
            "http_status": getattr(exc, "status", None),
            "code": getattr(exc, "code", None),
        }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return int("error" in result)


if __name__ == "__main__":
    raise SystemExit(main())
