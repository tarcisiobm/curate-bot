import os
from pathlib import Path

import yaml
from dotenv import load_dotenv


def load_config(bot_name: str) -> dict:
    """Load YAML config and .env file for a bot."""
    base = Path("configs") / bot_name

    config_path = base / "config.yaml"
    if not config_path.exists():
        raise FileNotFoundError(f"Config not found: {config_path}")

    with open(config_path) as f:
        config = yaml.safe_load(f)

    env_path = base / ".env"
    if env_path.exists():
        load_dotenv(env_path, override=True)

    return config


def get_prompts_path(bot_name: str) -> str:
    """Return the path to a bot's prompts directory."""
    return str(Path("configs") / bot_name / "prompts")


def get_env(key: str) -> str:
    """Get a required environment variable or raise an error."""
    value = os.getenv(key)
    if not value:
        raise OSError(f"Missing env var: {key}")
    return value
