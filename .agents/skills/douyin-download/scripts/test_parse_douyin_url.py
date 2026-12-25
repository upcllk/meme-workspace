#!/usr/bin/env python3
"""Unit tests for parse_douyin_url.py (no live network access)."""

from __future__ import annotations

import importlib.util
import io
import json
import pathlib
import sys
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

SCRIPT_PATH = pathlib.Path(__file__).with_name("parse_douyin_url.py")
SPEC = importlib.util.spec_from_file_location("parse_douyin_url", SCRIPT_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


class TestParseDouyinUrl(unittest.TestCase):
    def test_pure_id(self) -> None:
        item = MODULE.parse_input("7412345678901234567")
        self.assertEqual(item["id"], "7412345678901234567")
        self.assertEqual(item["type"], "video")
        self.assertEqual(
            item["canonical_url"],
            "https://www.douyin.com/video/7412345678901234567",
        )
        self.assertEqual(item["source"], "id")

    def test_standard_video_url(self) -> None:
        item = MODULE.parse_input(
            "https://www.douyin.com/video/7412345678901234567?previous_page=web_code_link"
        )
        self.assertEqual(item["id"], "7412345678901234567")
        self.assertEqual(item["type"], "video")
        self.assertEqual(item["source"], "url")

    def test_modal_id_url(self) -> None:
        item = MODULE.parse_input(
            "https://www.douyin.com/jingxuan?modal_id=7412345678901234567"
        )
        self.assertEqual(item["id"], "7412345678901234567")
        self.assertEqual(item["type"], "video")
        self.assertEqual(
            item["canonical_url"],
            "https://www.douyin.com/video/7412345678901234567",
        )

    def test_iesdouyin_share_url(self) -> None:
        item = MODULE.parse_input(
            "https://www.iesdouyin.com/share/video/7412345678901234567/?region=CN"
        )
        self.assertEqual(item["id"], "7412345678901234567")
        self.assertEqual(item["type"], "video")

    def test_note_url_flagged(self) -> None:
        item = MODULE.parse_input("https://www.douyin.com/note/7412345678901234567")
        self.assertEqual(item["id"], "7412345678901234567")
        self.assertEqual(item["type"], "note")
        self.assertEqual(
            item["canonical_url"],
            "https://www.douyin.com/note/7412345678901234567",
        )

    def test_share_copy_with_short_link(self) -> None:
        text = "7.12 复制打开抖音，看看【测试作品】 https://v.douyin.com/iAbCdEf/ 复制此链接"
        item = MODULE.parse_input(
            text,
            resolve=True,
            resolver=lambda _: "https://www.iesdouyin.com/share/video/7412345678901234567/",
        )
        self.assertEqual(item["id"], "7412345678901234567")
        self.assertEqual(item["source"], "short_link")
        self.assertEqual(item["raw_url"], "https://v.douyin.com/iAbCdEf/")

    def test_short_link_no_resolve_errors(self) -> None:
        with self.assertRaises(MODULE.ParseError) as ctx:
            MODULE.parse_input("https://v.douyin.com/iAbCdEf/", resolve=False)
        self.assertEqual(ctx.exception.stage, "resolve")

    def test_non_douyin_url_errors(self) -> None:
        with self.assertRaises(MODULE.ParseError) as ctx:
            MODULE.parse_input("https://www.bilibili.com/video/BV1xESczXEaj/")
        self.assertEqual(ctx.exception.stage, "input")

    def test_batch_dedup_cli(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = MODULE.main(
                [
                    "https://www.douyin.com/video/7412345678901234567",
                    "7412345678901234567",
                    "https://www.douyin.com/video/7499999999999999999",
                ]
            )
        self.assertEqual(code, 0)
        data = json.loads(buf.getvalue())
        self.assertEqual(len(data["results"]), 2)
        self.assertEqual(data["duplicates_skipped"], ["7412345678901234567"])

    def test_resolve_short_link_follows_302(self) -> None:
        import urllib.error

        class FakeOpener:
            def __init__(self) -> None:
                self.calls = 0

            def open(self, req, timeout=15.0):
                self.calls += 1
                raise urllib.error.HTTPError(
                    req.full_url,
                    302,
                    "Found",
                    {"Location": "https://www.iesdouyin.com/share/video/7412345678901234567/"},
                    None,
                )

        resolved = MODULE.resolve_short_link(
            "https://v.douyin.com/iAbCdEf/",
            opener=FakeOpener(),
        )
        self.assertEqual(
            resolved,
            "https://www.iesdouyin.com/share/video/7412345678901234567/",
        )

    def test_batch_partial_error_exit_code_1(self) -> None:
        buf = io.StringIO()
        with patch.object(MODULE.time, "sleep") as sleep_mock, redirect_stdout(buf):
            code = MODULE.main(
                [
                    "7412345678901234567",
                    "https://example.com/not-douyin",
                ]
            )
        sleep_mock.assert_not_called()
        self.assertEqual(code, 1)
        data = json.loads(buf.getvalue())
        self.assertEqual(len(data["results"]), 2)
        self.assertIn("error", data["results"][1])


if __name__ == "__main__":
    unittest.main()
