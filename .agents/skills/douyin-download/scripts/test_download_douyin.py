#!/usr/bin/env python3
"""Unit tests for download_douyin.py (no live network access)."""

from __future__ import annotations

import importlib.util
import json
import pathlib
import sys
import tempfile
import unittest

SCRIPT_PATH = pathlib.Path(__file__).with_name("download_douyin.py")
SPEC = importlib.util.spec_from_file_location("download_douyin", SCRIPT_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


SAMPLE_ROUTER_DATA = {
    "loaderData": {
        "video_(id)/page": {
            "videoInfoRes": {
                "item_list": [
                    {
                        "aweme_id": "7708327490587165866",
                        "desc": "#测试标题 / 运镜\n演示",
                        "author": {"nickname": "测试作者"},
                        "create_time": 1794734851,
                        "video": {
                            "play_addr": {
                                "uri": "v1e00fgi0000dbsnlv7og65qnlup23vg",
                                "url_list": [
                                    "https://aweme.snssdk.com/aweme/v1/playwm/?ratio=720p&video_id=v1e00fgi0000dbsnlv7og65qnlup23vg"
                                ],
                            },
                            "width": 1072,
                            "height": 1920,
                            "duration": 11967,
                        },
                    }
                ]
            }
        }
    }
}


class TestDownloadDouyin(unittest.TestCase):
    def test_extract_router_data(self) -> None:
        html = f"<html><script>window._ROUTER_DATA = {json.dumps(SAMPLE_ROUTER_DATA)}</script></html>"
        data = MODULE.extract_router_data(html)
        self.assertIn("loaderData", data)

    def test_parse_item_from_router_data(self) -> None:
        meta = MODULE.parse_item_from_router_data(SAMPLE_ROUTER_DATA, "7708327490587165866")
        self.assertEqual(meta["id"], "7708327490587165866")
        self.assertEqual(meta["author"], "测试作者")
        self.assertEqual(meta["video_uri"], "v1e00fgi0000dbsnlv7og65qnlup23vg")
        self.assertEqual(meta["width"], 1072)
        self.assertEqual(meta["height"], 1920)
        self.assertEqual(meta["date"], "2026-11-15")

    def test_build_candidate_urls_prefers_unwatermarked_1080p(self) -> None:
        meta = MODULE.parse_item_from_router_data(SAMPLE_ROUTER_DATA, "7708327490587165866")
        candidates = MODULE.build_candidate_urls(meta, quality="1080p", watermark=False)
        self.assertEqual(candidates[0][0], "play_1080p")
        self.assertIn("/aweme/v1/play/?video_id=v1e00fgi0000dbsnlv7og65qnlup23vg&ratio=1080p", candidates[0][1])
        self.assertEqual(candidates[1][0], "play_720p")

    def test_sanitize_filename_and_compute_path(self) -> None:
        meta = MODULE.parse_item_from_router_data(SAMPLE_ROUTER_DATA, "7708327490587165866")
        with tempfile.TemporaryDirectory() as tmp:
            path = MODULE.compute_output_path(pathlib.Path(tmp), meta)
            self.assertEqual(path.suffix, ".mp4")
            self.assertIn("[7708327490587165866]", path.name)
            self.assertNotIn("/", path.name)
            self.assertNotIn("\n", path.name)

    def test_empty_item_list_raises(self) -> None:
        empty = {"loaderData": {"video_(id)/page": {"videoInfoRes": {"item_list": []}}}}
        with self.assertRaises(MODULE.DownloadError) as ctx:
            MODULE.parse_item_from_router_data(empty, "123")
        self.assertEqual(ctx.exception.stage, "metadata")


if __name__ == "__main__":
    unittest.main()
