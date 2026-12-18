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


def _has_audio_and_video(format_info: dict) -> bool:
    return all(
        format_info.get(codec) not in (None, "", "none")
        for codec in ("vcodec", "acodec")
    )


def _is_downloadable_format(format_info: dict) -> bool:
    format_id = format_info.get("format_id")
    return (
        isinstance(format_id, str)
        and bool(format_id)
        and "+" not in format_id
        and bool(format_info.get("url"))
        and _has_audio_and_video(format_info)
    )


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
            "downloadable": _is_downloadable_format(f),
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
        "view_count": info.get("view_count"),
        "upload_date": info.get("upload_date"),
        "resolution": f"{info.get('width', '?')}x{info.get('height', '?')}",
        "formats": _format_formats(formats),
        "video_formats": _format_formats(video_formats),
        "audio_formats": _format_formats(audio_formats),
    }


def build_download_response(
    info: dict[str, Any], requested_format_id: str
) -> dict[str, Any]:
    if "+" in requested_format_id:
        return {
            "success": False,
            "error": "A API só gera links diretos para formatos únicos com áudio e vídeo.",
        }

    formats = info.get("formats", [])
    selected = next(
        (f for f in formats if f.get("format_id") == requested_format_id),
        None,
    )
    if not selected or not selected.get("url"):
        return {
            "success": False,
            "error": "O formato selecionado não tem um link direto disponível.",
        }

    if not _has_audio_and_video(selected):
        return {
            "success": False,
            "error": "O formato selecionado não contém áudio e vídeo.",
        }

    return {
        "success": True,
        "download_url": selected["url"],
        "expires": "N/A",
        "format_id": selected["format_id"],
    }
