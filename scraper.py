"""Reads articles from the public Zendesk Help Center API (no key needed)."""
from typing import Iterator

import requests

from models import Article

# Returns JSON, 100 articles per page.
API_URL = "https://support.optisigns.com/api/v2/help_center/en-us/articles.json?per_page=100"


class ZendeskSource:
    def __init__(self, url: str = API_URL, limit: int | None = None):
        self._url = url
        self._limit = limit

    # Yields articles one at a time, following pages until the end or the limit.
    def fetch(self) -> Iterator[Article]:
        url, count = self._url, 0
        with requests.Session() as session:
            while url:
                response = session.get(url, timeout=30)
                # Stop loudly on HTTP errors instead of saving bad data.
                response.raise_for_status()
                page = response.json()
                for item in page["articles"]:
                    # Skip unpublished or empty articles.
                    if item.get("draft") or not item.get("body"):
                        continue
                    yield Article(item["id"], item["title"], item["html_url"], item["body"])
                    count += 1
                    if self._limit and count >= self._limit:
                        return
                # None on the last page, which ends the loop.
                url = page.get("next_page")
