import contextlib
import io
import json
import pathlib
import tempfile
import unittest
from unittest.mock import Mock, patch

import download_douyin as d


class GalleryTests(unittest.TestCase):
    def setUp(self):
        self.item = {"images": [{"url_list": ["https://example.org/a"]},
                                {"url_list": ["https://example.org/b"]}],
                     "video": {"play_addr": {"uri": "placeholder"}, "duration": 0}}
        self.data = {"loaderData": {"video_(id)/page": {"videoInfoRes": {"item_list": [self.item]}}}}
        self.meta = d.parse_item_from_router_data(self.data, "7690848818997183994")

    def test_gallery_beats_placeholder(self):
        self.assertEqual(self.meta["type"], "note")
        self.assertEqual(self.meta["image_count"], 2)
        self.assertNotIn("video_uri", self.meta)
        del self.item["video"]
        self.assertEqual(d.parse_item_from_router_data(self.data, "123")["type"], "note")

    def test_empty_gallery(self):
        self.item.update(aweme_type=2, images=[])
        with self.assertRaises(d.DownloadError):
            d.parse_item_from_router_data(self.data, "123")

    def test_link_metadata(self):
        for path in ("note/7690848818997183994", "user/self?modal_id=7690848818997183994&showTab=record"):
            out = io.StringIO()
            with patch.object(d, "fetch_share_metadata", return_value=self.meta) as fetch, \
                    patch.object(d, "download_gallery") as save, contextlib.redirect_stdout(out):
                self.assertEqual(d.main(["https://www.douyin.com/" + path, "--metadata-only"]), 0)
                fetch.assert_called_once_with("7690848818997183994")
                save.assert_not_called()
                self.assertNotIn("https://example.org", out.getvalue())
                self.assertEqual(json.loads(out.getvalue())["metadata"]["image_count"], 2)

    def test_resume_in_order(self):
        http = Mock()
        http.open.side_effect = [io.BytesIO(b"RIFF0000WEBPdata"), io.BytesIO(b"<html>"),
                                 io.BytesIO(b"\xff\xd8\xffjpeg")]
        with tempfile.TemporaryDirectory() as tmp, patch.object(d, "build_direct_opener", return_value=http):
            root = pathlib.Path(tmp)
            with self.assertRaisesRegex(d.DownloadError, "002"):
                d.download_gallery(root, self.meta, False)
            result = d.download_gallery(root, self.meta, False)
            self.assertEqual([pathlib.Path(f["path"]).name for f in result["files"]], ["001.webp", "002.jpg"])
            self.assertEqual(d.download_gallery(root, self.meta, False)["status"], "skipped_exists")
            self.assertEqual(http.open.call_count, 3)
