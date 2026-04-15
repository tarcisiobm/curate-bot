import logging

import torch
from PIL import Image
from transformers import AutoModel, AutoProcessor

from filters.models.base import SimilarityModel, model_cache

log = logging.getLogger(__name__)

MODEL_NAME = "google/siglip2-base-patch16-224"


class SigLIP(SimilarityModel):
    """SigLIP 2 vision model for aesthetic scoring via prompt similarity."""

    def load(self):
        """Load the SigLIP 2 model and processor."""
        if "siglip2" not in model_cache:
            log.info("Loading SigLIP 2 model...")
            model_cache["siglip2"] = {
                "model": AutoModel.from_pretrained(MODEL_NAME),
                "processor": AutoProcessor.from_pretrained(MODEL_NAME),
            }

    def get_similarities(self, image: Image.Image, prompts: list[str]) -> list[float]:
        """Compute sigmoid probabilities between the image and each prompt."""
        model_config = model_cache["siglip2"]
        model = model_config["model"]
        processor = model_config["processor"]

        prepared_inputs = processor(text=prompts, images=image, return_tensors="pt", padding=True)

        with torch.no_grad():
            outputs = model(**prepared_inputs)
            raw_scores = outputs.logits_per_image[0]
            probabilities = torch.sigmoid(raw_scores)
            return probabilities.tolist()
