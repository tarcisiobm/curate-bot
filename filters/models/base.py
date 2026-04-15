import logging
from abc import ABC, abstractmethod
from pathlib import Path

from PIL import Image

from utils.media import load_image

log = logging.getLogger(__name__)

model_cache = {}
prompts_cache = {}

class SimilarityModel(ABC):
    """Base class for models that score images against positive/negative prompts."""

    @abstractmethod
    def load(self):
        """Load model and processor into cache."""

    @abstractmethod
    def get_similarities(self, image: Image.Image, prompts: list[str]) -> list[float]:
        """Return similarity scores between the image and each prompt."""

    def score(self, file_path: Path, prompts_path: str) -> float:
        """Score an image against positive/negative prompts."""
        self.load()
        prompts = load_prompts(prompts_path)
        all_prompts = prompts["positive"] + prompts["negative"]

        image = load_image(file_path)
        similarities = self.get_similarities(image, all_prompts)

        split = len(prompts["positive"])
        return compute_score(
            positive_similarities=similarities[:split],
            negative_similarities=similarities[split:]
        )


class QuestionModel(ABC):
    """Base class for models that score images by answering a question."""

    @abstractmethod
    def load(self):
        """Load model and tokenizer into cache."""

    @abstractmethod
    def ask(self, image: Image.Image, question: str) -> str:
        """Ask a question about the image and return the answer."""

    def score(self, file_path: Path, question: str) -> float:
        """Score an image based on a yes/no question."""
        self.load()
        image = load_image(file_path)
        answer = self.ask(image, question).lower().strip()

        if answer.startswith("yes"):
            return 80.0
        elif answer.startswith("no"):
            return 20.0
        return 50.0

    def query(self, file_path: Path, question: str) -> str:
        """Ask a free-form question about the image."""
        self.load()
        image = load_image(file_path)
        return self.ask(image, question)


def load_prompts(prompts_path: str) -> dict[str, list[str]]:
    """Load positive and negative prompts from text files."""
    if prompts_path in prompts_cache:
        return prompts_cache[prompts_path]

    positive_path = Path(prompts_path) / "positive.txt"
    negative_path = Path(prompts_path) / "negative.txt"

    prompts = {
        "positive": [line.strip() for line in positive_path.read_text().splitlines() if line.strip()],
        "negative": [line.strip() for line in negative_path.read_text().splitlines() if line.strip()],
    }

    prompts_cache[prompts_path] = prompts
    return prompts


def compute_score(positive_similarities: list[float], negative_similarities: list[float]) -> float:
    """Compute aesthetic score from positive and negative similarities."""
    positive_avg = sum(positive_similarities) / len(positive_similarities)
    negative_avg = sum(negative_similarities) / len(negative_similarities)
    total = positive_avg + negative_avg
    score = round(positive_avg / total * 100, 1)
    return score
