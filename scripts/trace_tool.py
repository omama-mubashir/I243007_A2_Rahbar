#!/usr/bin/env python3
"""Part D2: Trace Tool (paper 3.2.3, 5.1).

Rebuilds and inspects the exact context and prompt that produced an answer for a given trace_id:
    python scripts/trace_tool.py <trace_id>
    python scripts/trace_tool.py --latest
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRACES_FILE = ROOT / "traces" / "traces.jsonl"


def print_trace(trace: dict) -> None:
    print("\n" + "=" * 80)
    print(f"                       RAHBAR QUERY TRACE RECORD                       ")
    print("=" * 80)
    print(f"Trace ID:            {trace.get('trace_id')}")
    print(f"Timestamp (UTC):     {trace.get('timestamp')}")
    print(f"User Query:          {trace.get('user_query')}")
    print(f"Rewritten Query:     {trace.get('rewritten_query') or 'None (Original Used)'}")
    print(f"Embedding Model:     {trace.get('embedding_model')} ({trace.get('embedding_version')})")
    print(f"Collection:          {trace.get('collection_name')} ({trace.get('collection_version')})")
    print(f"Filters Applied:     {json.dumps(trace.get('filters_applied', {}))}")
    print(f"Cache Hit:           {trace.get('cache_hit')}")
    print("-" * 80)

    print("GUARDRAIL ACTIONS:")
    guardrails = trace.get("guardrail_actions") or []
    if guardrails:
        for g in guardrails:
            print(f"  [{g.get('status')}] {g.get('rail')}: {g.get('detail')}")
    else:
        print("  No guardrail actions recorded.")
    print("-" * 80)

    print("STAGE LATENCIES:")
    latencies = trace.get("latency_per_stage") or {}
    for stage, ms in latencies.items():
        print(f"  {stage:<18}: {ms:.2f} ms")
    print("-" * 80)

    print(f"RETRIEVED CHUNKS ({len(trace.get('retrieved_chunks', []))} chunks):")
    for idx, c in enumerate(trace.get("retrieved_chunks", []), start=1):
        score = c.get("score", 0.0)
        doc = c.get("document_id", "unknown")
        sec = c.get("section", "General")
        page = c.get("page", "?")
        cid = c.get("chunk_id", "")
        snip = c.get("text_snippet", "")
        print(f"  [{idx}] {cid} | Score: {score:.4f} | Doc: {doc} (p.{page}, {sec})")
        if snip:
            print(f"      Excerpt: {snip}...")
    print("-" * 80)

    print("EXACT RECONSTRUCTED PROMPT SENT TO MODEL:")
    prompt = trace.get("prompt") or ""
    print(prompt.strip() if prompt else "  [No prompt text recorded]")
    print(f"Prompt SHA-256 Hash: {trace.get('prompt_hash')}")
    print("-" * 80)

    print("GENERATED RESPONSE:")
    print(f"  {trace.get('response')}")
    print(f"CITATIONS ({len(trace.get('citations', []))}):")
    for cit in trace.get("citations", []):
        print(f"  - {cit.get('source')} (Section: {cit.get('section')}, Page: {cit.get('page')})")
    print("=" * 80 + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Part D2: RAHBAR Trace Inspection Tool")
    parser.add_argument("trace_id", nargs="?", help="Trace UUID to look up")
    parser.add_argument("--latest", action="store_true", help="Inspect the most recent trace in the log")
    args = parser.parse_args()

    if not TRACES_FILE.exists():
        sys.exit(f"Traces log file not found at {TRACES_FILE}")

    lines = [line.strip() for line in TRACES_FILE.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not lines:
        sys.exit("Traces log is empty. Execute queries to populate traces.")

    if args.latest or not args.trace_id:
        record = json.loads(lines[-1])
        print_trace(record)
        return

    # Look up by ID
    target_id = args.trace_id.strip()
    found = None
    for line in reversed(lines):
        rec = json.loads(line)
        if rec.get("trace_id") == target_id or rec.get("trace_id", "").startswith(target_id):
            found = rec
            break

    if not found:
        sys.exit(f"No trace found with ID: {target_id}")

    print_trace(found)


if __name__ == "__main__":
    main()
