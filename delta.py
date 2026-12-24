"""Decides what to upload. Pure logic: no network, so it is easy to test."""
import hashlib
from dataclasses import dataclass


@dataclass(frozen=True)
class Document:
    article_id: str
    name: str
    content: str

    @property
    def digest(self) -> str:
        # Changes whenever the Markdown changes.
        return hashlib.sha256(self.content.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class Stored:
    name: str
    article_id: str
    digest: str


@dataclass(frozen=True)
class Plan:
    added: list[Document]
    updated: list[tuple[Document, Stored]]
    skipped: list[Document]


def plan(documents: list[Document], stored: list[Stored]) -> Plan:
    known = {item.article_id: item for item in stored}  # O(1) lookup
    result = Plan([], [], [])
    for document in documents:
        old = known.get(document.article_id)
        if old is None:
            result.added.append(document)
        elif old.digest != document.digest:
            result.updated.append((document, old))
        else:
            result.skipped.append(document)
    return result
