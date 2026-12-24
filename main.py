import os
from pathlib import Path

from converter import slug, to_markdown
from models import ArticleSource
from scraper import API_URL, ZendeskSource

DEFAULT_LIMIT = 50  # Set the capped articles fetched at 50. Can run: Set MAX_ARTICLES=0 in order to remove the cap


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
    limit = int(os.environ.get("MAX_ARTICLES", DEFAULT_LIMIT))
    print(f"source={API_URL}")
    print(f"limit={limit or 'none'}")
    total = run(ZendeskSource(limit=limit or None), Path("articles"))
    print(f"scraped={total}")
    if total < 30:
        raise SystemExit("Expected at least 30 articles")
