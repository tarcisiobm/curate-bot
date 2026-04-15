import logging
from pathlib import Path

import tweepy

from config_loader import get_env
from poster.base import Poster

log = logging.getLogger(__name__)


class TwitterClient(Poster):
    def __init__(self):
        api_key = get_env("TWITTER_API_KEY")
        api_secret = get_env("TWITTER_API_SECRET")
        access_token = get_env("TWITTER_ACCESS_TOKEN")
        access_secret = get_env("TWITTER_ACCESS_SECRET")

        auth = tweepy.OAuth1UserHandler(api_key, api_secret, access_token, access_secret)
        self.api = tweepy.API(auth)

        self.client = tweepy.Client(
            consumer_key=api_key,
            consumer_secret=api_secret,
            access_token=access_token,
            access_token_secret=access_secret,
        )

    def post(self, text: str, image_path: Path) -> str:
        """Upload an image and post a tweet."""
        media = self.api.media_upload(str(image_path))
        log.info(f"Uploaded media: {media.media_id}")

        response = self.client.create_tweet(text=text, media_ids=[media.media_id])
        tweet_id = response.data["id"]

        log.info(f"Tweet posted: {tweet_id}")
        return tweet_id
