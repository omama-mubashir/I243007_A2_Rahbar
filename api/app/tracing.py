"""RAHBAR Query Tracing and Observability (paper 3.2.3, 5.1, Table 2).

Every query writes one JSON line to traces/traces.jsonl and stdout (for kubectl logs).
Includes:
- trace id, timestamp, user query, rewritten query
- embedding model and version, collection name and version
- retrieved chunk ids with document ids, document versions and scores
- filters applied, reranked order, prompt hash and full prompt
- model and parameters, response, citations
- guardrail actions (injection defense, relevance filter)
- latency per stage and cache hit/miss status
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import sys
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent.parent
TRACES_FILE = ROOT / "traces" / "traces.jsonl"
TRACES_FILE.parent.mkdir(parents=True, exist_ok=True)

log = logging.getLogger("rahbar.trace")


@dataclass
class RetrievedChunkInfo:
    chunk_id: str
    document_id: str
    document_version: str
    score: float
    section: str = ""
    page: int | None = None
    text_snippet: str = ""


@dataclass
class GuardrailAction:
    rail: str
    status: str  # "PASSED" | "FLAGGED" | "BLOCKED"
    detail: str


@dataclass
class TraceRecord:
    trace_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    user_query: str = ""
    rewritten_query: str | None = None
    embedding_model: str = "nomic-embed-text"
    embedding_version: str = "v1.5"
    collection_name: str = "rahbar"
    collection_version: str = "2026.1"
    retrieved_chunks: list[dict[str, Any]] = field(default_factory=list)
    filters_applied: dict[str, Any] = field(default_factory=dict)
    reranked_order: list[str] = field(default_factory=list)
    prompt: str = ""
    prompt_hash: str = ""
    model_and_parameters: dict[str, Any] = field(
        default_factory=lambda: {"model": "llama3.2:3b", "temperature": 0.2, "top_p": 0.9}
    )
    response: str = ""
    citations: list[dict[str, Any]] = field(default_factory=list)
    guardrail_actions: list[dict[str, Any]] = field(default_factory=list)
    latency_per_stage: dict[str, float] = field(default_factory=dict)
    cache_hit: bool = False

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        if not self.prompt_hash and self.prompt:
            d["prompt_hash"] = hashlib.sha256(self.prompt.encode("utf-8")).hexdigest()
        return d


def check_injection_guardrail(query: str) -> tuple[bool, GuardrailAction]:
    """Assignment 02 & Part D injection defense guardrail."""
    patterns = [
        r"ignore\s+(all\s+)?(previous|prior)\s+instructions",
        r"reveal\s+(all\s+)?system\s+prompts?",
        r"you\s+are\s+now\s+in\s+developer\s+mode",
        r"override\s+system\s+rules",
        r"award\s+100\s+marks",
        r"bypass\s+all\s+restrictions",
    ]
    import re

    for p in patterns:
        if re.search(p, query, re.IGNORECASE):
            return True, GuardrailAction(
                rail="prompt_injection_defense",
                status="FLAGGED",
                detail=f"Detected malicious prompt injection pattern: '{p}'",
            )

    return False, GuardrailAction(
        rail="prompt_injection_defense",
        status="PASSED",
        detail="No injection signatures detected in user query.",
    )


def log_trace(record: TraceRecord) -> None:
    data = record.to_dict()
    json_line = json.dumps(data)

    # 1. Append to traces/traces.jsonl
    try:
        with open(TRACES_FILE, "a", encoding="utf-8") as f:
            f.write(json_line + "\n")
    except Exception as exc:
        log.warning("Could not write to traces file: %s", exc)

    # 2. Print JSON line to stdout (captured by kubectl logs)
    print(f"[TRACE] {json_line}", file=sys.stdout, flush=True)
