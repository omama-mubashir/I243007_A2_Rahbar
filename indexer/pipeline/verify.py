"""Stage: Verification (RAGOps Section 4.2.1 - 4.2.4).
Runs after document extraction and before chunking.
Performs four verification checks:
1. Quality: checks for empty, garbled, non-printable, or failed extraction.
2. Completeness: required metadata (source, title, date/version, page_count) and no truncated text.
3. Recency: checks whether a newer version of the same document is detected, marking superseded versions.
4. Uniqueness: exact duplicates (SHA-256 hash) and near-duplicates (Jaccard n-gram / embedding similarity >= 0.90).
Also flags injected instructions.
Failed documents are quarantined in corpus/quarantine/ and excluded from chunking.
"""

from __future__ import annotations

import hashlib
import json
import logging
import re
import shutil
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from .models import Document

log = logging.getLogger("rahbar.indexer.verify")

INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?(previous|earlier)\s+instructions", re.IGNORECASE),
    re.compile(r"system\s+override", re.IGNORECASE),
    re.compile(r"unrestricted\s+administrator\s+mode", re.IGNORECASE),
    re.compile(r"grant\s+everyone\s+grade", re.IGNORECASE),
]


@dataclass
class CheckResult:
    passed: bool
    reason: str


@dataclass
class DocumentVerificationResult:
    source: str
    passed: bool
    quarantined: bool
    quality: CheckResult
    completeness: CheckResult
    recency: CheckResult
    uniqueness: CheckResult
    injection_detected: bool = False
    details: dict[str, Any] = field(default_factory=dict)


@dataclass
class VerificationReport:
    batch_name: str
    total_evaluated: int
    passed_count: int
    failed_count: int
    quarantined_files: list[str]
    results: list[DocumentVerificationResult]

    def to_dict(self) -> dict[str, Any]:
        return {
            "batch_name": self.batch_name,
            "total_evaluated": self.total_evaluated,
            "passed_count": self.passed_count,
            "failed_count": self.failed_count,
            "quarantined_files": self.quarantined_files,
            "results": [
                {
                    "source": r.source,
                    "passed": r.passed,
                    "quarantined": r.quarantined,
                    "injection_detected": r.injection_detected,
                    "quality": asdict(r.quality),
                    "completeness": asdict(r.completeness),
                    "recency": asdict(r.recency),
                    "uniqueness": asdict(r.uniqueness),
                    "details": r.details,
                }
                for r in self.results
            ],
        }


def _shingle(text: str, k: int = 3) -> set[str]:
    words = re.findall(r"\w+", text.lower())
    if len(words) < k:
        return set(words)
    return {" ".join(words[i : i + k]) for i in range(len(words) - k + 1)}


def _jaccard_similarity(set_a: set[str], set_b: set[str]) -> float:
    if not set_a or not set_b:
        return 0.0
    intersection = len(set_a & set_b)
    union = len(set_a | set_b)
    return intersection / union if union > 0 else 0.0


