from dataclasses import dataclass
from typing import Iterable, Protocol


@dataclass(frozen=True)
class Article:
    id: int
    title: str
    url: str
    html: str


class ArticleSource(Protocol):
    def fetch(self) -> Iterable[Article]: ...
