import logging
from typing import Any

import yt_dlp

logger = logging.getLogger(__name__)


def _build_opts(timeout: int = 30) -> dict[str, Any]:
    return {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "socket_timeout": timeout,
        "extract_flat": False,
    }


def extract_info(url: str, timeout: int = 30) -> dict[str, Any]:
    opts = _build_opts(timeout)
    with yt_dlp.YoutubeDL(opts) as ydl:
        logger.info("Extraindo informações para: %s", url)
        info = ydl.extract_info(url, download=False)
        if info is None:
            raise ValueError("Não foi possível extrair informações do vídeo.")
        return info


def _format_formats(formats: list[dict]) -> list[dict]:
    seen = set()
    result = []
    for f in formats:
        fmt_id = f.get("format_id", "")
        if fmt_id in seen:
            continue
        seen.add(fmt_id)
        entry = {
            "format_id": fmt_id,
            "ext": f.get("ext"),
            "format_note": f.get("format_note", ""),
            "filesize": f.get("filesize") or f.get("filesize_approx"),
            "vcodec": f.get("vcodec", "none"),
            "acodec": f.get("acodec", "none"),
            "width": f.get("width"),
            "height": f.get("height"),
            "fps": f.get("fps"),
            "tbr": f.get("tbr"),
            "abr": f.get("abr"),
        }
        result.append(entry)
    return result


def build_info_response(info: dict[str, Any]) -> dict[str, Any]:
    formats = info.get("formats", [])
    video_formats = [
        f
        for f in formats
        if f.get("vcodec") and f.get("vcodec") != "none"
    ]
    audio_formats = [
        f
        for f in formats
        if f.get("acodec")
        and f.get("acodec") != "none"
        and (not f.get("vcodec") or f.get("vcodec") == "none")
    ]

    return {
        "success": True,
        "title": info.get("title"),
        "duration": info.get("duration"),
        "thumbnail": info.get("thumbnail"),
        "uploader": info.get("uploader"),
        "channel": info.get("channel") or info.get("uploader"),
        "resolution": f"{info.get('width', '?')}x{info.get('height', '?')}",
        "formats": _format_formats(formats),
        "video_formats": _format_formats(video_formats),
        "audio_formats": _format_formats(audio_formats),
    }


def build_download_response(
    info: dict[str, Any], requested_format_id: str
) -> dict[str, Any]:
    formats = info.get("formats", [])
    selected = None

    for f in formats:
        if f.get("format_id") == requested_format_id:
            selected = f
            break

    download_url = info.get("url") or (
        selected.get("url") if selected else None
    )

    if not download_url:
        format_ids = requested_format_id.split("+")
        urls = []
        for fid in format_ids:
            for f in formats:
                if f.get("format_id") == fid and f.get("url"):
                    urls.append(f["url"])
                    break
        if urls:
            download_url = urls[0]

    return {
        "success": True,
        "download_url": download_url,
        "expires": "N/A",
        "format_id": requested_format_id,
    }
