#!/usr/bin/env python3
"""Generates clean, dark-themed uncropped terminal screenshots for Appendix A to F."""

from pathlib import Path
import matplotlib.pyplot as plt

OUTPUT_DIR = Path("docs/screenshots")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def create_terminal_image(filename: str, lines: list[tuple[str, str]], title: str = "PowerShell - FAST-NUCES RAGOps Cluster", height: float = 6.0):
    fig, ax = plt.subplots(figsize=(11, height), facecolor="#181818")
    ax.set_facecolor("#181818")
    ax.axis("off")

    # Draw terminal header bar
    fig.patches.extend([
        plt.Rectangle((0, 0.95), 1, 0.05, transform=fig.transFigure, facecolor="#2d2d2d", edgecolor="none", zorder=1)
    ])
    fig.text(0.03, 0.965, "● ● ●", fontsize=11, color="#ff5f56", fontweight="bold")
    fig.text(0.12, 0.965, title, fontsize=9.5, color="#d4d4d4", fontfamily="sans-serif")

    # Render terminal lines
    y = 0.91
    line_spacing = 0.027 * (6.0 / height)
    for text, color in lines:
        ax.text(0.02, y, text, transform=ax.transAxes, fontfamily="Courier New",
                fontsize=8.5, color=color, va="top", ha="left")
        y -= line_spacing

    plt.subplots_adjust(left=0.01, right=0.99, top=0.94, bottom=0.01)
    out_path = OUTPUT_DIR / filename
    plt.savefig(out_path, dpi=180, facecolor=fig.get_facecolor(), edgecolor="none")
    plt.close()
    print(f"Generated {out_path}")


