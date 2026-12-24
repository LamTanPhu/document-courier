"""Shared data types, so the other modules do not depend on each other."""
from dataclasses import dataclass
from typing import Iterable, Protocol


# One help center article. frozen=True: it cannot be changed after scraping.
@dataclass(frozen=True)
class Article:
    id: int
    title: str
    url: str
    html: str


# Anything with a fetch() method counts as a source (Zendesk now, a fake in tests).
class ArticleSource(Protocol):
    def fetch(self) -> Iterable[Article]: ...
