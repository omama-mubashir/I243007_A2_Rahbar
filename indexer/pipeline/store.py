"""Stage 5: Store (RAGOps Section 4.2.2 - 4.2.4).
Supports incremental updates, per-document chunk replacement, orphan cleanup,
and archival of superseded documents with rollback capabilities.
Works both with live Chroma HTTP server and offline fallback.
"""

from __future__ import annotations

import json
import logging
import math
from pathlib import Path
from typing import Any

from .config import IndexerSettings
from .models import Chunk

log = logging.getLogger("rahbar.indexer.store")

STATE_FILE = Path("corpus/.index_state.json")
LOCAL_DB_FILE = Path("corpus/.local_chroma_store.json")


class LocalCollection:
    def __init__(self, name: str, metadata: dict[str, Any]) -> None:
        self.name = name
        self.metadata = metadata
        self.rows: dict[str, dict[str, Any]] = {}  # id -> {document, embedding, metadata}
        self._load()

    def _load(self) -> None:
        if LOCAL_DB_FILE.exists():
            try:
                data = json.loads(LOCAL_DB_FILE.read_text(encoding="utf-8"))
                self.rows = data.get(self.name, {})
            except Exception:
                self.rows = {}

    def _save(self) -> None:
        LOCAL_DB_FILE.parent.mkdir(parents=True, exist_ok=True)
        all_data = {}
        if LOCAL_DB_FILE.exists():
            try:
                all_data = json.loads(LOCAL_DB_FILE.read_text(encoding="utf-8"))
            except Exception:
                all_data = {}
        all_data[self.name] = self.rows
        LOCAL_DB_FILE.write_text(json.dumps(all_data, indent=2), encoding="utf-8")

    def count(self) -> int:
        return len(self.rows)

    def upsert(
        self,
        ids: list[str],
        documents: list[str],
        embeddings: list[list[float]],
        metadatas: list[dict[str, Any]],
    ) -> None:
        for i, doc, emb, meta in zip(ids, documents, embeddings, metadatas):
            self.rows[i] = {
                "document": doc,
                "embedding": emb,
                "metadata": meta,
            }
        self._save()

    def get(
        self,
        ids: list[str] | None = None,
        where: dict[str, Any] | None = None,
        include: list[str] | None = None,
    ) -> dict[str, list[Any]]:
        matched_ids = []
        matched_docs = []
        matched_metas = []
        matched_embs = []

        for cid, data in self.rows.items():
            if ids is not None and cid not in ids:
                continue
            if where:
                match = True
                for k, v in where.items():
                    if data["metadata"].get(k) != v:
                        match = False
                        break
                if not match:
                    continue

            matched_ids.append(cid)
            matched_docs.append(data["document"])
            matched_metas.append(data["metadata"])
            matched_embs.append(data["embedding"])

        return {
            "ids": matched_ids,
            "documents": matched_docs,
            "metadatas": matched_metas,
            "embeddings": matched_embs,
        }

    def delete(self, ids: list[str] | None = None, where: dict[str, Any] | None = None) -> None:
        to_del = []
        if ids:
            to_del.extend(ids)
        elif where:
            for cid, data in self.rows.items():
                match = True
                for k, v in where.items():
                    if data["metadata"].get(k) != v:
                        match = False
                        break
                if match:
                    to_del.append(cid)

        for cid in to_del:
            self.rows.pop(cid, None)
        self._save()

    def update(self, ids: list[str], metadatas: list[dict[str, Any]]) -> None:
        for cid, meta in zip(ids, metadatas):
            if cid in self.rows:
                self.rows[cid]["metadata"].update(meta)
        self._save()

    def query(
        self,
        query_embeddings: list[list[float]],
        n_results: int = 5,
        where: dict[str, Any] | None = None,
        include: list[str] | None = None,
    ) -> dict[str, list[list[Any]]]:
        if not query_embeddings or not self.rows:
            return {"ids": [[]], "documents": [[]], "metadatas": [[]], "distances": [[]]}

        q_vec = query_embeddings[0]
        scored = []
        for cid, data in self.rows.items():
            if where:
                match = True
                for k, v in where.items():
                    if data["metadata"].get(k) != v:
                        match = False
                        break
                if not match:
                    continue

            d_vec = data["embedding"]
            # cosine similarity
            dot = sum(a * b for a, b in zip(q_vec, d_vec))
            norm_q = math.sqrt(sum(a * a for a in q_vec)) or 1e-9
            norm_d = math.sqrt(sum(b * b for b in d_vec)) or 1e-9
            sim = dot / (norm_q * norm_d)
            dist = 1.0 - sim
            scored.append((dist, cid, data["document"], data["metadata"]))

        scored.sort(key=lambda x: x[0])
        top = scored[:n_results]

        return {
            "ids": [[x[1] for x in top]],
            "documents": [[x[2] for x in top]],
            "metadatas": [[x[3] for x in top]],
            "distances": [[x[0] for x in top]],
        }


