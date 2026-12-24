"""Entry point: scrape, convert, upload only what changed."""
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from converter import slug, to_markdown
from delta import Document, plan
from models import ArticleSource
from openai_store import OpenAIStore, estimate_chunks
from scraper import ZendeskSource

DEFAULT_LIMIT = 0  # 0 = no cap; set MAX_ARTICLES to limit

def scrape(source: ArticleSource, out_dir: Path) -> list[Document]:
    out_dir.mkdir(exist_ok=True)
    names: set[str] = set()
    documents = []
    for article in source.fetch():
        name = slug(article)
        if name in names:  # two articles with the same title
            name = f"{name}-{article.id}"
        names.add(name)
        document = Document(str(article.id), f"{name}.md", to_markdown(article))
        (out_dir / document.name).write_text(document.content, encoding="utf-8")
        documents.append(document)
    return documents


def sync(documents: list[Document], store: OpenAIStore) -> dict[str, int]:
    changes = plan(documents, store.list())
    counts = {"added": 0, "updated": 0, "skipped": len(changes.skipped), "failed": 0, "chunks_estimated": 0}
    work = [(d, None) for d in changes.added] + changes.updated
    for number, (document, old) in enumerate(work, 1):
        print(f"[{number}/{len(work)}] {document.name}", flush=True)
        try:
            store.add(document)
            if old:
                store.remove(old.name)
            counts["updated" if old else "added"] += 1
            counts["chunks_estimated"] += estimate_chunks(document.content)
        except Exception as error:  # one bad article must not stop the rest
            print(f"  failed: {error}", flush=True)
            counts["failed"] += 1
    return counts


if __name__ == "__main__":
    load_dotenv()
    key = os.environ["API_KEY"]
    limit = int(os.environ.get("MAX_ARTICLES") or DEFAULT_LIMIT)
    documents = scrape(ZendeskSource(limit=limit or None), Path("articles"))
    print(f"scraped={len(documents)}")

    only = os.environ.get("ONLY")  # upload only names containing this text
    if only:
        documents = [d for d in documents if only in d.name]

    store = OpenAIStore(OpenAI(api_key=key), "support-kb")
    print(f"store={store.name}")
    counts = sync(documents, store)
    print(json.dumps(counts))
    if counts["failed"]:
        raise SystemExit(1)
