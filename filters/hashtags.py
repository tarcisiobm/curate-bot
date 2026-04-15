import logging
from pathlib import Path

from filters.models import MODELS
from filters.models.base import QuestionModel

log = logging.getLogger(__name__)

DEFAULT_HASHTAG_MODEL = "moondream"


def generate_hashtags(image_path: Path, model_name: str = DEFAULT_HASHTAG_MODEL, limit: int = 2) -> list[str]:
    """Generate hashtags from image using a QuestionModel."""
    model = MODELS.get(model_name)
    if not model:
        log.warning(f"Hashtag model not found: {model_name}")
        return []

    if not isinstance(model, QuestionModel):
        log.warning(f"Model '{model_name}' does not support hashtag generation (requires QuestionModel)")
        return []

    prompt = f"List {limit} single-word tags that describe this image, separated by commas."
    try:
        answer = model.query(image_path, prompt)
        tags = [tag.strip().lower() for tag in answer.split(",") if tag.strip()]
        return tags[:limit]
    except Exception as e:
        log.warning(f"Failed to generate hashtags: {e}")
        return []
