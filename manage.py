import argparse
import subprocess
from pathlib import Path

import yaml

CONFIGS_DIR = Path("configs")


def cmd_list(args):
    """List all configured bots with their schedules and sources."""
    bots = _get_bot_directories(CONFIGS_DIR)
    if not bots:
        print("No bots configured. Copy configs/example to get started.")
        return

    for bot_dir in sorted(bots):
        with open(bot_dir / "config.yaml") as config_file:
            config = yaml.safe_load(config_file)

        schedule = config.get("twitter", {}).get("schedule", "0 */2 * * *")
        sources = config.get("sources", {})
        tumblr_count = len(sources.get("tumblr", []))
        reddit_count = len(sources.get("reddit", []))
        print(f"  {bot_dir.name} — {schedule}, {tumblr_count} tumblr + {reddit_count} reddit")


def cmd_start(args):
    """Build and start the scheduler via Docker Compose."""
    print("Building and starting scheduler...")
    subprocess.run(["docker", "compose", "up", "--build", "-d"], check=True)
    print("Scheduler running. Use 'python manage.py logs' to monitor.")


def cmd_stop(args):
    """Stop the scheduler via Docker Compose."""
    subprocess.run(["docker", "compose", "down"], check=True)
    print("Scheduler stopped.")


def cmd_restart(args):
    """Restart the scheduler."""
    print("Restarting scheduler...")
    cmd_stop(args)
    cmd_start(args)


def cmd_logs(args):
    """Stream scheduler logs."""
    subprocess.run(["docker", "compose", "logs", "-f"])


def cmd_run(args):
    """Run a single bot once inside Docker."""
    command = [
        "docker", "compose", "run", "--rm",
        "--entrypoint", "python", "scheduler",
        "main.py", "--config", args.name,
    ]
    if args.dry_run:
        command.append("--dry-run")
    subprocess.run(command)


def main():
    """Parse arguments and dispatch to the appropriate command."""
    parser = argparse.ArgumentParser(description="Curate Bot Manager")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("list", help="List configured bots").set_defaults(func=cmd_list)
    subparsers.add_parser("start", help="Start the scheduler").set_defaults(func=cmd_start)
    subparsers.add_parser("stop", help="Stop the scheduler").set_defaults(func=cmd_stop)
    subparsers.add_parser("restart", help="Restart the scheduler").set_defaults(func=cmd_restart)
    subparsers.add_parser("logs", help="View scheduler logs").set_defaults(func=cmd_logs)

    run_parser = subparsers.add_parser("run", help="Run a bot once")
    run_parser.add_argument("name", help="Bot name")
    run_parser.add_argument("--dry-run", action="store_true", help="Run without posting")
    run_parser.set_defaults(func=cmd_run)

    args = parser.parse_args()
    args.func(args)

def _get_bot_directories(configs_dir: Path) -> list[Path]:
    """Return bot directories that contain a config.yaml file."""
    bots = []
    for directory in configs_dir.iterdir():
        if not directory.is_dir():
            continue

        if directory.name == "example":
            continue

        if not (directory / "config.yaml").exists():
            continue

        bots.append(directory)

    return bots


if __name__ == "__main__":
    main()
