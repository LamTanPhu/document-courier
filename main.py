from pathlib import Path

from converter import slug, to_markdown
from models import ArticleSource
from scraper import ZendeskSource


def run(source: ArticleSource, out_dir: Path) -> int:
    out_dir.mkdir(exist_ok=True)
    count = 0
    for article in source.fetch():
        (out_dir / f"{slug(article)}.md").write_text(to_markdown(article), encoding="utf-8")
        count += 1
    return count


if __name__ == "__main__":
    total = run(ZendeskSource(), Path("articles"))
    print(f"scraped={total}")
    if total < 30:
        raise SystemExit("Expected at least 30 articles")
