# Curate Bot

Automated bot that curates and posts images using vision model filters.

Supports multiple bots with independent configs, sources, and schedules.

### Supported sources
- Tumblr
- Reddit

### Supported platforms
- Twitter
- Bluesky

### Supported vision models
- SigLIP 2
- OpenCLIP ViT-H
- Moondream

## How it works

Each run the bot:

1. Fetches random images from configured sources
2. Filters by file size, dimensions, aspect ratio, format, and banned keywords
3. Scores aesthetic quality using a local vision model
4. Builds the post text (caption + hashtags + source link)
5. Posts to the configured platform

## Quick start

Requires: Docker

```bash
# 1. Create your bot config
cp -r configs/example configs/mybot

# 2. Edit configs/mybot/config.yaml (sources, filters, schedule)

# 3. Add your API keys to configs/mybot/.env
#    (copy from configs/example/.env.example)

# 4. Test it
python manage.py run mybot --dry-run

# 5. Start the scheduler
python manage.py start
```

## Bot config

Each bot lives in its own folder under `configs/`:

```
configs/mybot/
  config.yaml      # sources, filters, AI model, post format, schedule
  .env             # API keys
  prompts/
    positive.txt   # what the AI should look for
    negative.txt   # what the AI should reject
```

### config.yaml

```yaml
sources:
  tumblr:
    - nature-blog.tumblr.com
  reddit:
    - EarthPorn

filters:
  min_width: 800
  min_height: 600
  max_aspect_ratio: 2.0
  min_file_size_kb: 100
  max_file_size_kb: 976
  formats: [jpg, png]
  aesthetic_score_min: 40
  banned_keywords: [politics, gore]

ai_model: siglip2
# ai_model: moondream
# ai_question: "Does this image have strong aesthetic appeal?"

platform: bluesky
# platform: twitter

post:
  show_caption: true
  show_hashtags: true
  show_source: true
  max_hashtags: 2
  source_label: "source"
  generate_hashtags: false

schedule: "0 */2 * * *"    # cron expression
```

### .env

```bash
# Bluesky
BLUESKY_HANDLE=
BLUESKY_APP_PASSWORD=

# Twitter (if using twitter platform)
TWITTER_API_KEY=
TWITTER_API_SECRET=
TWITTER_ACCESS_TOKEN=
TWITTER_ACCESS_SECRET=

# Sources
TUMBLR_CONSUMER_KEY=
TUMBLR_SECRET_KEY=

REDDIT_CLIENT_ID=
REDDIT_CLIENT_SECRET=
```

## Management

```bash
python manage.py list                  # show all configured bots
python manage.py start                 # build and start the scheduler
python manage.py stop                  # stop the scheduler
python manage.py restart               # restart (after config changes)
python manage.py logs                  # tail scheduler logs
python manage.py run mybot             # run a bot once
python manage.py run mybot --dry-run   # test run without posting
```

## Adding a new bot

1. `cp -r configs/example configs/newbot`
2. Edit `configs/newbot/config.yaml`
3. Fill in `configs/newbot/.env`
4. `python manage.py restart`

The scheduler automatically picks up all bot folders in `configs/` (except `example`).

## AI models

All models run locally, no external API needed.

| Model | Size | Mode |
|-------|------|------|
| SigLIP 2 | ~400MB | Compares image against positive/negative prompts |
| OpenCLIP ViT-H | ~2GB | Compares image against positive/negative prompts |
| Moondream | ~2GB | Answers a free-form question about the image |

**Prompt-based models** (SigLIP 2, OpenCLIP) use the `prompts/positive.txt` and `prompts/negative.txt` files.

**Question-based models** (Moondream) use the `ai_question` field in config.yaml.

## Filters

Run in order from cheapest to most expensive:

1. **File size** — HEAD request, no download
2. **Download + validation** — downloads and checks if image is valid
3. **Technical filters** — format, dimensions, aspect ratio (Pillow)
4. **Banned keywords** — checks caption and tags
5. **Aesthetic AI** — only runs if everything else passed

## Development

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements-dev.txt

ruff check .          # lint
ruff check --fix .    # auto-fix
```
