import re

from bs4 import BeautifulSoup
from markdownify import markdownify

from models import Article

NOISE = "script, style, nav, iframe[src*='ads']"


def slug(article: Article) -> str:
    tail = article.url.rstrip("/").rsplit("/", 1)[-1]
    cleaned = re.sub(r"[^a-z0-9]+", "-", tail.lower()).strip("-")
    cleaned = re.sub(r"^\d+-?", "", cleaned)  # drop the Zendesk ID prefix
    return cleaned or str(article.id)


def to_markdown(article: Article) -> str:
    soup = BeautifulSoup(article.html, "html.parser")
    for node in soup.select(NOISE):
        node.decompose()
    # Keep embedded videos as links instead of losing them.
    for frame in soup.find_all("iframe", src=True):
        link = soup.new_tag("a", href=frame["src"])
        link.string = "Embedded video"
        frame.replace_with(link)
    body = markdownify(str(soup), heading_style="ATX").strip()
    body = re.sub(r"\n{3,}", "\n\n", body)
    return f"# {article.title}\n\nArticle URL: {article.url}\n\n{body}\n"