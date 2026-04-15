"""Generate crontab entries from bot configs."""

from pathlib import Path

import yaml

DEFAULT_SCHEDULE = "0 */2 * * *"


def generate(configs_dir: str = "/app/configs") -> str:
    """Generate crontab entries from all bot config directories."""
    lines = []
    for config_dir in sorted(Path(configs_dir).iterdir()):
        if not config_dir.is_dir() or config_dir.name == "example":
            continue

        config_file = config_dir / "config.yaml"
        if not config_file.exists():
            continue

        with open(config_file) as f:
            config = yaml.safe_load(f)

        schedule = config.get("schedule", config.get("twitter", {}).get("schedule", DEFAULT_SCHEDULE))
        lines.append(f"{schedule} cd /app && python main.py --config {config_dir.name} >> /var/log/curatebot/{config_dir.name}.log 2>&1")

    return "\n".join(lines)


if __name__ == "__main__":
    print(generate())
