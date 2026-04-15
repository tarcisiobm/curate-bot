import logging

log = logging.getLogger(__name__)

DEFAULT_SOURCE_LABEL = "source"

PLATFORMS = {
    "default": {"char_limit": 300, "url_length": None},
    "twitter": {"char_limit": 280, "url_length": 23},
    "bluesky": {"char_limit": 300, "url_length": None},
}


def format_hashtags(tags: str | list[str]) -> list[str]:
    """Normalize tags into lowercase hashtag format."""
    if isinstance(tags, str):
        tags = [tags]
    return [f"#{tag.strip().lstrip('#').replace(' ', '').lower()}" for tag in tags]


def build_post_text(
    caption: str,
    tags: list[str],
    source_url: str,
    platform: str,
    show_caption: bool = True,
    show_hashtags: bool = True,
    show_source: bool = True,
    max_hashtags: int | None = None,
    source_label: str = DEFAULT_SOURCE_LABEL,
) -> str:
    """Build the final post text with caption, hashtags and source."""
    platform_config = PLATFORMS.get(platform, PLATFORMS["default"])
    char_limit = platform_config["char_limit"]
    url_length = platform_config["url_length"]

    hashtags_line = ""
    if show_hashtags and tags:
        hashtags_line = " ".join(format_hashtags(tags[:max_hashtags]))

    source_line = ""
    source_line_length = 0
    if show_source and source_url:
        source_prefix = f"{source_label}: "
        source_line = f"{source_prefix}{source_url}"
        source_line_length = len(source_prefix) + (url_length or len(source_url))

    part_count = (
        int(bool(show_caption and caption)) +
        int(bool(hashtags_line)) +
        int(bool(source_line))
    )
    newlines = max(part_count - 1, 0)

    parts = []

    caption_line = ""
    if show_caption and caption:
        available = char_limit - (source_line_length + len(hashtags_line) + newlines)
        caption_line = caption
        if len(caption) > available:
            caption_line = caption[:available - 1].rstrip() + "…"

    if caption_line:
        parts.append(caption_line)

    if hashtags_line:
        parts.append(hashtags_line)

    if source_line:
        parts.append(source_line)

    return "\n".join(parts)
