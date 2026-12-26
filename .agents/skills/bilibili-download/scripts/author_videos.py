# /// script
# requires-python = ">=3.10"
# dependencies = ["bilibili-api-python==17.4.2", "httpx>=0.27,<1"]
# ///
"""从 B 站视频或 UID 查询作者、投稿、公开动态或合集，只输出 JSON。"""

import argparse
import asyncio
import json
import math
import random
import re
from datetime import datetime, timedelta, timezone

from bilibili_api import request_settings, user, video
from bilibili_api.exceptions import ApiException
from httpx import HTTPError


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


def timestamp(seconds):
    return datetime.fromtimestamp(int(seconds), timezone(timedelta(hours=8))).isoformat()


def entry(bvid, title, **fields):
    return dict(bvid=bvid, title=title, url=f"https://www.bilibili.com/video/{bvid}/", **fields)


def season_info(info, uid):
    """只读详情附带的合集，独立于投稿分页。"""
    season = info.get("ugc_season")
    if not season:
        return None
    entries = {}
    skipped = 0
    for section in season.get("sections") or []:
        for item in section.get("episodes") or []:
            arc = item.get("arc") or {}
            owner = arc.get("author") or arc.get("owner") or {}
            bv = item.get("bvid")
            if str(owner.get("mid")) != str(uid) or not bv or bv in entries:
                skipped += 1
                continue
            try:
                published = timestamp(arc["pubdate"])
            except (KeyError, TypeError, ValueError, OSError, OverflowError):
                skipped += 1
                continue
            entries[bv] = entry(
                bv,
                arc.get("title"),
                section=section.get("title"),
                published=published,
                duration_seconds=arc.get("duration"),
                views=(arc.get("stat") or {}).get("view"),
            )
    return {
        "id": season.get("id"),
        "title": season.get("title"),
        "reported_count": season.get("ep_count"),
        "skipped": skipped,
        "videos": sorted(entries.values(), key=lambda x: x["published"], reverse=True),
    }


async def recent_videos(uid, result):
    """仅保留第一页的同作者视频动态，不把动态时间当作投稿时间。"""
    data = await user.User(uid).get_dynamics_new()
    entries = {}
    for item in data["items"]:
        if item.get("type") != "DYNAMIC_TYPE_AV":
            continue
        modules = item["modules"]
        owner = modules["module_author"]
        if str(owner.get("mid")) != str(uid):
            continue
        major = modules["module_dynamic"].get("major") or {}
        archive = major.get("archive") or {}
        bv = archive.get("bvid")
        if not bv or bv in entries or not owner.get("pub_ts"):
            continue
        result.setdefault("author", owner.get("name"))
        display = (archive.get("stat") or {}).get("play")
        entries[bv] = entry(
            bv,
            archive.get("title"),
            shared_at=timestamp(owner["pub_ts"]),
            duration=archive.get("duration_text"),
            views_display=display,
            views=int(display) if str(display).isdecimal() else None,
        )
    result["feed"] = {
        "has_more": data.get("has_more"),
        "items_checked": len(data["items"]),
        "videos": sorted(entries.values(), key=lambda x: x["shared_at"], reverse=True),
    }
    if not entries:
        result["error"] = {"stage": "recent", "type": "NoVideoInFeedPage"}


def error_info(exc, stage):
    # 库的网络异常可能包含整个响应。仅用函数名定位步骤，不回显原始异常。
    frames = set()
    tb = exc.__traceback__
    while tb:
        frames.add(tb.tb_frame.f_code.co_name)
        tb = tb.tb_next
    step = stage
    if stage == "uploads":
        if "get_access_id" in frames:
            step = "space_initialization"
        elif "_prepare_request" in frames:
            step = "request_preparation"
        elif "_process_response" in frames:
            step = "uploads_response"
    status = getattr(exc, "status", None)
    if status is None:
        status = getattr(getattr(exc, "response", None), "status_code", None)
    code = getattr(exc, "code", None)
    error = {
        "stage": stage,
        "step": step,
        "type": type(exc).__name__,
        "http_status": status,
        "code": code,
    }
    if status in (401, 403, 412, 429) or code in (-101, -352, -412):
        error["stop_retry"] = True
        error["message"] = "请求被拒绝或受限，具体触发条件未知。请停止重试，勿据此判断投稿数量。"
    return error