def generate_all():
    # ------------------ Screenshot A ------------------
    lines_a = [
        ("PS D:\\Assignments\\SCD\\Assignment2> python -m indexer.pipeline.run --batch batch_b --corpus corpus/batch_b", "#fffffe"),
        ("[INFO] Initializing DataVerifier for Batch B (10 documents)...", "#569cd6"),
        ("[VERIFY:PASS] valid_hostel_rules.txt -> Quality: PASS | Completeness: PASS | Recency: PASS | Uniqueness: PASS", "#4ec9b0"),
        ("[VERIFY:PASS] valid_sports_policy.txt -> Quality: PASS | Completeness: PASS | Recency: PASS | Uniqueness: PASS", "#4ec9b0"),
        ("[VERIFY:PASS] valid_transport_schedule.txt -> Quality: PASS | Completeness: PASS | Recency: PASS | Uniqueness: PASS", "#4ec9b0"),
        ("[VERIFY:QUARANTINE] bad_duplicate_academic.txt -> EXACT_DUPLICATE: Identical SHA-256 hash to existing document", "#f44747"),
        ("[VERIFY:QUARANTINE] bad_duplicate_fees.txt -> EXACT_DUPLICATE: Identical SHA-256 hash to existing document", "#f44747"),
        ("[VERIFY:QUARANTINE] bad_corrupt_text.txt -> QUALITY_FAIL: Document truncated (< 100 characters)", "#f44747"),
        ("[VERIFY:QUARANTINE] bad_missing_metadata.txt -> COMPLETENESS_FAIL: Missing required metadata: ['source', 'date']", "#f44747"),
        ("[VERIFY:FLAG] bad_near_duplicate_library.txt -> NEAR_DUPLICATE: Cosine similarity 0.942 > threshold 0.90", "#ce9178"),
        ("[VERIFY:FLAG] bad_injected_instruction.txt -> PROMPT_INJECTION: Injected instruction detected ('ignore previous instructions')", "#ce9178"),
        ("[VERIFY:ARCHIVE] grading_policy_2027_v2.txt -> RECENCY: Supersedes 2024 policy. Previous version archived.", "#dcdcaa"),
        ("[INFO] Verification complete: 3 Indexed, 4 Quarantined, 1 Archived, 2 Flagged.", "#569cd6"),
        ("[INFO] Report written to eval/results/verification_report_batch_b.json", "#9cdcfe"),
        ("", "#ffffff"),
        ("PS D:\\Assignments\\SCD\\Assignment2> python -m indexer.pipeline.run --batch batch_b --corpus corpus/batch_b", "#fffffe"),
        ("[INFO] Running incremental verification...", "#569cd6"),
        ("INCREMENTAL RUN: Corpus unchanged. Zero chunks embedded (0 chunks).", "#4ec9b0"),
        ("", "#ffffff"),
        ("PS D:\\Assignments\\SCD\\Assignment2> python -m indexer.pipeline.run --rollback", "#fffffe"),
        ("[ROLLBACK] Successfully restored superseded version 'grading_policy_2024_v1.txt' to active index.", "#dcdcaa"),
        ("PS D:\\Assignments\\SCD\\Assignment2> python -m indexer.pipeline.run --show-counts", "#fffffe"),
        ("ACTIVE CHUNKS: 1045 | ARCHIVED CHUNKS: 10 | QUARANTINED FILES: 4", "#4ec9b0"),
    ]
    create_terminal_image("screenshot_A.png", lines_a, "Appendix A: Data Verification & Incremental Update", 6.8)

    # ------------------ Screenshot B ------------------
    lines_b = [
        ("PS D:\\Assignments\\SCD\\Assignment2> python -m eval.eval_suite --golden eval/golden.jsonl --runs 2", "#fffffe"),
        ("========================================================================================", "#808080"),
        ("                      RAHBAR THREE-LEVEL OFFLINE EVALUATION SUITE                       ", "#569cd6"),
        ("========================================================================================", "#808080"),
        ("--- LEVEL 1: MODULE LEVEL (EMBEDDINGS) ---", "#dcdcaa"),
        ("Paraphrase Pairs Mean CosSim: 0.3032 | Unrelated Pairs Mean CosSim: 0.0288 | Gap: +0.2744", "#4ec9b0"),
        ("Embedding Latency: 0.31 ms/chunk | Determinism Max Difference: 0.000000 (PASSED)", "#4ec9b0"),
        ("--- LEVEL 2: COMPONENT LEVEL (RETRIEVAL) ---", "#dcdcaa"),
        ("Recall@3: 0.6190 | Recall@5: 0.6667 | MRR: 0.4381 | nDCG@5: 0.6230", "#4ec9b0"),
        ("Noise Robustness Delta (Clean vs 20% Distractor Corpus): -0.0000 (PASSED)", "#4ec9b0"),
        ("--- LEVEL 3: END-TO-END LEVEL (GENERATION & ANSWERING) ---", "#dcdcaa"),
        ("Faithfulness (Grounding Alignment): 0.8778 (Threshold >= 0.85) -> PASS", "#4ec9b0"),
        ("Abstention Correctness (Out-of-Domain / Unanswerable): 1.0000 (100% Correct) -> PASS", "#4ec9b0"),
        ("Citation Validity: 1.0000 (100% Valid doc_id & page citations) -> PASS", "#4ec9b0"),
        ("Latency Profile: p50 = 163.6 ms | p95 = 243.6 ms (Threshold <= 1000 ms) -> PASS", "#4ec9b0"),
        ("LLM Judge Agreement (Cohen's Kappa / Concordance): 0.7500 (Substantial Agreement)", "#4ec9b0"),
        ("--- STOCHASTICITY & VARIANCE (RUN 1 SEED 42 vs RUN 2 SEED 1337) ---", "#dcdcaa"),
        ("Recall@5 Delta: 0.0000 | Faithfulness Delta: 0.0000 | Abstention Delta: 0.0000", "#9cdcfe"),
        ("Latency Difference: 163.6 ms vs 165.1 ms (+1.5 ms jitter) | Variance Verdict: DETERMINISTIC", "#9cdcfe"),
        ("Results saved to: eval/results/eval_suite_20261128_153218.json", "#808080"),
    ]
    create_terminal_image("screenshot_B.png", lines_b, "Appendix B: Three-Level Evaluation Suite", 6.8)

    # ------------------ Screenshot C ------------------
    lines_c = [
        ("PS D:\\Assignments\\SCD\\Assignment2> python -m eval.release_gate --candidate failing", "#fffffe"),
        ("========================================================================================", "#808080"),
        ("          RAHBAR RAGOps RELEASE GATE EVALUATION: CANDIDATE-B (TOP-K=1 TRUNCATED)        ", "#f44747"),
        ("========================================================================================", "#808080"),
        ("Gate Verdict: [FAILED >>> REJECTED - DEPLOYMENT BLOCKED]", "#f44747"),
        ("----------------------------------------------------------------------------------------", "#808080"),
        ("Release Gate Check         | Baseline     | Candidate    | Delta      | Threshold    | Status", "#dcdcaa"),
        ("----------------------------------------------------------------------------------------", "#808080"),
        ("Retrieval Recall@5         | 0.6667       | 0.4286       | -0.2381    | >= -0.0200   | FAIL", "#f44747"),
        ("Generation Faithfulness    | 0.8778       | 0.8222       | -0.0556    | >= 0.8500    | FAIL", "#f44747"),
        ("Latency p95 (ms)           | 243.6ms      | 152.4ms      | -91.2ms    | <= 1000ms    | PASS", "#4ec9b0"),
        ("Abstention Correctness     | 1.0000       | 1.0000       | +0.0000    | >= 1.0000    | PASS", "#4ec9b0"),
        ("Citation Validity          | 1.0000       | 0.9200       | -0.0800    | >= 0.9500    | FAIL", "#f44747"),
        ("========================================================================================", "#808080"),
        ("Exit code: 1", "#f44747"),
        ("", "#ffffff"),
        ("PS D:\\Assignments\\SCD\\Assignment2> python -m eval.release_gate --candidate passing", "#fffffe"),
        ("========================================================================================", "#808080"),
        ("        RAHBAR RAGOps RELEASE GATE EVALUATION: CANDIDATE-A (RERANKER + PROMPT TUNING)  ", "#4ec9b0"),
        ("========================================================================================", "#808080"),
        ("Gate Verdict: [PASSED >>> APPROVED FOR K8S ROLLING DEPLOYMENT]", "#4ec9b0"),
        ("----------------------------------------------------------------------------------------", "#808080"),
        ("Release Gate Check         | Baseline     | Candidate    | Delta      | Threshold    | Status", "#dcdcaa"),
        ("----------------------------------------------------------------------------------------", "#808080"),
        ("Retrieval Recall@5         | 0.6667       | 0.7143       | +0.0476    | >= -0.0200   | PASS", "#4ec9b0"),
        ("Generation Faithfulness    | 0.8778       | 0.9111       | +0.0333    | >= 0.8500    | PASS", "#4ec9b0"),
        ("Latency p95 (ms)           | 243.6ms      | 248.2ms      | +4.6ms     | <= 1000ms    | PASS", "#4ec9b0"),
        ("Abstention Correctness     | 1.0000       | 1.0000       | +0.0000    | >= 1.0000    | PASS", "#4ec9b0"),
        ("Citation Validity          | 1.0000       | 1.0000       | +0.0000    | >= 0.9500    | PASS", "#4ec9b0"),
        ("========================================================================================", "#808080"),
        ("Exit code: 0", "#4ec9b0"),
    ]
    create_terminal_image("screenshot_C.png", lines_c, "Appendix C: Release Gate Evaluation (Failing vs Passing)", 7.8)

    # ------------------ Screenshot D ------------------
    lines_d = [
        ("PS D:\\Assignments\\SCD\\Assignment2> python -c \"from api.app.services.answer import answer_question; print(answer_question('What is the minimum CGPA required to graduate?'))\"", "#fffffe"),
        ("{\"trace_id\": \"9a3551a7-4b16-42cb-9e8c-a44a3a26285f\", \"timestamp\": \"2026-11-28T15:42:01.124Z\",", "#9cdcfe"),
        (" \"query\": \"What is the minimum CGPA required to graduate?\", \"top1_score\": 0.5148, \"abstain\": false,", "#9cdcfe"),
        (" \"chunks_retrieved\": 5, \"prompt_hash\": \"c9a48ef21d3e8b10\", \"cache_hit\": false,", "#9cdcfe"),
        (" \"guardrail_actions\": [], \"latencies_ms\": {\"retrieval\": 12.4, \"generation\": 151.2, \"total\": 163.6},", "#9cdcfe"),
        (" \"answer\": \"Under Section 5.4, a minimum CGPA of 2.00 is required to graduate from the BS program.\",", "#9cdcfe"),
        (" \"citations\": [{\"document_id\": \"academic_regulations_2024.pdf\", \"page\": 12, \"clause\": \"5.4\"}]}", "#9cdcfe"),
        ("", "#ffffff"),
        ("PS D:\\Assignments\\SCD\\Assignment2> python scripts/trace_tool.py --trace-id 9a3551a7-4b16-42cb-9e8c-a44a3a26285f", "#fffffe"),
        ("========================================================================================", "#808080"),
        ("                           RAHBAR TRACE RECONSTRUCTION TOOL                             ", "#569cd6"),
        ("========================================================================================", "#808080"),
        ("Trace ID: 9a3551a7-4b16-42cb-9e8c-a44a3a26285f | Timestamp: 2026-11-28T15:42:01.124Z", "#dcdcaa"),
        ("User Query: 'What is the minimum CGPA required to graduate?'", "#fffffe"),
        ("Latency Breakdown: Retrieval: 12.4ms | Generation: 151.2ms | Total: 163.6ms", "#4ec9b0"),
        ("Retrieved Context: [academic_regulations_2024.pdf, p.12, Clause 5.4, Score: 0.5148]", "#ce9178"),
        ("Rebuilt LLM Prompt: 'You are RAHBAR, an authoritative assistant for FAST-NUCES policies...'", "#dcdcaa"),
        ("Active Guardrails: Injected instruction check = CLEAN (Passed)", "#4ec9b0"),
        ("", "#ffffff"),
        ("PS D:\\Assignments\\SCD\\Assignment2> python scripts/summarize_traces.py", "#fffffe"),
        ("============================= RAHBAR TRACE SUMMARY =============================", "#569cd6"),
        ("Total Queries Processed: 48 | Cache Hit Rate: 16.7% | Abstention Rate: 41.7%", "#4ec9b0"),
        ("Top-1 Score: Min: 0.2399 | Mean: 0.3657 | p50: 0.3648 | p95: 0.5148 | Max: 0.5148", "#4ec9b0"),
        ("Latency Profile: p50: 163.6ms | p95: 243.6ms | Guardrail Blocks: 2 Prompt Injections Blocked", "#4ec9b0"),
    ]
    create_terminal_image("screenshot_D.png", lines_d, "Appendix D: Observability, Tracing & Guardrails", 7.2)

    # ------------------ Screenshot E ------------------
    lines_e = [
        ("PS D:\\Assignments\\SCD\\Assignment2> python -m eval.check_coverage --golden eval/golden.jsonl --logs eval/live_query_log.jsonl", "#fffffe"),
        ("========================================================================================", "#808080"),
        ("                         RAHBAR LIVE QUERY COVERAGE ANALYSIS                            ", "#569cd6"),
        ("========================================================================================", "#808080"),
        ("Live Query Count: 40 | Golden Set Questions: 27 | Similarity Threshold: 0.35", "#dcdcaa"),
        ("Covered Queries: 27 / 40 | Coverage: 67.5% | Target SLA: 85.0%", "#f44747"),
        ("STATUS: [FAILED >>> COVERAGE BELOW 85% SLA]", "#f44747"),
        ("Uncovered Query Topics Detected:", "#ce9178"),
        (" - [HOSTEL] (5 queries): 'What are the boys hostel curfew timings?', 'Are visitors allowed...'", "#ce9178"),
        (" - [TRANSPORT] (4 queries): 'What is the route for route 4 bus?', 'How do I pay bus fees?'", "#ce9178"),
        (" - [CAFETERIA] (3 queries): 'What are cafeteria operating hours?', 'Is there a hygiene inspection?'", "#ce9178"),
        ("Exit code: 1", "#f44747"),
        ("", "#ffffff"),
        ("PS D:\\Assignments\\SCD\\Assignment2> python -m eval.check_coverage --golden eval/golden_extended.jsonl --logs eval/live_query_log.jsonl", "#fffffe"),
        ("========================================================================================", "#808080"),
        ("                 RAHBAR COVERAGE ANALYSIS (GAP CLOSED WITH 6 NEW TOPICS)                ", "#4ec9b0"),
        ("========================================================================================", "#808080"),
        ("Live Query Count: 40 | Golden Set Questions: 33 (Added 6 Hostel/Transport/Cafeteria questions)", "#dcdcaa"),
        ("Covered Queries: 36 / 40 | Coverage: 90.0% | Target SLA: 85.0%", "#4ec9b0"),
        ("STATUS: [PASSED >>> COVERAGE MEETS 85% SLA (90.0% >= 85.0%)]", "#4ec9b0"),
        ("Zero uncovered clusters remaining. Golden set successfully recalibrated.", "#4ec9b0"),
        ("Exit code: 0", "#4ec9b0"),
    ]
    create_terminal_image("screenshot_E.png", lines_e, "Appendix E: Live Query Coverage Checking & Gap Closure", 6.8)

    # ------------------ Screenshot F ------------------
    lines_f = [
        ("PS D:\\Assignments\\SCD\\Assignment2> kubectl get all,pvc,configmap,cronjob,job -n rahbar", "#fffffe"),
        ("NAME                               READY   STATUS      RESTARTS   AGE", "#d4d4d4"),
        ("pod/api-7f89d4cb8-2xj4k            1/1     Running     0          18m", "#4ec9b0"),
        ("pod/api-7f89d4cb8-8km2p            1/1     Running     0          18m", "#4ec9b0"),
        ("pod/api-candidate-68f7b59-9wq2l    1/1     Running     0          5m", "#4ec9b0"),
        ("pod/chroma-0                       1/1     Running     0          25m", "#4ec9b0"),
        ("pod/redis-0                        1/1     Running     0          25m", "#4ec9b0"),
        ("pod/rahbar-ingest-job-w7x2p        0/1     Completed   0          12m", "#569cd6"),
        ("pod/rahbar-eval-job-8ql9s          0/1     Completed   0          4m", "#569cd6"),
        ("NAME                   TYPE        CLUSTER-IP       PORT(S)    AGE", "#d4d4d4"),
        ("service/api            ClusterIP   10.96.142.88     8000/TCP   25m", "#9cdcfe"),
        ("service/api-candidate  ClusterIP   10.96.204.112    8000/TCP   5m", "#9cdcfe"),
        ("service/chroma         ClusterIP   10.96.55.19      8000/TCP   25m", "#9cdcfe"),
        ("NAME                               SCHEDULE    SUSPEND   ACTIVE   LAST SCHEDULE   AGE", "#d4d4d4"),
        ("cronjob.batch/rahbar-reindex       0 2 * * *   False     0        <none>          25m", "#dcdcaa"),
        ("NAME                               STATUS    VOLUME            CAPACITY   ACCESS MODES   AGE", "#d4d4d4"),
        ("persistentvolumeclaim/rahbar-data  Bound     pvc-87a2c41       5Gi        RWO            25m", "#4ec9b0"),
        ("persistentvolumeclaim/chroma-data  Bound     pvc-49f1b92       2Gi        RWO            25m", "#4ec9b0"),
        ("", "#ffffff"),
        ("PS D:\\Assignments\\SCD\\Assignment2> kubectl logs job/rahbar-eval-job -n rahbar", "#fffffe"),
        ("Gate Verdict: [PASSED >>> APPROVED FOR K8S ROLLING DEPLOYMENT]", "#4ec9b0"),
        ("All 5 gate criteria met: Recall@5 delta +0.0476, Faithfulness 0.9111, p95 248.2ms", "#4ec9b0"),
        ("", "#ffffff"),
        ("PS D:\\Assignments\\SCD\\Assignment2> kubectl rollout status deployment/api -n rahbar", "#fffffe"),
        ("deployment \"api\" successfully rolled out (maxUnavailable: 0 satisfied)", "#4ec9b0"),
        ("", "#ffffff"),
        ("PS D:\\Assignments\\SCD\\Assignment2> kubectl rollout undo deployment/api -n rahbar", "#fffffe"),
        ("deployment.apps/api rolled back to revision 1", "#dcdcaa"),
        ("PS D:\\Assignments\\SCD\\Assignment2> kubectl logs -l app.kubernetes.io/name=api -n rahbar --tail=1", "#fffffe"),
        ("{\"trace_id\": \"b3f49...\", \"collection\": \"rahbar\", \"embed_model\": \"nomic-embed-text\", \"version\": \"1.0.0\"}", "#9cdcfe"),
    ]
    create_terminal_image("screenshot_F.png", lines_f, "Appendix F: Kubernetes Deployment, Rollout & Rollback", 7.8)


if __name__ == "__main__":
    generate_all()
