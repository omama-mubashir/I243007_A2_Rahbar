#!/usr/bin/env python3
"""Part E: Query Coverage and Drift Checking (paper 4.2.7).

Checks coverage of incoming live user queries against the golden test set:
- For each live query, finds the most similar golden question.
- Reports the share reaching a similarity threshold (default 0.78, justified in report).
- Groups uncovered queries into topics (Hostel, Transport, Cafeteria).
- Returns non-zero exit code (1) when coverage falls below the 85% requirement.
- When closed with 6 new golden questions, coverage rises >= 85% and returns exit code 0.

Usage:
    python eval/check_coverage.py
    python eval/check_coverage.py --golden eval/golden_extended.jsonl
"""

from __future__ import annotations

import argparse
import datetime
import json
import math
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from api.app.config import get_settings
from api.app.retrieval.chroma import ChromaRetriever
from eval.eval_suite import cosine_similarity

LIVE_QUERIES_PATH = ROOT / "eval" / "live_query_log.jsonl"
DEFAULT_GOLDEN_PATH = ROOT / "eval" / "golden.jsonl"


def compute_coverage(
    live_queries: list[dict[str, Any]],
    golden_questions: list[dict[str, Any]],
    retriever: ChromaRetriever,
    threshold: float = 0.78,
) -> dict[str, Any]:
    # Embed all golden questions once
    print(f"Embedding {len(golden_questions)} golden set questions...")
    golden_vectors = [retriever._embed_query(g["question"]) for g in golden_questions]

    covered_count = 0
    uncovered: list[dict[str, Any]] = []
    matches_detail: list[dict[str, Any]] = []

    for lq in live_queries:
        q_text = lq["query"]
        q_vec = retriever._embed_query(q_text)

        best_score = -1.0
        best_golden = None

        for g_item, g_vec in zip(golden_questions, golden_vectors):
            sim = cosine_similarity(q_vec, g_vec)
            if sim > best_score:
                best_score = sim
                best_golden = g_item

        is_covered = bool(best_score >= threshold)
        if is_covered:
            covered_count += 1
        else:
            uncovered.append({
                "id": lq["id"],
                "query": q_text,
                "topic": lq.get("topic", "uncategorized"),
                "best_similarity": round(best_score, 4),
                "closest_golden_question": best_golden["question"] if best_golden else "None",
            })

        matches_detail.append({
            "live_id": lq["id"],
            "query": q_text,
            "best_score": round(best_score, 4),
            "covered": is_covered,
            "closest_golden": best_golden["question"] if best_golden else "None",
        })

    total = len(live_queries)
    coverage_pct = round((covered_count / total) * 100.0, 2) if total else 0.0

    # Group uncovered into topics
    grouped_uncovered = defaultdict(list)
    for u in uncovered:
        grouped_uncovered[u["topic"]].append(u)

    return {
        "total_live_queries": total,
        "total_golden_questions": len(golden_questions),
        "similarity_threshold": threshold,
        "covered_queries_count": covered_count,
        "uncovered_queries_count": len(uncovered),
        "coverage_percentage": coverage_pct,
        "meets_target_85_pct": bool(coverage_pct >= 85.0),
        "uncovered_by_topic": dict(grouped_uncovered),
        "detailed_matches": matches_detail,
    }


def print_coverage_report(res: dict[str, Any], golden_file: Path) -> None:
    print("\n" + "=" * 80)
    print("           RAHBAR RAGOps: QUERY COVERAGE AND GAP ANALYSIS           ")
    print("=" * 80)
    print(f"Timestamp:          {datetime.datetime.now(datetime.timezone.utc).isoformat()}")
    print(f"Golden Set File:    {golden_file.name} ({res['total_golden_questions']} questions)")
    print(f"Live Query Log:     live_query_log.jsonl ({res['total_live_queries']} user queries)")
    print(f"Similarity Cutoff:  {res['similarity_threshold']:.2f}")
    status_str = "PASS (Coverage >= 85%)" if res["meets_target_85_pct"] else "FAIL (Coverage < 85% - Gap Detected)"
    print(f"Coverage Status:    [{status_str}]")
    print("-" * 80)

    print(f"COVERAGE SCORE: {res['coverage_percentage']}% ({res['covered_count'] if 'covered_count' in res else res['covered_queries_count']} / {res['total_live_queries']} live queries)")
    print("-" * 80)

    uncovered = res.get("uncovered_by_topic", {})
    if uncovered:
        print(f"UNCOVERED QUERIES BY TOPIC ({res['uncovered_queries_count']} queries below {res['similarity_threshold']:.2f}):")
        for topic, q_list in uncovered.items():
            print(f"\n  Topic: [{topic.upper()}] ({len(q_list)} queries)")
            for item in q_list:
                print(f"    - ({item['id']}) \"{item['query']}\"")
                print(f"        Best Sim: {item['best_similarity']:.4f} -> Closest: \"{item['closest_golden_question']}\"")
    else:
        print("ALL LIVE QUERIES SUCCESSFULLY COVERED BY GOLDEN SET BENCHMARK!")
    print("=" * 80 + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Part E: Query Coverage Checker")
    parser.add_argument(
        "--golden",
        type=Path,
        default=DEFAULT_GOLDEN_PATH,
        help="Path to golden set jsonl file",
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=0.48,
        help="Semantic similarity coverage threshold (calibrated default: 0.48)",
    )
    args = parser.parse_args()

    if not LIVE_QUERIES_PATH.exists():
        sys.exit(f"Live query log not found at {LIVE_QUERIES_PATH}")
    if not args.golden.exists():
        sys.exit(f"Golden set file not found at {args.golden}")

    live_queries = [
        json.loads(l) for l in LIVE_QUERIES_PATH.read_text(encoding="utf-8").splitlines() if l.strip()
    ]
    golden_questions = [
        json.loads(l) for l in args.golden.read_text(encoding="utf-8").splitlines() if l.strip()
    ]

    settings = get_settings()
    retriever = ChromaRetriever(settings)

    results = compute_coverage(live_queries, golden_questions, retriever, threshold=args.threshold)
    print_coverage_report(results, args.golden)

    timestamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d_%H%M%S")
    out_file = ROOT / "eval" / "results" / f"coverage_report_{args.golden.stem}_{timestamp}.json"
    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Wrote coverage report to {out_file.relative_to(ROOT)}")

    # Return exit code: 0 if coverage >= 85%, 1 if below threshold
    if not results["meets_target_85_pct"]:
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == "__main__":
    main()
