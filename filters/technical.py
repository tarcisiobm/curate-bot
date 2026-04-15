import logging
from pathlib import Path

from PIL import Image

from utils.media import download_image, get_file_extension, get_file_size

log = logging.getLogger(__name__)
DEFAULT_MAX_FILE_SIZE_KB = 976
DEFAULT_ALLOWED_FORMATS = ["jpg", "png"]


def run_technical_filters(
    post: dict,
    temp_dir: Path,
    max_file_size_kb: int = DEFAULT_MAX_FILE_SIZE_KB,
    formats: list[str] | None = None,
    min_width: int = 0,
    min_height: int = 0,
    max_aspect_ratio: float = 0,
    banned_keywords: list[str] | None = None,
) -> Path | None:
    """Run all technical filters on a post. Returns image path if passed, None if rejected."""
    max_bytes = max_file_size_kb * 1024
    allowed_formats = list(map(str.lower, formats or DEFAULT_ALLOWED_FORMATS))
    banned_keywords = banned_keywords or []
    url = post["image_url"]

    file_size = get_file_size(url)
    if file_size is None or file_size > max_bytes:
        log.info("Rejected: file too large before download")
        return None

    file_extension = get_file_extension(url)
    if file_extension is None or file_extension not in allowed_formats:
        log.info(f"Rejected: format not allowed before download ({file_extension})")
        return None

    image_path = download_image(url=url, directory=temp_dir)
    if not image_path:
        log.info("Rejected: download failed or corrupt")
        return None

    file_size = get_file_size(image_path)
    if file_size is None or file_size > max_bytes:
        log.info("Rejected: file too large after download")
        image_path.unlink(missing_ok=True)
        return None

    file_extension = get_file_extension(image_path)
    if file_extension is None or file_extension not in allowed_formats:
        log.info(f"Rejected: format not allowed after download ({file_extension})")
        image_path.unlink(missing_ok=True)
        return None

    try:
        img = Image.open(image_path)
        width, height = img.size
    except Exception:
        image_path.unlink(missing_ok=True)
        return None

    if width < min_width or height < min_height:
        log.info("Rejected: dimensions too small")
        image_path.unlink(missing_ok=True)
        return None

    if max_aspect_ratio and max(width, height) / max(min(width, height), 1) > max_aspect_ratio:
        log.info("Rejected: aspect ratio too wide")
        image_path.unlink(missing_ok=True)
        return None

    if has_banned_keywords(post, banned_keywords):
        log.info("Rejected: banned keyword found")
        image_path.unlink(missing_ok=True)
        return None

    return image_path


def has_banned_keywords(post: dict, banned: list[str]) -> bool:
    """Check if the post caption or tags contain any banned keywords."""
    caption = post.get("caption", "")
    tags = " ".join(post.get("tags", []))
    text = f"{caption} {tags}".lower()

    for word in banned:
        if word.lower() in text:
            log.info(f"Banned keyword found: {word}")
            return True

    return False