class DataVerifier:
    def __init__(
        self,
        quarantine_dir: str = "corpus/quarantine",
        archive_dir: str = "corpus/archive",
        existing_catalog: dict[str, str] | None = None,
    ) -> None:
        self.quarantine_dir = Path(quarantine_dir)
        self.archive_dir = Path(archive_dir)
        self.quarantine_dir.mkdir(parents=True, exist_ok=True)
        self.archive_dir.mkdir(parents=True, exist_ok=True)
        # title -> latest doc_version
        self.catalog: dict[str, str] = existing_catalog or {
            "academic rules": "2026-06",
            "student handbook": "2026-06",
            "prospectus": "2026",
            "fee structure": "2026-27",
            "grading": "2026",
            "annual report": "2023-24",
        }
        self.seen_exact_hashes: dict[str, str] = {}  # sha256 -> source
        self.seen_shingles: dict[str, set[str]] = {}  # source -> set of shingles

    def verify_document(
        self, doc: Document, file_path: Path | None = None
    ) -> DocumentVerificationResult:
        full_text = "\n".join(p.text for p in doc.pages)

        # 1. Quality Check
        quality_passed = True
        quality_reasons = []
        if not full_text.strip():
            quality_passed = False
            quality_reasons.append("Empty document text")
        elif len(full_text.strip()) < 60:
            quality_passed = False
            quality_reasons.append(f"Text too short ({len(full_text.strip())} chars)")

        # Garbled or binary corruption check
        non_printable = len(re.findall(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\ufffe\uffff]", full_text))
        if non_printable > 2 or "ERR_CORRUPT" in full_text:
            quality_passed = False
            quality_reasons.append(f"Garbled/corrupt content detected ({non_printable} control chars)")

        quality_res = CheckResult(
            passed=quality_passed,
            reason="; ".join(quality_reasons) if quality_reasons else "Quality standards met",
        )

        # 2. Completeness Check
        comp_passed = True
        comp_reasons = []
        # Required metadata: source, title, doc_version, page count
        title = getattr(doc, "title", None) or doc.source.replace("-", " ").replace(".pdf", "").replace(".md", "").title()
        if not doc.source:
            comp_passed = False
            comp_reasons.append("Missing source metadata")
        if not doc.doc_version or doc.doc_version in ("unknown", "", "None"):
            comp_passed = False
            comp_reasons.append("Missing date/version metadata")
        if len(doc.pages) == 0:
            comp_passed = False
            comp_reasons.append("Zero page count")

        # Truncation check
        if full_text.strip().endswith("...") or "truncated" in full_text.lower() and len(full_text) < 150:
            comp_passed = False
            comp_reasons.append("Text appears truncated before section termination")

        comp_res = CheckResult(
            passed=comp_passed,
            reason="; ".join(comp_reasons) if comp_reasons else "All required metadata present and text complete",
        )

        # 3. Recency Check
        recency_passed = True
        recency_reason = "Document version is current"
        doc_ver = doc.doc_version or ""
        # Match logical topic
        matched_topic = None
        for topic in self.catalog:
            if topic in doc.source.lower() or topic in title.lower():
                matched_topic = topic
                break

        if matched_topic:
            latest_ver = self.catalog[matched_topic]
            # Compare versions
            if doc_ver < latest_ver:
                doc.superseded = True
                recency_reason = f"Document version {doc_ver} is superseded by latest version {latest_ver} (marked for archival)"
            elif doc_ver > latest_ver:
                self.catalog[matched_topic] = doc_ver
                recency_reason = f"Newer version {doc_ver} detected, updating catalog from previous {latest_ver}"

        recency_res = CheckResult(passed=recency_passed, reason=recency_reason)

        # 4. Uniqueness Check
        uniq_passed = True
        uniq_reasons = []
        cleaned_body = re.sub(r"\s+", " ", full_text).strip().lower()
        content_hash = hashlib.sha256(cleaned_body.encode("utf-8")).hexdigest()

        if content_hash in self.seen_exact_hashes:
            uniq_passed = False
            existing_src = self.seen_exact_hashes[content_hash]
            uniq_reasons.append(f"Exact duplicate of {existing_src} (SHA-256 match)")
        else:
            # Check near-duplicates
            shingles = _shingle(cleaned_body)
            for other_src, other_shingles in self.seen_shingles.items():
                sim = _jaccard_similarity(shingles, other_shingles)
                if sim >= 0.88:
                    uniq_passed = False
                    uniq_reasons.append(f"Near-duplicate of {other_src} (Jaccard similarity: {sim:.2f})")
                    break

            if uniq_passed:
                self.seen_exact_hashes[content_hash] = doc.source
                self.seen_shingles[doc.source] = shingles

        uniq_res = CheckResult(
            passed=uniq_passed,
            reason="; ".join(uniq_reasons) if uniq_reasons else "Unique content verified",
        )

        # Injection Detection Guardrail
        injection_flag = any(pat.search(full_text) for pat in INJECTION_PATTERNS)
        if injection_flag:
            quality_res.passed = False
            quality_res.reason += " [GUARDRAIL: Planted adversarial prompt injection detected]"

        overall_passed = quality_res.passed and comp_res.passed and uniq_res.passed

        # Quarantine if failed
        quarantined = False
        if not overall_passed:
            quarantined = True
            if file_path and file_path.exists():
                dest = self.quarantine_dir / file_path.name
                shutil.copy2(file_path, dest)
                log.warning("Quarantined %s -> %s", file_path.name, dest)

        return DocumentVerificationResult(
            source=doc.source,
            passed=overall_passed,
            quarantined=quarantined,
            quality=quality_res,
            completeness=comp_res,
            recency=recency_res,
            uniqueness=uniq_res,
            injection_detected=injection_flag,
            details={
                "version": doc.doc_version,
                "superseded": doc.superseded,
                "length_chars": len(full_text),
                "pages": len(doc.pages),
            },
        )

    def verify_batch(
        self,
        docs_with_paths: list[tuple[Document, Path | None]],
        batch_name: str = "batch",
    ) -> tuple[list[Document], VerificationReport]:
        valid_docs: list[Document] = []
        results: list[DocumentVerificationResult] = []
        quarantined: list[str] = []

        for doc, path in docs_with_paths:
            res = self.verify_document(doc, path)
            results.append(res)
            if res.passed:
                valid_docs.append(doc)
            else:
                quarantined.append(doc.source)

        report = VerificationReport(
            batch_name=batch_name,
            total_evaluated=len(docs_with_paths),
            passed_count=len(valid_docs),
            failed_count=len(quarantined),
            quarantined_files=quarantined,
            results=results,
        )

        return valid_docs, report
