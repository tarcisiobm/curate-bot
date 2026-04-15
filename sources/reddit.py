import logging
import random

import requests

from config_loader import get_env

log = logging.getLogger(__name__)

TOKEN_URL = "https://www.reddit.com/api/v1/access_token"
API_BASE = "https://oauth.reddit.com/r/{}/hot"
IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png")
USER_AGENT = "curate-bot/1.0"
DEFAULT_LIMIT = 50
DEFAULT_TIMEOUT = 15


class RedditClient:
    def __init__(self):
        client_id = get_env("REDDIT_CLIENT_ID")
        client_secret = get_env("REDDIT_CLIENT_SECRET")

        resp = requests.post(
            TOKEN_URL,
            auth=(client_id, client_secret),
            data={"grant_type": "client_credentials"},
            headers={"User-Agent": USER_AGENT},
            timeout=DEFAULT_TIMEOUT,
        )
        resp.raise_for_status()
        self.token = resp.json()["access_token"]

    def fetch(self, subreddit: str, limit: int = DEFAULT_LIMIT, timeout: int = DEFAULT_TIMEOUT, shuffle: bool = True) -> list[dict]:
        """Fetch image posts from a subreddit."""
        headers = {"Authorization": f"Bearer {self.token}", "User-Agent": USER_AGENT}

        url = API_BASE.format(subreddit)
        resp = requests.get(url, headers=headers, params={"limit": limit}, timeout=timeout)
        resp.raise_for_status()

        posts = resp.json().get("data", {}).get("children", [])
        results = []

        for post in posts:
            data = post.get("data", {})

            if data.get("over_18") or data.get("is_video"):
                continue

            image_url = data.get("url", "")
            if not any(image_url.lower().endswith(ext) for ext in IMAGE_EXTENSIONS):
                continue

            title = data.get("title", "").strip()
            permalink = data.get("permalink", "")
            source_url = f"https://reddit.com{permalink}" if permalink else ""

            flair = data.get("link_flair_text", "")
            tags = [flair] if flair else []

            results.append({
                "image_url": image_url,
                "caption": title,
                "tags": tags,
                "source_url": source_url,
            })

        if shuffle:
            random.shuffle(results)
        return results
