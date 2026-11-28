#!/usr/bin/env python3
"""Part D3: Summarize Traces over a time window (paper 3.2.3, 5.1).

Reports:
1. Top-1 retrieval similarity distribution (min, mean, p50, p95, max)
2. Abstention rate (%)
3. Cache hit rate (%)
4. p95 latency per stage (retrieval_ms, generation_ms, guardrail_ms, total_ms)
5. Number of injection attempts flagged

Usage:
    python scripts/summarize_traces.py
    python scripts/summarize_traces.py --hours 24
"""

from __future__ import annotations

import argparse
import datetime
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRACES_FILE = ROOT / "traces" / "traces.jsonl"


def percentile(data: list[float], pct: float) -> float:
    if not data:
        return 0.0
    data_sorted = sorted(data)
    idx = int(math.ceil(pct * len(data_sorted))) - 1
    idx = max(0, min(idx, len(data_sorted) - 1))
    return data_sorted[idx]


def summarize(traces: list[dict], window_hours: float | None = None) -> dict:
    if not traces:
        return {}

    now = datetime.datetime.now(datetime.timezone.utc)
    filtered = []
    for t in traces:
        ts_str = t.get("timestamp")
        if not ts_str:
            continue
        try:
            ts = datetime.datetime.fromisoformat(ts_str)
            if ts.tzinfo is None:
                ts = ts.replace(tzinfo=datetime.timezone.utc)
            if window_hours is not None:
                delta_h = (now - ts).total_seconds() / 3600.0
                if delta_h > window_hours:
                    continue
            filtered.append(t)
        except Exception:
            filtered.append(t)

    if not filtered:
        filtered = traces

    total_queries = len(filtered)
    top1_scores: list[float] = []
    abstentions = 0
    cache_hits = 0
    injections_flagged = 0

    stage_latencies: dict[str, list[float]] = {
        "guardrail_ms": [],
        "retrieval_ms": [],
        "generation_ms": [],
        "total_ms": [],
    }

    for t in filtered:
        # Cache
        if t.get("cache_hit"):
            cache_hits += 1

        # Abstention
        resp = t.get("response", "").lower()
        if "do not contain information" in resp or "blocked:" in resp or "cannot find relevant" in resp:
            abstentions += 1

        # Injections
        for g in t.get("guardrail_actions", []):
            if g.get("status") in ("FLAGGED", "BLOCKED"):
                injections_flagged += 1

        # Top-1 score
        chunks = t.get("retrieved_chunks", [])
        if chunks:
            top1_scores.append(float(chunks[0].get("score", 0.0)))

        # Latencies
        lats = t.get("latency_per_stage", {})
        for stage, ms in lats.items():
            if stage in stage_latencies:
                stage_latencies[stage].append(float(ms))

    # Top-1 distribution
    top1_scores.sort()
    top1_dist = {
        "count": len(top1_scores),
        "min": round(min(top1_scores), 4) if top1_scores else 0.0,
        "mean": round(sum(top1_scores) / len(top1_scores), 4) if top1_scores else 0.0,
        "p50": round(percentile(top1_scores, 0.50), 4) if top1_scores else 0.0,
        "p95": round(percentile(top1_scores, 0.95), 4) if top1_scores else 0.0,
        "max": round(max(top1_scores), 4) if top1_scores else 0.0,
    }

    # p95 per stage
    p95_per_stage = {
        stage: round(percentile(vals, 0.95), 2) for stage, vals in stage_latencies.items() if vals
    }

    return {
        "window_hours": window_hours or "ALL",
        "total_queries": total_queries,
        "top1_similarity_distribution": top1_dist,
        "abstention_rate_pct": round((abstentions / total_queries) * 100.0, 2) if total_queries else 0.0,
        "cache_hit_rate_pct": round((cache_hits / total_queries) * 100.0, 2) if total_queries else 0.0,
        "p95_latency_per_stage_ms": p95_per_stage,
        "injection_attempts_flagged": injections_flagged,
    }


def print_summary_table(s: dict) -> None:
    print("\n" + "=" * 76)
    print("           RAHBAR RAGOps: QUERY TRACE LOG METRICS SUMMARY           ")
    print("=" * 76)
    print(f"Time Window:              {s.get('window_hours')} hours")
    print(f"Total Queries Traced:     {s.get('total_queries')}")
    print(f"Cache Hit Rate:           {s.get('cache_hit_rate_pct')}%")
    print(f"Abstention Rate:          {s.get('abstention_rate_pct')}%")
    print(f"Injection Attempts:       {s.get('injection_attempts_flagged')} flagged")
    print("-" * 76)

    print("TOP-1 RETRIEVAL SIMILARITY DISTRIBUTION:")
    dist = s.get("top1_similarity_distribution", {})
    print(f"  Min:  {dist.get('min'):.4f}  |  Mean: {dist.get('mean'):.4f}  |  p50:  {dist.get('p50'):.4f}")
    print(f"  p95:  {dist.get('p95'):.4f}  |  Max:  {dist.get('max'):.4f}")
    print("-" * 76)

    print("P95 LATENCY BREAKDOWN PER STAGE:")
    p95_stages = s.get("p95_latency_per_stage_ms", {})
    for stage, ms in p95_stages.items():
        print(f"  {stage:<20}: {ms:>8.2f} ms")
    print("=" * 76 + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Part D3: Trace Log Summarizer")
    parser.add_argument("--hours", type=float, default=None, help="Time window in hours")
    args = parser.parse_args()

    if not TRACES_FILE.exists():
        sys.exit(f"Traces log file not found at {TRACES_FILE}")

    records = [json.loads(l) for l in TRACES_FILE.read_text(encoding="utf-8").splitlines() if l.strip()]
    summary_data = summarize(records, window_hours=args.hours)
    print_summary_table(summary_data)


if __name__ == "__main__":
    main()
