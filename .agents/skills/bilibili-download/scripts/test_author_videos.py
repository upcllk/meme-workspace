"""离线回归，模拟 B 站的成功、受限及不完整响应。"""

import contextlib
import io
import json
import sys
import unittest
from unittest.mock import AsyncMock, call, patch

import author_videos as cli
import httpx
from bilibili_api.exceptions import NetworkException

BV = "BV1xESczXEaj"
UID = 9453271


def episode(bv, ts, mid=UID):
    return {
        "bvid": bv,
        "arc": {"author": {"mid": mid}, "title": bv, "pubdate": ts, "stat": {"view": 123}},
    }


class AuthorVideosTest(unittest.TestCase):
    def setUp(self):
        video = patch.object(cli.video, "Video")
        user = patch.object(cli.user, "User")
        self.addCleanup(video.stop)
        self.addCleanup(user.stop)
        self.video = video.start().return_value
        self.user = user.start().return_value
        self.info = {
            "owner": {"mid": UID, "name": "示例作者"},
            "title": "示例视频",
            "bvid": BV,
            "ugc_season": {
                "ep_count": 4,
                "title": "合集",
                "sections": [
                    {"title": "第一组", "episodes": [episode(BV, 1), episode("other", 3, 404)]},
                    {"title": "第二组", "episodes": [episode("new", 2), episode(BV, 1)]},
                ],
            },
        }
        self.video.get_info = AsyncMock(return_value=self.info)
        self.user.get_videos = AsyncMock()
        self.user.get_dynamics_new = AsyncMock()

    def call(self, *args, status=0):
        with (
            patch.object(sys, "argv", ["script", *args]),
            contextlib.redirect_stdout(io.StringIO()) as out,
        ):
            self.assertEqual(cli.main(), status)
        return json.loads(out.getvalue())

    def test_blocked_uploads_preserve_season_without_another_request(self):
        def _process_response(**kwargs):
            raise NetworkException(412, "PRIVATE_RESPONSE")

        self.user.get_videos.side_effect = _process_response
        result = self.call(BV, status=1)
        self.assertTrue(result["error"]["stop_retry"])
        self.assertEqual(result["error"]["step"], "uploads_response")
        self.assertEqual(result["error"]["http_status"], 412)
        self.assertNotIn("PRIVATE_RESPONSE", json.dumps(result))
        self.assertEqual(result["uid"], UID)
        self.assertNotIn("videos", result)
        self.assertNotIn("total", result)
        self.assertEqual([x["bvid"] for x in result["season"]["videos"]], ["new", BV])
        self.assertEqual(result["season"]["skipped"], 2)
        self.user.get_videos.assert_awaited_once_with(pn=1, ps=10)
        self.video.get_info.assert_awaited_once()
        self.user.get_dynamics_new.assert_not_called()

    def test_uid_initialization_error_has_no_invented_data(self):
        def get_access_id(**kwargs):
            raise NetworkException(412, "PRIVATE_RESPONSE")

        self.user.get_videos.side_effect = get_access_id
        result = self.call(str(UID), status=1)
        self.assertEqual(result["error"]["step"], "space_initialization")
        self.assertNotIn("season", result)
        self.assertNotIn("videos", result)

    def test_season_and_author_do_not_call_uploads(self):
        result = self.call(BV, "--season-only")
        self.assertEqual(result["season"]["reported_count"], 4)
        self.assertEqual(result["season"]["videos"][0]["views"], 123)
        self.info.pop("ugc_season")
        result = self.call(BV, "--season-only", status=1)
        self.assertEqual(result["error"]["type"], "SeasonNotIncluded")
        result = self.call(f"https://www.bilibili.com/video/{BV}/?from=xyz", "--author-only")
        self.assertEqual(result["author"], "示例作者")
        self.user.get_videos.assert_not_called()

    def test_recent_excludes_forwards_and_handles_rounded_counts(self):
        def card(mid, kind, bv, ts, play):
            return {
                "type": kind,
                "modules": {
                    "module_author": {"mid": mid, "pub_ts": ts, "name": "示例作者"},
                    "module_dynamic": {"major": {"archive": {"bvid": bv, "stat": {"play": play}}}},
                },
            }

        self.user.get_dynamics_new.return_value = {
            "has_more": True,
            "items": [
                card(UID, "DYNAMIC_TYPE_AV", BV, 20, "1.2万"),
                card(UID, "DYNAMIC_TYPE_FORWARD", "forward", 22, "1"),
                card(99, "DYNAMIC_TYPE_AV", "other", 24, "100"),
                card(UID, "DYNAMIC_TYPE_AV", BV, 20, "1.2万"),
                card(UID, "DYNAMIC_TYPE_AV", "new", 21, "123"),
            ],
        }
        result = self.call(f"https://space.bilibili.com/{UID}/video", "--recent")
        self.assertNotIn("total", result)
        items = result["feed"]["videos"]
        self.assertEqual([r["views"] for r in items], [123, None])
        self.assertEqual(items[1]["views_display"], "1.2万")
        self.assertNotIn("published", items[0])
        self.user.get_videos.assert_not_called()

    def test_empty_feed_is_not_zero_uploads(self):
        self.user.get_dynamics_new.return_value = {"items": [], "has_more": False}
        result = self.call(str(UID), "--recent", status=1)
        self.assertEqual(result["error"]["type"], "NoVideoInFeedPage")
        self.assertNotIn("total", result)

    def test_batch_waits_only_between_distinct_queries(self):
        events = []

        async def uploads(**kwargs):
            events.append("query")
            return {"page": {"pn": 1, "ps": 10, "count": 0}, "list": {"vlist": []}}

        self.user.get_videos.side_effect = uploads
        with (
            patch.object(cli.random, "uniform", side_effect=[3.25, 5.75]) as draw,
            patch.object(cli.asyncio, "sleep", side_effect=events.append),
        ):
            result = self.call("11", "https://space.bilibili.com/11", "22", "33")
        self.assertEqual(events, ["query", 3.25, "query", 5.75, "query"])
        self.assertEqual(draw.call_args_list, [call(3, 6), call(3, 6)])
        self.assertEqual([r["input"] for r in result["results"]], [11, 22, 33])
        self.assertEqual(result["skipped"], [])

    def test_single_unchanged_and_custom_batch_range(self):
        with (
            patch.object(cli.random, "uniform", return_value=7.5) as draw,
            patch.object(cli.asyncio, "sleep") as sleep,
        ):
            single = self.call(BV, "--author-only")
            self.assertNotIn("results", single)
            sleep.assert_not_called()
            self.call(BV, "--author-only", "--delay", "7", "9", "BV1HYHN6rELx")
            draw.assert_called_once_with(7, 9)
            sleep.assert_awaited_once_with(7.5)

    def test_batch_keeps_success_and_stops_at_412(self):
        self.user.get_videos.side_effect = [
            {"page": {"pn": 1, "ps": 10, "count": 0}, "list": {"vlist": []}},
            NetworkException(412, "PRIVATE_RESPONSE"),
        ]
        with patch.object(cli.asyncio, "sleep") as sleep:
            output = self.call("11", BV, "33", "44", status=1)
        first, blocked = output["results"]
        self.assertEqual(first["uid"], 11)
        self.assertTrue(blocked["error"]["stop_retry"])
        self.assertEqual(len(blocked["season"]["videos"]), 2)
        self.assertEqual(output["skipped"], [33, 44])
        self.assertEqual(self.user.get_videos.await_count, 2)
        sleep.assert_awaited_once()

    def test_httpx_rate_limit_stops_before_next_video(self):
        self.video.get_info.side_effect = httpx.HTTPStatusError(
            "PRIVATE_RESPONSE",
            request=httpx.Request("GET", "https://example.org"),
            response=httpx.Response(429),
        )
        with patch.object(cli.asyncio, "sleep") as sleep:
            result = self.call(BV, "22", status=1)
        self.assertEqual(result["results"][0]["error"]["http_status"], 429)
        self.assertEqual(result["skipped"], [22])
        sleep.assert_not_called()
        self.user.get_videos.assert_not_called()

    def test_missing_season_does_not_block_other_sources(self):
        self.video.get_info.side_effect = [{**self.info, "ugc_season": None}, self.info]
        with patch.object(cli.asyncio, "sleep") as sleep:
            output = self.call("BV1HYHN6rELx", BV, "--season-only", status=1)
        self.assertEqual(output["results"][0]["error"]["type"], "SeasonNotIncluded")
        self.assertEqual(output["results"][1]["season"]["title"], "合集")
        sleep.assert_awaited_once()

    def test_real_page_shape_and_mismatched_author(self):
        item = {
            "mid": UID,
            "author": "示例作者",
            "bvid": BV,
            "title": "测试",
            "created": 10,
            "play": 200,
        }
        self.user.get_videos.return_value = {
            "page": {"pn": 2, "ps": 3, "count": 4},
            "list": {"vlist": [item]},
        }
        result = self.call(str(UID), "--page", "2", "--page-size", "3")
        self.user.get_videos.assert_awaited_once_with(pn=2, ps=3)
        self.assertEqual(result["videos"][0]["views"], 200)
        self.assertEqual(result["total"], 4)
        item["mid"] = 99
        result = self.call(BV, status=1)
        self.assertEqual(result["error"]["type"], "UIDMismatch")
        self.assertNotIn("videos", result)

    def test_invalid_options_do_not_query(self):
        for args in [
            (str(UID), "--season-only"),
            (BV, "--recent", "--page", "1"),
            (BV, "--author-only", "--season-only"),
            (BV, "--page-size", "0"),
            (BV, "11", "--season-only"),
            (BV, "11", "--delay", "0", "1"),
            (BV, "11", "--delay", "5", "3"),
            (BV, "11", "--delay", "nan", "6"),
            (BV, "11", "--delay", "3", "inf"),
        ]:
            with (
                self.subTest(args=args),
                contextlib.redirect_stderr(io.StringIO()),
                patch.object(sys, "argv", ["script", *args]),
                self.assertRaises(SystemExit),
            ):
                cli.main()
        self.video.get_info.assert_not_called()
        self.user.get_videos.assert_not_called()


if __name__ == "__main__":
    unittest.main()
