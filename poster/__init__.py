import importlib

from poster.base import Poster

POSTERS = {
    "twitter": "poster.twitter:TwitterClient",
    "bluesky": "poster.bluesky:BlueskyClient",
}


def get_poster(platform: str) -> Poster:
    """Load and instantiate a poster by platform name."""
    entry = POSTERS.get(platform)
    if not entry:
        raise ValueError(f"Unknown platform: {platform}")
    
    module_path, class_name = entry.split(":")
    module = importlib.import_module(module_path)
    cls = getattr(module, class_name)
    return cls()
