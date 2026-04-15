from pathlib import Path


def load_history(history_path: Path) -> set[str]:
    """Load posted URLs from the history file."""
    if not history_path.exists():
        return set()
    return set(history_path.read_text().splitlines())


def save_to_history(history_path: Path, url: str):
    """Append a URL to the history file."""
    with open(history_path, "a") as f:
        f.write(url + "\n")
