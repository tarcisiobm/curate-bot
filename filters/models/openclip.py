import logging

import open_clip
import torch
from PIL import Image

from filters.models.base import SimilarityModel, model_cache

log = logging.getLogger(__name__)

MODEL_NAME = "ViT-H-14"
PRETRAINED = "laion2b_s32b_b79k"


class OpenCLIP(SimilarityModel):
    """OpenCLIP ViT-H model for aesthetic scoring via prompt similarity."""

    def load(self):
        """Load the OpenCLIP ViT-H model and tokenizer."""
        if "openclip" not in model_cache:
            log.info("Loading OpenCLIP ViT-H model...")
            model, _, preprocess = open_clip.create_model_and_transforms(MODEL_NAME, pretrained=PRETRAINED)
            tokenizer = open_clip.get_tokenizer(MODEL_NAME)
            model.eval()
            model_cache["openclip"] = {
                "model": model,
                "preprocess": preprocess,
                "tokenizer": tokenizer,
            }

    def get_similarities(self, image: Image.Image, prompts: list[str]) -> list[float]:
        """Compute cosine similarities between the image and each prompt."""
        model_config = model_cache["openclip"]
        model = model_config["model"]
        preprocess = model_config["preprocess"]
        tokenizer = model_config["tokenizer"]

        image_tensor = preprocess(image).unsqueeze(0)
        text_tokens = tokenizer(prompts)

        with torch.no_grad():
            image_features = model.encode_image(image_tensor)
            text_features = model.encode_text(text_tokens)

            image_features = image_features / image_features.norm(dim=-1, keepdim=True)
            text_features = text_features / text_features.norm(dim=-1, keepdim=True)

            prompt_similarities = (image_features @ text_features.T)[0]
            return prompt_similarities.tolist()
