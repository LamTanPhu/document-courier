# document-courier

Daily job that pulls help center articles (Zendesk API), converts them to Markdown and syncs only new or changed ones to an OpenAI vector store, used by a support bot in the Playground.

## Setup

```bash
pip install -r requirements.txt
cp .env.sample .env      # Windows: copy .env.sample .env
```

Set `API_KEY` (OpenAI) in `.env`.

## Run

```bash
python main.py           # local
python -m pytest         # tests
docker build -t document-courier .
docker run -e API_KEY=... document-courier    # runs once, exits 0
```

Optional variables: `MAX_ARTICLES` limits how many are scraped (default: all); `ONLY` uploads only filenames containing that text.

## How it works

- **Delta:** each uploaded file stores its article ID and a SHA-256 of the Markdown. A run compares them, then adds, updates or skips. No database needed.
- **Chunking:** 800 tokens with 400 overlap, so steps cut at a boundary also appear in a neighbouring chunk. Logged chunk counts are estimates (about 4 characters per token); the API does not report them.
- **Failures:** one failed file does not stop the run. The job exits 1 and the next run retries it.

## Daily job

DigitalOcean Droplet, `cron` at 19:00 UTC running the Docker image.
Last run log: http://159.223.81.251/last-run.log

## Sample answer

![Assistant answering "How do I add a YouTube video?"](screenshot.png)
![Assistant answering about operational schedules](screenshot-2.png)

## What I cut or would improve

- Gemini was tried first. File Search returned `STATE_FAILED` for every upload, including a one-line file. The cause was not confirmed (a later call reported depleted prepaid credits), so I switched to OpenAI.
- Uploads are sequential, so the first run is slow. Parallel uploads would be next.
- Articles deleted from the help center are not removed from the store.