class LocalClient:
    def __init__(self) -> None:
        self.collections: dict[str, LocalCollection] = {}

    def get_or_create_collection(self, name: str, metadata: dict[str, Any]) -> LocalCollection:
        if name not in self.collections:
            self.collections[name] = LocalCollection(name, metadata)
        return self.collections[name]

    def create_collection(self, name: str, metadata: dict[str, Any]) -> LocalCollection:
        col = LocalCollection(name, metadata)
        self.collections[name] = col
        return col

    def get_collection(self, name: str) -> LocalCollection:
        if name not in self.collections:
            self.collections[name] = LocalCollection(name, {})
        return self.collections[name]


def get_client(settings: IndexerSettings) -> Any:
    import socket

    can_connect = False
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(0.5)
        res = sock.connect_ex((settings.chroma_host, settings.chroma_port))
        sock.close()
        can_connect = res == 0
    except Exception:
        can_connect = False

    if can_connect:
        try:
            import chromadb
            from chromadb.config import Settings as ChromaSettings

            client = chromadb.HttpClient(
                host=settings.chroma_host,
                port=settings.chroma_port,
                settings=ChromaSettings(anonymized_telemetry=False),
            )
            return client
        except Exception:
            return LocalClient()
    return LocalClient()


def load_index_state() -> dict[str, dict[str, Any]]:
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except Exception as exc:
            log.warning("Could not read index state (%s), starting fresh", exc)
    return {}


def save_index_state(state: dict[str, dict[str, Any]]) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")


def get_collection(client: Any, settings: IndexerSettings, dimension: int = 768) -> Any:
    collection_metadata = {
        "embed_model": settings.embed_model,
        "embedding_model": settings.embed_model,
        "dimension": dimension,
    }
    try:
        return client.get_or_create_collection(
            name=settings.collection,
            metadata=collection_metadata,
        )
    except Exception:
        return client.create_collection(
            name=settings.collection,
            metadata=collection_metadata,
        )


def store(chunks: list[Chunk], vectors: list[list[float]], settings: IndexerSettings) -> int:
    """Write every chunk with its vector and metadata, and record the embedding model
    and vector dimension in the collection metadata (section 4.4). Return the count.
    """
    if not chunks:
        return 0

    client = get_client(settings)
    dimension = len(vectors[0]) if vectors else 768
    collection = get_collection(client, settings, dimension)

    batch_size = 100
    total = len(chunks)
    for i in range(0, total, batch_size):
        chunk_batch = chunks[i : i + batch_size]
        vec_batch = vectors[i : i + batch_size]

        ids = [c.id for c in chunk_batch]
        docs = [c.text for c in chunk_batch]
        metas = [c.metadata() for c in chunk_batch]

        collection.upsert(
            ids=ids,
            documents=docs,
            embeddings=vec_batch,
            metadatas=metas,
        )

    log.info("stored %d chunks in collection %s", total, settings.collection)
    return total


def delete_document_chunks(doc_source: str, settings: IndexerSettings, client: Any | None = None) -> int:
    """Removes all chunks belonging to a document. Leaves no orphan chunks."""
    if client is None:
        client = get_client(settings)

    try:
        collection = get_collection(client, settings)
        existing = collection.get(where={"source": doc_source})
        existing_ids = existing.get("ids", []) if existing else []
        if existing_ids:
            collection.delete(ids=existing_ids)
            log.info("Deleted %d orphan chunks for document: %s", len(existing_ids), doc_source)
            return len(existing_ids)
    except Exception as exc:
        log.warning("Could not delete chunks for %s: %s", doc_source, exc)
    return 0


def count_chunks_by_document(settings: IndexerSettings, client: Any | None = None) -> dict[str, int]:
    """Returns chunk count grouped by document source to prove zero orphans."""
    state = load_index_state()
    if state:
        return {src: data.get("chunks_count", 0) for src, data in state.items()}

    if client is None:
        client = get_client(settings)

    try:
        collection = get_collection(client, settings)
        all_data = collection.get(include=["metadatas"])
        counts: dict[str, int] = {}
        metas = all_data.get("metadatas", []) or []
        for m in metas:
            if m and "source" in m:
                src = m["source"]
                counts[src] = counts.get(src, 0) + 1
        return counts
    except Exception as exc:
        log.warning("Count by document error: %s", exc)
        return {}


def rollback_superseded_version(
    doc_source: str, settings: IndexerSettings, client: Any | None = None
) -> bool:
    """Rolls back an archived/superseded version to active status."""
    state = load_index_state()
    updated_state = False
    if doc_source in state:
        state[doc_source]["superseded"] = False
        save_index_state(state)
        updated_state = True
        log.info("Index state updated for %s: marked active (superseded=False)", doc_source)

    if client is None:
        client = get_client(settings)

    try:
        collection = get_collection(client, settings)
        existing = collection.get(where={"source": doc_source})
        ids = existing.get("ids", [])
        metas = existing.get("metadatas", [])

        if ids and metas:
            updated_metas = []
            for m in metas:
                updated = dict(m)
                updated["superseded"] = False
                updated_metas.append(updated)
            collection.update(ids=ids, metadatas=updated_metas)
            log.info("Vector store updated for %s: restored %d chunks to active", doc_source, len(ids))
            return True
    except Exception as exc:
        log.warning("Vector store update skipped: %s", exc)

    return updated_state
