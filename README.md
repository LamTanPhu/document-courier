# document-courier

A daily job that pulls help center articles (Zendesk API), converts them to Markdown and uploads only new or changed ones to an OpenAI vector store, which a support bot searches.

`Zendesk API → Markdown → delta check → OpenAI vector store → support bot`

**Last run log:** http://159.223.81.251/last-run.log

## Quick start

```bash
pip install -r requirements.txt
cp .env.sample .env        # Windows: copy .env.sample .env
# set API_KEY (OpenAI) in .env
python main.py             # run locally
python -m pytest           # tests
```

With Docker (runs once, exits 0):

```bash
docker build -t document-courier .
docker run -e API_KEY=... document-courier
```

Optional: `MAX_ARTICLES` limits how many are scraped (default: all). `ONLY` uploads only filenames containing that text.

## How it works

| Topic | Approach |
|---|---|
| Delta | Each file stores its article ID and a SHA-256 of the Markdown, so no database is needed. |
| Chunking | 800 tokens, 400 overlap, so steps cut at a boundary also appear in a neighbouring chunk. |
| Logging | Added, updated, skipped, failed. Chunk counts are estimates (about 4 characters per token). |
| Failures | One failed file does not stop the run. The job exits 1 and the next run retries it. |
| Schedule | `cron` on a DigitalOcean Droplet, daily at **02:00 Vietnam time (GMT+7)**. Each run appends to the log. |

## Sample answers

**How do I add a YouTube video?**

![Answer about adding a YouTube video](screenshot.png)

**How do I set up an operational schedule for my screens?**

![Answer about operational schedules](screenshot-2.png)

## What I cut or would improve

- Gemini was tried first. File Search returned `STATE_FAILED` for every upload, including a one-line file. The cause was not confirmed (a later call reported depleted prepaid credits), so I switched to OpenAI.
- Uploads are sequential, so the first run is slow. Parallel uploads would be next.
- Articles deleted from the help center are not removed from the store.