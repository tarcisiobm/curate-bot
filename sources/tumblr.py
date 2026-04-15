import logging
import random

import requests

from config_loader import get_env

log = logging.getLogger(__name__)

API_BASE = "https://api.tumblr.com/v2/blog/{}/posts/photo"
DEFAULT_LIMIT = 50
DEFAULT_TIMEOUT = 15


class TumblrClient:
    def __init__(self):
        self.api_key = get_env("TUMBLR_CONSUMER_KEY")

    def fetch(self, blog: str, limit: int = DEFAULT_LIMIT, timeout: int = DEFAULT_TIMEOUT, shuffle: bool = True) -> list[dict]:
        """Fetch image posts from a Tumblr blog."""
        offset = random.randint(0, 50)
        url = API_BASE.format(blog)
        resp = requests.get(url, params={"api_key": self.api_key, "limit": limit, "offset": offset}, timeout=timeout)
        resp.raise_for_status()

        posts = resp.json().get("response", {}).get("posts", [])
        results = []

        for post in posts:
            photos = post.get("photos", [])
            if not photos:
                continue

            image_url = photos[0].get("original_size", {}).get("url")
            if not image_url:
                continue

            results.append({
                "image_url": image_url,
                "caption": post.get("summary", "").strip(),
                "tags": post.get("tags", []),
                "source_url": post.get("post_url", ""),
            })

        if shuffle:
            random.shuffle(results)
        return results
