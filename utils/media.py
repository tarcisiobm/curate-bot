import logging
from io import BytesIO
from pathlib import Path
from uuid import uuid4

import requests
from PIL import Image

log = logging.getLogger(__name__)


def load_image(file_path: Path) -> Image.Image:
    """Load an image, extracting the middle frame for GIFs."""
    img = Image.open(file_path)
    if getattr(img, "is_animated", False):
        img.seek(img.n_frames // 2)
    return img.convert("RGB")


def get_file_size(source: Path | str) -> int | None:
    """Return file size in bytes for a local file or remote URL."""
    if isinstance(source, Path):
        return _get_local_file_size(source)

    headers = _get_remote_headers(source)
    if not headers:
        return None

    content_length = headers.get("Content-Length")
    if content_length is None:
        return None

    try:
        return int(content_length)
    except ValueError:
        return None


def get_file_extension(source: Path | str) -> str | None:
    """Return file extension for a local file or remote URL."""
    if isinstance(source, Path):
        return _get_local_file_extension(source)

    headers = _get_remote_headers(source)
    if not headers:
        return None

    content_type = headers.get("Content-Type")
    if not content_type:
        return None

    return content_type.split("/")[-1]


def download_image(url: str, directory: Path) -> Path | None:
    """Download an image and save it in its original format."""
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()

        img = Image.open(BytesIO(response.content))

        if not img.format:
            return None

        fmt = img.format.lower()
        path = directory / f"{uuid4().hex}.{fmt}"

        if fmt == "gif":
            path.write_bytes(response.content)
        else:
            img.save(path)

        return path

    except Exception as e:
        log.warning(f"Failed to download/process image from {url}: {e}")
        return None


def _get_local_file_size(path: Path) -> int | None:
    """Return file size from a local path."""
    try:
        return path.stat().st_size
    except Exception as e:
        log.warning(f"Failed to get file size for {path}: {e}")
        return None


def _get_local_file_extension(path: Path) -> str | None:
    """Return file extension from a local path."""
    suffix = path.suffix.lower()
    return suffix[1:] if suffix else None


def _get_remote_headers(url: str) -> dict | None:
    """Fetch headers from a remote URL using HEAD request."""
    try:
        response = requests.head(url, timeout=10, allow_redirects=True)
        return response.headers
    except Exception as e:
        log.warning(f"HEAD request failed for {url}: {e}")
        return None
