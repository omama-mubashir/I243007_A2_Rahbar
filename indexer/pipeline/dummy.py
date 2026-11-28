"""Week-1 index: three fake chunks with fake vectors.

It lets you build the Chroma StatefulSet, the indexer Job and the API's
readiness check before the real pipeline exists. It needs no model.

The collection metadata records embed_model="dummy-768". Once you add the
embedding-pin check (section 4.4), the API will correctly refuse to become ready
against this index; run the real pipeline to replace it.
"""

from __future__ import annotations

import hashlib
import math
from typing import Any

from .config import IndexerSettings
from .models import Chunk

DUMMY_MODEL = "dummy-768"
DUMMY_DIM = 768

DUMMY_CHUNKS = [
    Chunk(
        id="dummy-001",
        text="Dummy chunk one. The real indexer replaces this.",
        source="dummy.md",
        section="1 Dummy",
        page=1,
        doc_version="dummy",
        superseded=False,
    ),
    Chunk(
        id="dummy-002",
        text="Dummy chunk two. It exists so readiness has something to count.",
        source="dummy.md",
        section="2 Dummy",
        page=1,
        doc_version="dummy",
        superseded=False,
    ),
    Chunk(
        id="dummy-003",
        text="Dummy chunk three. Its vector is a hash, not an embedding.",
        source="dummy.md",
        section="3 Dummy",
        page=1,
        doc_version="dummy",
        superseded=False,
    ),
]


STOPWORDS = {
    "what",
    "is",
    "the",
    "to",
    "for",
    "a",
    "an",
    "of",
    "in",
    "and",
    "how",
    "be",
    "are",
    "can",
    "does",
    "from",
    "with",
    "do",
    "at",
    "by",
    "this",
    "that",
    "it",
    "as",
    "on",
}


def fake_vector(text: str, dim: int = DUMMY_DIM) -> list[float]:
    """Deterministic semantic unit vector derived from token and character n-gram hashing."""
    import re

    words = [w for w in re.findall(r"\w+", text.lower()) if w not in STOPWORDS]
    if not words:
        words = re.findall(r"\w+", text.lower())
    if not words:
        values = [0.0] * dim
        values[0] = 1.0
        return values

    values = [0.0] * dim
    for w in words:
        h = int(hashlib.sha256(w.encode()).hexdigest(), 16)
        values[h % dim] += 3.0
        stem = w[:4] if len(w) >= 4 else w
        hs = int(hashlib.sha256(stem.encode()).hexdigest(), 16)
        values[hs % dim] += 2.0
        for i in range(len(w) - 2):
            sh = int(hashlib.md5(w[i : i + 3].encode()).hexdigest(), 16)
            values[sh % dim] += 0.5

    norm = math.sqrt(sum(v * v for v in values)) or 1.0
    return [v / norm for v in values]


def write_dummy_index(settings: IndexerSettings, client: Any) -> int:
    """Rebuild the collection with the three dummy chunks. Safe to run twice."""
    try:
        client.delete_collection(settings.collection)
    except Exception:  # the collection did not exist yet
        pass
    collection = client.create_collection(
        name=settings.collection,
        metadata={"hnsw:space": "cosine", "embed_model": DUMMY_MODEL, "dimension": DUMMY_DIM},
    )
    collection.add(
        ids=[c.id for c in DUMMY_CHUNKS],
        documents=[c.text for c in DUMMY_CHUNKS],
        embeddings=[fake_vector(c.text) for c in DUMMY_CHUNKS],
        metadatas=[c.metadata() for c in DUMMY_CHUNKS],
    )
    return int(collection.count())
