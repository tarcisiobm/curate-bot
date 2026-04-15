import logging
from pathlib import Path

from atproto import Client

from config_loader import get_env
from poster.base import Poster

log = logging.getLogger(__name__)


class BlueskyClient(Poster):
    def __init__(self):
        self.client = Client()
        handle = get_env("BLUESKY_HANDLE")
        password = get_env("BLUESKY_APP_PASSWORD")
        self.client.login(handle, password)

    def post(self, text: str, image_path: Path) -> str:
        """Upload an image and publish a Bluesky post."""
        image_data = image_path.read_bytes()
        upload = self.client.upload_blob(image_data)
        log.info(f"Uploaded blob: {upload.blob.ref}")

        embed = {
            "$type": "app.bsky.embed.images",
            "images": [
                {
                    "alt": "",
                    "image": upload.blob,
                }
            ],
        }

        response = self.client.send_post(text=text, embed=embed)
        post_uri = response.uri

        log.info(f"Post published: {post_uri}")
        return post_uri