async def lookup(source, args, result):
    result["scope"] = args.mode
    if isinstance(source, str):
        info = await video.Video(bvid=source).get_info()
        uid = int(info["owner"]["mid"])
        result["source"] = {"bvid": info["bvid"], "title": info["title"]}
        result["author"] = info["owner"]["name"]
    else:
        uid = source
    result.update(uid=uid, space=f"https://space.bilibili.com/{uid}/upload/video")
    if args.mode == "author":
        return
    if args.mode == "recent":
        await recent_videos(uid, result)
        return
    if args.mode == "season":
        season = result["season"] = season_info(info, uid)
        if season is None:
            result["error"] = {"stage": "season", "type": "SeasonNotIncluded"}
        elif not season["videos"]:
            result["error"] = {"stage": "season", "type": "NoVerifiedEpisode"}
        return

    try:
        data = await user.User(uid).get_videos(pn=args.page, ps=args.page_size)
    except (ApiException, HTTPError, OSError) as exc:
        result["error"] = error_info(exc, "uploads")
        # 只复用已取得的详情，受限后不再发请求。成功分页时避免附带整部合集。
        if isinstance(source, str):
            result["season"] = season_info(info, uid)
        return
    page = data["page"]
    items = data["list"]["vlist"]
    if any(int(item["mid"]) != uid for item in items):
        result["error"] = {"stage": "uploads", "type": "UIDMismatch"}
        return
    if items and "author" not in result:
        result["author"] = items[0]["author"]
    result.update(
        page=page["pn"],
        page_size=page["ps"],
        total=page["count"],
        videos=[
            entry(
                item["bvid"],
                item["title"],
                published=timestamp(item["created"]),
                duration=item.get("length"),
                views=item.get("play"),
            )
            for item in items
        ],
    )


async def run_queries(args):
    # 同一 BV 或 UID 的不同链接只查一次，保留输入顺序。
    sources = list(dict.fromkeys(args.sources))
    results = []
    for source in sources:
        if results:
            await asyncio.sleep(random.uniform(*args.delay))
        result = {}
        try:
            await lookup(source, args, result)
        except Exception as exc:  # noqa: BLE001 — CLI 边界统一脱敏，防止异常正文泄露。
            stage = "video" if "uid" not in result else args.mode
            result["error"] = error_info(exc, stage)
        if len(args.sources) == 1:
            return result, int("error" in result)
        results.append({"input": source, **result})
        if result.get("error", {}).get("stop_retry"):
            break
    return {
        "results": results,
        "skipped": sources[len(results) :],
    }, int(any("error" in item for item in results))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "sources", type=parse_source, nargs="+", help="一个或多个 BV 号、视频链接、UID 或空间链接"
    )
    parser.add_argument(
        "--delay",
        type=float,
        nargs=2,
        metavar=("MIN", "MAX"),
        default=(3, 6),
        help="批量查询之间随机等待的秒数范围，默认 3 到 6 秒",
    )
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument(
        "--author-only", dest="mode", action="store_const", const="author", help="仅从视频查作者"
    )
    modes.add_argument(
        "--season-only",
        dest="mode",
        action="store_const",
        const="season",
        help="只读 BV 详情内的同作者合集",
    )
    modes.add_argument(
        "--recent",
        dest="mode",
        action="store_const",
        const="recent",
        help="只看第一页公开动态中的视频",
    )
    parser.set_defaults(mode="uploads")
    parser.add_argument("--page", type=int, help="投稿页码，默认 1")
    parser.add_argument("--page-size", type=int, help="投稿每页条数，默认 10，最多 30")
    args = parser.parse_intermixed_args()
    low, high = args.delay
    if not (0 < low <= high and math.isfinite(high)):
        parser.error("等待秒数须为有限正数，且最小值不能超过最大值")
    if args.mode != "uploads" and (args.page is not None or args.page_size is not None):
        parser.error("仅投稿列表支持分页")
    if args.page is None:
        args.page = 1
    if args.page_size is None:
        args.page_size = 10
    if args.page < 1 or not 1 <= args.page_size <= 30:
        parser.error("页码应为正数，每页可查 1 到 30 条")
    if args.mode in ("author", "season") and any(isinstance(s, int) for s in args.sources):
        parser.error("查视频作者或合集需要 BV 号或视频链接")

    request_settings.set_timeout(15)
    request_settings.set_wbi_retry_times(1)
    result, status = asyncio.run(run_queries(args))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return status


if __name__ == "__main__":
    raise SystemExit(main())
