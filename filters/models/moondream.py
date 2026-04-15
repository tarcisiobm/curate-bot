import logging

from PIL import Image
from transformers import AutoModelForCausalLM, AutoTokenizer

from filters.models.base import QuestionModel, model_cache

log = logging.getLogger(__name__)

MODEL_NAME = "vikhyatk/moondream2"


class Moondream(QuestionModel):
    """Moondream model for aesthetic scoring via free-form questions."""

    def load(self):
        """Load the Moondream model and tokenizer."""
        if "moondream" not in model_cache:
            log.info("Loading Moondream model...")
            tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, trust_remote_code=True)
            model = AutoModelForCausalLM.from_pretrained(MODEL_NAME, trust_remote_code=True)
            model_cache["moondream"] = {
                "model": model,
                "tokenizer": tokenizer,
            }

    def ask(self, image: Image.Image, question: str) -> str:
        """Ask Moondream a question about the image."""
        model_config = model_cache["moondream"]
        model = model_config["model"]
        tokenizer = model_config["tokenizer"]
        enc_image = model.encode_image(image)
        return model.answer_question(enc_image, question, tokenizer)
