import logging
from pathlib import Path

from filters.models import MODELS
from filters.models.base import QuestionModel, SimilarityModel

log = logging.getLogger(__name__)
DEFAULT_AESTHETIC_SCORE_MIN = 40
DEFAULT_AI_MODEL = "siglip2"
DEFAULT_AI_QUESTION = "Does this image have strong aesthetic appeal?"


def run_aesthetic_filters(
    file_path: Path,
    ai_model: str,
    prompts_path: str,
    min_score: int = DEFAULT_AESTHETIC_SCORE_MIN,
    ai_question: str | None = None,
) -> bool:
    """Run aesthetic filter on an image."""
    score = check_aesthetic(
        file_path=file_path,
        ai_model=ai_model,
        prompts_path=prompts_path,
        ai_question=ai_question,
    )

    if score is None or score < min_score:
        log.info(f"Rejected: aesthetic score {score or 0:.1f} < {min_score}")
        return False

    log.info(f"Passed aesthetic filter (score: {score:.1f})")
    return True


def check_aesthetic(file_path: Path, ai_model: str, prompts_path: str, ai_question: str | None = None) -> float | None:
    """Score an image using the configured AI model."""
    model = MODELS.get(ai_model)
    if not model:
        log.error(f"Unknown AI model: {ai_model}")
        return None

    try:
        if isinstance(model, SimilarityModel):
            return model.score(file_path, prompts_path)

        if isinstance(model, QuestionModel):
            question = ai_question or DEFAULT_AI_QUESTION
            return model.score(file_path, question)
    except Exception as e:
        log.error(f"Aesthetic check failed: {e}")
        return None


