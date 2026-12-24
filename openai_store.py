"""OpenAI vector store: list, add and remove documents."""
import math

from openai import OpenAI

from delta import Document, Stored

CHUNK_TOKENS, OVERLAP_TOKENS = 800, 400


def estimate_chunks(text: str) -> int:
    """The API gives no chunk count, so estimate it at about 4 characters per token."""
    extra = len(text) / 4 - CHUNK_TOKENS
    return 1 + max(0, math.ceil(extra / (CHUNK_TOKENS - OVERLAP_TOKENS)))


class OpenAIStore:
    def __init__(self, client: OpenAI, display_name: str):
        self._client = client
        found = next((s for s in client.vector_stores.list() if s.name == display_name), None)
        self.name = (found or client.vector_stores.create(name=display_name)).id

    def list(self) -> list[Stored]:
        result = []
        for item in self._client.vector_stores.files.list(vector_store_id=self.name, limit=100):
            meta = item.attributes or {}
            # An unfinished or failed file gets an empty digest, so it is re-uploaded.
            digest = meta.get("digest", "") if item.status == "completed" else ""
            result.append(Stored(item.id, str(meta.get("article_id", "")), str(digest)))
        return result

    def add(self, document: Document) -> None:
        uploaded = self._client.files.create(
            file=(document.name, document.content.encode("utf-8")), purpose="assistants"
        )
        result = self._client.vector_stores.files.create_and_poll(
            vector_store_id=self.name,
            file_id=uploaded.id,
            attributes={"article_id": document.article_id, "digest": document.digest},
            chunking_strategy={
                "type": "static",
                "static": {
                    "max_chunk_size_tokens": CHUNK_TOKENS,
                    "chunk_overlap_tokens": OVERLAP_TOKENS,
                },
            },
        )
        if result.status != "completed":
            self.remove(uploaded.id)
            raise RuntimeError(f"indexing {result.status}: {result.last_error}")

    def remove(self, file_id: str) -> None:
        self._client.vector_stores.files.delete(vector_store_id=self.name, file_id=file_id)
        self._client.files.delete(file_id)
