from abc import ABC, abstractmethod
from pathlib import Path


class Poster(ABC):
    """Base class for all platform posters."""

    @abstractmethod
    def post(self, text: str, image_path: Path) -> str:
        """Post an image with text. Returns the post ID."""
