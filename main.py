"""Entry point: scrape, convert, save. Run with: python main.py"""
import os
from pathlib import Path

from converter import slug, to_markdown
from models import ArticleSource
from scraper import API_URL, ZendeskSource

DEFAULT_LIMIT = 50  # SET MAX_ARTICLES=0 to remove the cap


# Takes any ArticleSource, so it can be tested without the network.
# Returns how many files were written.
def run(source: ArticleSource, out_dir: Path) -> int:
    out_dir.mkdir(exist_ok=True)
    names: set[str] = set()
    for article in source.fetch():
        name = slug(article)
        if name in names:  # two articles with the same title
            name = f"{name}-{article.id}"
        names.add(name)
        (out_dir / f"{name}.md").write_text(to_markdown(article), encoding="utf-8")
        print(f"[{len(names)}] {name}.md <- {article.url}")
    return len(names)


if __name__ == "__main__":
    # The MAX_ARTICLES environment variable overrides the default cap.
    limit = int(os.environ.get("MAX_ARTICLES", DEFAULT_LIMIT))
    print(f"source={API_URL}")
    print(f"limit={limit or 'none'}")
    total = run(ZendeskSource(limit=limit or None), Path("articles"))
    print(f"scraped={total}")
    # The test requires at least 30 articles; fail with a non-zero exit code.
    if total < 30:
        raise SystemExit("Expected at least 30 articles")
