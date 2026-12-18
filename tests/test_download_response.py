import sys
import unittest
from types import ModuleType
from unittest.mock import Mock, patch


fake_yt_dlp = ModuleType("yt_dlp")
fake_yt_dlp.YoutubeDL = Mock()
with patch.dict(sys.modules, {"yt_dlp": fake_yt_dlp}):
    from services.downloader import build_download_response, build_info_response


class BuildInfoResponseTests(unittest.TestCase):
    def test_includes_frontend_metadata_and_downloadable_format_status(self):
        response = build_info_response(
            {
                "title": "Video",
                "view_count": 1234,
                "upload_date": "20261218",
                "formats": [
                    {
                        "format_id": "18",
                        "url": "https://cdn.example/video.mp4",
                        "vcodec": "avc1",
                        "acodec": "mp4a",
                    },
                    {
                        "format_id": "137",
                        "url": "https://cdn.example/video-only.mp4",
                        "vcodec": "avc1",
                        "acodec": "none",
                    },
                    {
                        "format_id": "22",
                        "vcodec": "avc1",
                        "acodec": "mp4a",
                    },
                ],
            }
        )

        self.assertEqual(response["view_count"], 1234)
        self.assertEqual(response["upload_date"], "20261218")
        self.assertEqual(
            [format_info["downloadable"] for format_info in response["formats"]],
            [True, False, False],
        )


class BuildDownloadResponseTests(unittest.TestCase):
    def test_returns_url_for_the_requested_muxed_format(self):
        info = {
            "url": "https://cdn.example/default.mp4",
            "formats": [
                {
                    "format_id": "18",
                    "url": "https://cdn.example/selected.mp4",
                    "vcodec": "avc1",
                    "acodec": "mp4a",
                },
                {
                    "format_id": "22",
                    "url": "https://cdn.example/other.mp4",
                    "vcodec": "avc1",
                    "acodec": "mp4a",
                },
            ],
        }

        result = build_download_response(info, "18")

        self.assertTrue(result["success"])
        self.assertEqual(result["download_url"], "https://cdn.example/selected.mp4")
        self.assertEqual(result["format_id"], "18")

    def test_rejects_composite_or_unavailable_formats(self):
        info = {
            "url": "https://cdn.example/default.mp4",
            "formats": [
                {
                    "format_id": "137",
                    "url": "https://cdn.example/video-only.mp4",
                    "vcodec": "avc1",
                    "acodec": "none",
                },
                {
                    "format_id": "140",
                    "url": "https://cdn.example/audio-only.m4a",
                    "vcodec": "none",
                    "acodec": "mp4a",
                },
            ],
        }

        for format_id in ("137+140", "missing", "137", "140"):
            with self.subTest(format_id=format_id):
                result = build_download_response(info, format_id)
                self.assertFalse(result["success"])
                self.assertIn("error", result)

    def test_rejects_a_selected_format_without_a_direct_url(self):
        result = build_download_response(
            {
                "url": "https://cdn.example/default.mp4",
                "formats": [
                    {
                        "format_id": "18",
                        "vcodec": "avc1",
                        "acodec": "mp4a",
                    }
                ],
            },
            "18",
        )

        self.assertFalse(result["success"])
        self.assertNotIn("download_url", result)


if __name__ == "__main__":
    unittest.main()
