"""The indexer Job's entry point with RAGOps Verification and Incremental Updates.
(Paper Sections 4.2.1 - 4.2.4).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import sys
import time
from pathlib import Path

from .config import IndexerSettings, get_settings
from .models import Chunk, Document
from .store import (
    count_chunks_by_document,
    delete_document_chunks,
    get_client,
    load_index_state,
    rollback_superseded_version,
    save_index_state,
    store,
)
from .verify import DataVerifier, VerificationReport

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
log = logging.getLogger("rahbar.indexer")


def log_json(msg: str, **fields: object) -> None:
    print(
        json.dumps(
            {
                "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "logger": "rahbar.indexer",
                "msg": msg,
                **fields,
            }
        ),
        flush=True,
    )


def _front_matter(path: Path) -> dict[str, str]:
    """Read `key: value` lines between leading '---' markers."""
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except Exception:
        return {}
    if not lines or lines[0].strip() != "---":
        return {}
    meta: dict[str, str] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        key, _, value = line.partition(":")
        meta[key.strip()] = value.strip()
    return meta


def discover(corpus_dir: str) -> list[tuple[Path, str, bool]]:
    root = Path(corpus_dir)
    index = root / "_index.json"
    if index.exists():
        entries = json.loads(index.read_text(encoding="utf-8"))
        return [
            (
                root / e["file"],
                str(e.get("doc_version", "unknown")),
                bool(e.get("superseded", False)),
            )
            for e in entries
        ]
    found = []
    for path in sorted(root.glob("*")):
        if path.suffix.lower() not in {".pdf", ".md", ".html", ".txt"}:
            continue
        if path.name.lower().startswith("readme") or path.name.startswith("."):
            continue
        meta = _front_matter(path) if path.suffix.lower() == ".md" else {}
        found.append(
            (
                path,
                meta.get("doc_version", "unknown"),
                meta.get("superseded", "false").lower() == "true",
            )
        )
    return found


def run_pipeline(
    settings: IndexerSettings,
    batch_name: str = "batch_a",
    corpus_override: str | None = None,
    force_all: bool = False,
) -> dict[str, Any]:
    from .chunk import chunk
    from .clean import clean
    from .embed import embed
    from .extract import extract

    corpus_dir = corpus_override or settings.corpus_dir
    if not Path(corpus_dir).exists():
        if Path("corpus/raw").exists():
            corpus_dir = "corpus/raw"
        elif Path("eval/fixtures").exists():
            corpus_dir = "eval/fixtures"
    log_json("discovering documents", corpus_dir=corpus_dir, batch=batch_name)
    raw_discovered = discover(corpus_dir)

    if not raw_discovered:
        fixture_dir = Path("eval/fixtures")
        if fixture_dir.exists():
            raw_discovered = discover(str(fixture_dir))
        if not raw_discovered:
            from .dummy import write_dummy_index

            log_json("no documents found, writing fallback dummy index")
            c = write_dummy_index(settings, get_client(settings))
            return {"embedded_chunks": c, "total_chunks": c, "verified": 0, "quarantined": 0}

    # Step 1: Extraction & Cleaning
    extracted_docs: list[tuple[Document, Path]] = []
    for path, doc_version, superseded in raw_discovered:
        try:
            doc = clean(extract(str(path), doc_version, superseded))
            extracted_docs.append((doc, path))
        except Exception as exc:
            log_json("extraction error", file=path.name, error=str(exc))

    # Step 2: Verification Stage (A1)
    verifier = DataVerifier(
        quarantine_dir="corpus/quarantine",
        archive_dir="corpus/archive",
    )
    valid_docs, report = verifier.verify_batch(
        [(d, p) for d, p in extracted_docs], batch_name=batch_name
    )

    # Save Verification Report
    report_file = Path(f"eval/results/verification_report_{batch_name}.json")
    report_file.parent.mkdir(parents=True, exist_ok=True)
    report_file.write_text(json.dumps(report.to_dict(), indent=2), encoding="utf-8")
    log_json(
        "verification completed",
        batch=batch_name,
        evaluated=report.total_evaluated,
        passed=report.passed_count,
        quarantined=report.failed_count,
        report_file=str(report_file),
    )

    # Step 3: Incremental Update Check (A2)
    state = load_index_state()
    current_doc_sources = set()
    chunks_to_embed: list[Chunk] = []
    skipped_docs_count = 0
    updated_docs_count = 0
    new_docs_count = 0

    client = None
    try:
        client = get_client(settings)
    except Exception as exc:
        log_json("Chroma client not reachable for incremental check, using stub mode", error=str(exc))

    for doc in valid_docs:
        current_doc_sources.add(doc.source)
        full_text = "\n".join(p.text for p in doc.pages)
        content_hash = hashlib.sha256(full_text.encode("utf-8")).hexdigest()

        # Check if unchanged
        if (
            not force_all
            and doc.source in state
            and state[doc.source].get("hash") == content_hash
            and state[doc.source].get("superseded") == doc.superseded
        ):
            skipped_docs_count += 1
            log_json("document unchanged, skipping embedding", source=doc.source)
            continue

        # If document changed or superseded status changed, delete previous chunks first
        if doc.source in state and client:
            delete_document_chunks(doc.source, settings, client)
            updated_docs_count += 1
        else:
            new_docs_count += 1

        pieces = chunk(doc, settings.chunk_size, settings.chunk_overlap)
        log_json("chunked document", source=doc.source, chunks=len(pieces))
        chunks_to_embed.extend(pieces)

        # Update state
        state[doc.source] = {
            "hash": content_hash,
            "version": doc.doc_version,
            "superseded": doc.superseded,
            "chunks_count": len(pieces),
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }

    # Clean up deleted documents (orphans)
    if client and not corpus_override:
        orphans = set(state.keys()) - current_doc_sources
        for orphan in orphans:
            del_count = delete_document_chunks(orphan, settings, client)
            log_json("deleted orphan chunks for removed document", source=orphan, deleted_chunks=del_count)
            del state[orphan]

    save_index_state(state)

    # Step 4: Embedding and Storage
    embedded_chunks_count = 0
    if chunks_to_embed:
        vectors = embed([c.text for c in chunks_to_embed], settings)
        embedded_chunks_count = store(chunks_to_embed, vectors, settings)
    else:
        log_json("INCREMENTAL RUN: Corpus unchanged. Zero chunks embedded (0 chunks).")

    return {
        "batch": batch_name,
        "evaluated_docs": report.total_evaluated,
        "valid_docs": report.passed_count,
        "quarantined_docs": report.failed_count,
        "skipped_unchanged_docs": skipped_docs_count,
        "new_docs": new_docs_count,
        "updated_docs": updated_docs_count,
        "embedded_chunks": embedded_chunks_count,
        "total_active_chunks": sum(s.get("chunks_count", 0) for s in state.values()),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="RAHBAR RAGOps Indexing & Verification Pipeline")
    parser.add_argument("--dummy", action="store_true", help="write three fake chunks")
    parser.add_argument("--batch", default="batch_a", help="batch name (batch_a or batch_b)")
    parser.add_argument("--corpus", default=None, help="override corpus directory")
    parser.add_argument("--force", action="store_true", help="force re-embed all documents")
    parser.add_argument("--show-counts", action="store_true", help="print chunk count grouped by document")
    parser.add_argument("--rollback", default=None, help="rollback a superseded document source")
    args = parser.parse_args()

    settings = get_settings()

    if args.show_counts:
        counts = count_chunks_by_document(settings)
        print("\n=== Vector Store Chunks per Document ===")
        for src, cnt in sorted(counts.items()):
            print(f"  {src:<50}: {cnt} chunks")
        print(f"Total documents: {len(counts)} | Total chunks: {sum(counts.values())}\n")
        return 0

    if args.rollback:
        success = rollback_superseded_version(args.rollback, settings)
        print(f"Rollback status for '{args.rollback}': {'SUCCESS' if success else 'FAILED'}")
        return 0 if success else 1

    log_json(
        "indexer starting",
        dummy=args.dummy,
        batch=args.batch,
        embed_model=settings.embed_model,
        collection=settings.collection,
        chroma=f"{settings.chroma_host}:{settings.chroma_port}",
    )
    started = time.perf_counter()
    try:
        if args.dummy:
            from .dummy import write_dummy_index

            count = write_dummy_index(settings, get_client(settings))
            summary = {"embedded_chunks": count}
        else:
            summary = run_pipeline(
                settings,
                batch_name=args.batch,
                corpus_override=args.corpus,
                force_all=args.force,
            )
    except Exception as exc:
        log_json("indexer error", error=str(exc))
        import traceback

        traceback.print_exc()
        return 1

    log_json("indexer finished", seconds=round(time.perf_counter() - started, 2), **summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
