import argparse
import logging
import random
import shutil
from pathlib import Path

from config_loader import get_prompts_path, load_config
from filters.aesthetic import DEFAULT_AESTHETIC_SCORE_MIN, DEFAULT_AI_MODEL, run_aesthetic_filters
from filters.hashtags import generate_hashtags
from filters.technical import run_technical_filters
from poster import get_poster
from poster.post_builder import build_post_text
from utils.history import load_history, save_to_history
from sources.reddit import RedditClient
from sources.tumblr import TumblrClient

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger(__name__)

POST_LIMIT = 20


def fetch_posts(config: dict) -> list[dict]:
    """Fetch and shuffle image posts from all configured Tumblr and Reddit sources."""
    sources = config.get("sources", {})
    tumblr_blogs = sources.get("tumblr", [])
    reddit_subs = sources.get("reddit", [])
    posts = []

    if tumblr_blogs:
        tumblr = TumblrClient()
        for blog in tumblr_blogs:
            try:
                posts.extend(tumblr.fetch(blog))
            except Exception as e:
                log.warning(f"Failed to fetch from tumblr/{blog}: {e}")

    if reddit_subs:
        reddit = RedditClient()
        for sub in reddit_subs:
            try:
                posts.extend(reddit.fetch(sub))
            except Exception as e:
                log.warning(f"Failed to fetch from reddit/{sub}: {e}")

    random.shuffle(posts)
    return posts


def filter_post(post: dict, config: dict, temp_dir: Path, prompts_path: str = "") -> Path | None:
    """Run all filters on a post. Returns image path if passed, None if rejected."""
    filters_config = config.get("filters", {})

    image_path = run_technical_filters(
        post=post,
        temp_dir=temp_dir,
        max_file_size_kb=filters_config.get("max_file_size_kb", 976),
        formats=filters_config.get("formats"),
        min_width=filters_config.get("min_width", 0),
        min_height=filters_config.get("min_height", 0),
        max_aspect_ratio=filters_config.get("max_aspect_ratio", 0),
        banned_keywords=filters_config.get("banned_keywords"),
    )
    if not image_path:
        return None

    if not run_aesthetic_filters(
        file_path=image_path,
        ai_model=config.get("ai_model", DEFAULT_AI_MODEL),
        prompts_path=prompts_path,
        min_score=filters_config.get("aesthetic_score_min", DEFAULT_AESTHETIC_SCORE_MIN),
        ai_question=config.get("ai_question"),
    ):
        image_path.unlink(missing_ok=True)
        return None

    return image_path


def run(config: dict, prompts_path: str, bot_name: str, dry_run: bool = False):
    """Run the full pipeline: fetch, filter, and post an image."""
    posts = fetch_posts(config)
    if not posts:
        log.error("No posts found from any source")
        return

    history_path = Path("configs") / bot_name / "history.txt"
    history = load_history(history_path)

    log.info(f"Found {len(posts)} posts")
    temp_dir = Path("temp")
    temp_dir.mkdir(exist_ok=True)

    posts = posts[:POST_LIMIT]
    try:
        for post in posts:
            if post["image_url"] in history:
                log.info(f"Skipping (already posted): {post['image_url']}")
                continue

            log.info(f"Processing: {post['image_url']}")

            approved_image_path = filter_post(post, config, temp_dir, prompts_path)
            if not approved_image_path:
                continue

            tags = post.get("tags", [])
            should_generate_hashtags = config.get("post", config.get("tweet", {})).get("generate_hashtags", False)
            if not tags and should_generate_hashtags:
                log.info("No tags, generating...")
                hashtag_model = config.get("hashtag_model", "moondream")
                tags = generate_hashtags(approved_image_path, model_name=hashtag_model)

            platform = config.get("platform", "twitter")
            post_config = config.get("post", config.get("tweet", {}))
            post_text = build_post_text(
                caption=post.get("caption"),
                tags=tags,
                source_url=post.get("source_url", ""),
                platform=platform,
                show_caption=post_config.get("show_caption", True),
                show_hashtags=post_config.get("show_hashtags", True),
                show_source=post_config.get("show_source", True),
                max_hashtags=post_config.get("max_hashtags"),
                source_label=post_config.get("source_label", "source"),
            )
            log.info(f"Post: {post_text}")

            if dry_run:
                log.info("Dry run — skipping post")
                approved_image_path.unlink(missing_ok=True)
                return

            try:
                poster = get_poster(platform)
                poster.post(post_text, approved_image_path)
                save_to_history(history_path, post["image_url"])
                log.info("Posted successfully!")
            except Exception as e:
                log.error(f"Failed to post: {e}")
            finally:
                approved_image_path.unlink(missing_ok=True)
            return

        log.warning(f"No image passed all filters after {POST_LIMIT} attempts")
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


def main():
    """Parse arguments and run the bot."""
    parser = argparse.ArgumentParser(description="Curate Bot")
    parser.add_argument("--config", required=True,
                        help="Bot config folder name")
    parser.add_argument("--dry-run", action="store_true",
                        help="Run pipeline without posting")
    parser.add_argument("--verbose", action="store_true",
                        help="Enable debug logging")
    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    log.info(f"Starting bot: {args.config}")
    config = load_config(args.config)
    prompts_path = get_prompts_path(args.config)
    run(config, prompts_path=prompts_path, bot_name=args.config, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
