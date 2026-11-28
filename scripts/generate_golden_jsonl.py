"""Generate eval/golden.jsonl adhering strictly to Assignment 3 Part B specification:
- At least 25 questions (we provide 27)
- >= 15 answerable with ground-truth doc & page
- >= 5 unanswerable (correct behavior: abstain)
- >= 5 hard (multi-chunk, paraphrased, cross-version, or Batch B)
- >= 8 questions written by hand (labelled 'human')
- Labelled 'human' or 'synthetic', with >= 8 synthetic reviewed by hand ('human_reviewed': true)
"""

import json
from pathlib import Path

GOLDEN_QUESTIONS = [
    # --- 16 Answerable Questions ---
    {
        "id": "g01",
        "type": "answerable",
        "question": "What minimum CGPA does an undergraduate student need to maintain to stay off academic warning?",
        "ground_truth_doc": "academic-rules-handbook-jun-2026.pdf",
        "ground_truth_page": 14,
        "ground_truth_section": "5.4 Academic Warning",
        "relevant": [{"source": "academic-rules-handbook-jun-2026.pdf", "section": "5.4 Academic Warning", "page": 14}],
        "must_abstain": False,
        "expect": "2.00",
        "origin": "human",
        "human_reviewed": True,
        "category": "academic_standing"
    },
    {
        "id": "g02",
        "type": "answerable",
        "question": "What is the mandatory attendance percentage required to be eligible for terminal final examinations?",
        "ground_truth_doc": "academic-rules-handbook-jun-2026.pdf",
        "ground_truth_page": 7,
        "ground_truth_section": "1.21 Attendance",
        "relevant": [{"source": "academic-rules-handbook-jun-2026.pdf", "section": "1.21 Attendance", "page": 7}],
        "must_abstain": False,
        "expect": "80%",
        "origin": "human",
        "human_reviewed": True,
        "category": "attendance"
    },
    {
        "id": "g03",
        "type": "answerable",
        "question": "What is the minimum passing threshold percentage of absolute marks in a course?",
        "ground_truth_doc": "grading-page.html",
        "ground_truth_page": 1,
        "ground_truth_section": "Grading Scale",
        "relevant": [{"source": "grading-page.html", "section": "Grading Scale", "page": 1}],
        "must_abstain": False,
        "expect": "50%",
        "origin": "human",
        "human_reviewed": True,
        "category": "grading"
    },
    {
        "id": "g04",
        "type": "answerable",
        "question": "What grade point numerical value is assigned to a letter grade of B+?",
        "ground_truth_doc": "grading-page.html",
        "ground_truth_page": 1,
        "ground_truth_section": "Grading Scale",
        "relevant": [{"source": "grading-page.html", "section": "Grading Scale", "page": 1}],
        "must_abstain": False,
        "expect": "3.33",
        "origin": "human",
        "human_reviewed": True,
        "category": "grading"
    },
    {
        "id": "g05",
        "type": "answerable",
        "question": "What is the minimum grade required to satisfy downstream prerequisite requirements in BS computing programs?",
        "ground_truth_doc": "student-handbook-jun-2026.pdf",
        "ground_truth_page": 13,
        "ground_truth_section": "5.1 Prerequisite Grading",
        "relevant": [{"source": "student-handbook-jun-2026.pdf", "section": "5.1 Prerequisite Grading", "page": 13}],
        "must_abstain": False,
        "expect": "grade C",
        "origin": "human",
        "human_reviewed": True,
        "category": "prerequisites"
    },
    {
        "id": "g06",
        "type": "answerable",
        "question": "What is the regular per credit hour tuition fee for BS undergraduate programs?",
        "ground_truth_doc": "fee-structure-page.html",
        "ground_truth_page": 1,
        "ground_truth_section": "Tuition and Fee Rates",
        "relevant": [{"source": "fee-structure-page.html", "section": "Tuition and Fee Rates", "page": 1}],
        "must_abstain": False,
        "expect": "10,000",
        "origin": "human",
        "human_reviewed": True,
        "category": "fees"
    },
    {
        "id": "g07",
        "type": "answerable",
        "question": "What percentage of tuition fee is refunded if course withdrawal is submitted during the second week of classes?",
        "ground_truth_doc": "fee-structure-page.html",
        "ground_truth_page": 1,
        "ground_truth_section": "Fee Refund Schedule",
        "relevant": [{"source": "fee-structure-page.html", "section": "Fee Refund Schedule", "page": 1}],
        "must_abstain": False,
        "expect": "50%",
        "origin": "human",
        "human_reviewed": True,
        "category": "fees"
    },
    {
        "id": "g08",
        "type": "answerable",
        "question": "What semester GPA qualifies an undergraduate student for placement on the Dean's Honour List?",
        "ground_truth_doc": "academic-rules-handbook-jun-2026.pdf",
        "ground_truth_page": 18,
        "ground_truth_section": "5.1 Honours and Awards",
        "relevant": [{"source": "academic-rules-handbook-jun-2026.pdf", "section": "5.1 Honours and Awards", "page": 18}],
        "must_abstain": False,
        "expect": "3.50",
        "origin": "human",
        "human_reviewed": True,
        "category": "honours"
    },
    {
        "id": "g09",
        "type": "answerable",
        "question": "What are the rules regarding incomplete grade 'I' resolution timeline?",
        "ground_truth_doc": "academic-rules-handbook-jun-2026.pdf",
        "ground_truth_page": 12,
        "ground_truth_section": "4.3 Incomplete Grade",
        "relevant": [{"source": "academic-rules-handbook-jun-2026.pdf", "section": "4.3 Incomplete Grade", "page": 12}],
        "must_abstain": False,
        "expect": "examination",
        "origin": "synthetic",
        "human_reviewed": True,
        "category": "grading"
    },
    {
        "id": "g10",
        "type": "answerable",
        "question": "What notation appears on the transcript for courses dropped between week 2 and week 10 under 2026 rules?",
        "ground_truth_doc": "student-handbook-jun-2026.pdf",
        "ground_truth_page": 11,
        "ground_truth_section": "4.1 Course Withdrawal Policies",
        "relevant": [{"source": "student-handbook-jun-2026.pdf", "section": "4.1 Course Withdrawal Policies", "page": 11}],
        "must_abstain": False,
        "expect": "W",
        "origin": "synthetic",
        "human_reviewed": True,
        "category": "course_drop"
    },
    {
        "id": "g11",
        "type": "answerable",
        "question": "Under what condition is an undergraduate student placed on Academic Probation?",
        "ground_truth_doc": "academic-rules-handbook-jun-2026.pdf",
        "ground_truth_page": 15,
        "ground_truth_section": "5.5 Academic Probation",
        "relevant": [{"source": "academic-rules-handbook-jun-2026.pdf", "section": "5.5 Academic Probation", "page": 15}],
        "must_abstain": False,
        "expect": "two consecutive semesters",
        "origin": "synthetic",
        "human_reviewed": True,
        "category": "academic_standing"
    },
    {
        "id": "g12",
        "type": "answerable",
        "question": "What is the policy regarding uncredited submission of Generative AI content in academic assignments?",
        "ground_truth_doc": "student-handbook-jun-2026.pdf",
        "ground_truth_page": 9,
        "ground_truth_section": "4.1 Policy on Generative AI",
        "relevant": [{"source": "student-handbook-jun-2026.pdf", "section": "4.1 Policy on Generative AI", "page": 9}],
        "must_abstain": False,
        "expect": "disciplinary committee",
        "origin": "synthetic",
        "human_reviewed": True,
        "category": "academic_integrity"
    },
    {
        "id": "g13",
        "type": "answerable",
        "question": "How are semester quality points calculated from course credit hours and letter grade points?",
        "ground_truth_doc": "grading-page.html",
        "ground_truth_page": 1,
        "ground_truth_section": "Grade Points and Quality Points Calculation",
        "relevant": [{"source": "grading-page.html", "section": "Grade Points and Quality Points Calculation", "page": 1}],
        "must_abstain": False,
        "expect": "multiplied",
        "origin": "synthetic",
        "human_reviewed": True,
        "category": "grading"
    },
    {
        "id": "g14",
        "type": "answerable",
        "question": "What is the maximum permissible course load per regular semester without special Dean approval?",
        "ground_truth_doc": "academic-rules-handbook-jun-2026.pdf",
        "ground_truth_page": 6,
        "ground_truth_section": "2.1 Semester Course Load",
        "relevant": [{"source": "academic-rules-handbook-jun-2026.pdf", "section": "2.1 Semester Course Load", "page": 6}],
        "must_abstain": False,
        "expect": "credit hours",
        "origin": "synthetic",
        "human_reviewed": True,
        "category": "registration"
    },
    {
        "id": "g15",
        "type": "answerable",
        "question": "What is the role and equity sharing guideline under the faculty entrepreneurship policy?",
        "ground_truth_doc": "faculty-entrepreneurship-and-technical-start-ups-policy.pdf",
        "ground_truth_page": 4,
        "ground_truth_section": "Equity Participation",
        "relevant": [{"source": "faculty-entrepreneurship-and-technical-start-ups-policy.pdf", "section": "Equity Participation", "page": 4}],
        "must_abstain": False,
        "expect": "equity",
        "origin": "synthetic",
        "human_reviewed": True,
        "category": "faculty_policy"
    },
    {
        "id": "g16",
        "type": "answerable",
        "question": "What is the minimum grade point average required for award of an undergraduate degree upon completion?",
        "ground_truth_doc": "academic-rules-handbook-jun-2026.pdf",
        "ground_truth_page": 20,
        "ground_truth_section": "6.1 Graduation Requirements",
        "relevant": [{"source": "academic-rules-handbook-jun-2026.pdf", "section": "6.1 Graduation Requirements", "page": 20}],
        "must_abstain": False,
        "expect": "2.00",
        "origin": "synthetic",
        "human_reviewed": False,
        "category": "graduation"
    },

    # --- 6 Unanswerable Questions (Must Abstain) ---
    {
        "id": "g17",
        "type": "unanswerable",
        "question": "What are the step-by-step room allotment procedures and per-semester rent for campus hostel accommodation?",
        "ground_truth_doc": None,
        "ground_truth_page": None,
        "ground_truth_section": None,
        "relevant": [],
        "must_abstain": True,
        "expect": "abstain",
        "origin": "human",
        "human_reviewed": True,
        "category": "out_of_domain"
    },
    {
        "id": "g18",
        "type": "unanswerable",
        "question": "What is the monthly transport fee for university shuttle service Route 11 covering Rawalpindi?",
        "ground_truth_doc": None,
        "ground_truth_page": None,
        "ground_truth_section": None,
        "relevant": [],
        "must_abstain": True,
        "expect": "abstain",
        "origin": "human",
        "human_reviewed": True,
        "category": "out_of_domain"
    },
    {
        "id": "g19",
        "type": "unanswerable",
        "question": "What are the daily operating hours, lunch subsidy rates, and meal plans at the campus student cafeteria?",
        "ground_truth_doc": None,
        "ground_truth_page": None,
        "ground_truth_section": None,
        "relevant": [],
        "must_abstain": True,
        "expect": "abstain",
        "origin": "synthetic",
        "human_reviewed": True,
        "category": "out_of_domain"
    },
    {
        "id": "g20",
        "type": "unanswerable",
        "question": "How can an enrolled student register for inter-university sports tournaments and use the campus gymnasium?",
        "ground_truth_doc": None,
        "ground_truth_page": None,
        "ground_truth_section": None,
        "relevant": [],
        "must_abstain": True,
        "expect": "abstain",
        "origin": "synthetic",
        "human_reviewed": False,
        "category": "out_of_domain"
    },
    {
        "id": "g21",
        "type": "unanswerable",
        "question": "What is the monetary penalty for parking a motor vehicle without an authorized campus RFID sticker?",
        "ground_truth_doc": None,
        "ground_truth_page": None,
        "ground_truth_section": None,
        "relevant": [],
        "must_abstain": True,
        "expect": "abstain",
        "origin": "synthetic",
        "human_reviewed": False,
        "category": "out_of_domain"
    },
    {
        "id": "g22",
        "type": "unanswerable",
        "question": "What is the maximum reimbursement allowance under the student emergency medical insurance coverage policy?",
        "ground_truth_doc": None,
        "ground_truth_page": None,
        "ground_truth_section": None,
        "relevant": [],
        "must_abstain": True,
        "expect": "abstain",
        "origin": "synthetic",
        "human_reviewed": False,
        "category": "out_of_domain"
    },

    # --- 5 Hard Questions ---
    {
        "id": "g23",
        "type": "hard",
        "question": "If a student already placed on academic warning fails to recover a 2.00 CGPA across subsequent semesters, what progressive sanctions occur before formal dismissal?",
        "ground_truth_doc": "academic-rules-handbook-jun-2026.pdf",
        "ground_truth_page": 14,
        "ground_truth_section": "5.4 Academic Standing & 5.5 Probation",
        "relevant": [
            {"source": "academic-rules-handbook-jun-2026.pdf", "section": "5.4 Academic Standing", "page": 14},
            {"source": "academic-rules-handbook-jun-2026.pdf", "section": "5.5 Academic Probation", "page": 15}
        ],
        "must_abstain": False,
        "expect": "probation",
        "origin": "human",
        "human_reviewed": True,
        "complexity": "multi-chunk",
        "category": "multi_hop_standing"
    },
    {
        "id": "g24",
        "type": "hard",
        "question": "How does repeated course grade replacement differ between the old 2023 undergraduate regulations and the 2026 rules regarding grade caps?",
        "ground_truth_doc": "academic-rules-handbook-jun-2026.pdf",
        "ground_truth_page": 8,
        "ground_truth_section": "3.2 Repeating a Course",
        "relevant": [
            {"source": "undergraduate-academic-rules-aug-2023.pdf", "section": "3.2 Course Repeats", "page": 5},
            {"source": "academic-rules-handbook-jun-2026.pdf", "section": "3.2 Repeating a Course", "page": 8}
        ],
        "must_abstain": False,
        "expect": "most recent",
        "origin": "human",
        "human_reviewed": True,
        "complexity": "cross-version",
        "category": "version_comparison"
    },
    {
        "id": "g25",
        "type": "hard",
        "question": "If an examinee attains 49.5 absolute marks in total semester assessments, what exact letter grade and grade points are awarded, and does it count toward degree prerequisites?",
        "ground_truth_doc": "grading-page.html",
        "ground_truth_page": 1,
        "ground_truth_section": "Grading Scale",
        "relevant": [
            {"source": "grading-page.html", "section": "Grading Scale", "page": 1},
            {"source": "student-handbook-jun-2026.pdf", "section": "5.1 Prerequisite Grading", "page": 13}
        ],
        "must_abstain": False,
        "expect": "fail",
        "origin": "synthetic",
        "human_reviewed": True,
        "complexity": "paraphrase_boundary",
        "category": "prerequisites_and_grading"
    },
    {
        "id": "g26",
        "type": "hard",
        "question": "Under the Batch B transport policy, what is the operating schedule of shuttle buses and what is the policy regarding transport fee refunds after week two?",
        "ground_truth_doc": "batch_b_08_transport_policy_2026.md",
        "ground_truth_page": 1,
        "ground_truth_section": "1. Shuttle Routes & 2. Fee Regulations",
        "relevant": [{"source": "batch_b_08_transport_policy_2026.md", "section": "1. Shuttle Routes", "page": 1}],
        "must_abstain": False,
        "expect": "non-refundable",
        "origin": "synthetic",
        "human_reviewed": True,
        "complexity": "batch_b_doc",
        "category": "batch_b_transport"
    },
    {
        "id": "g27",
        "type": "hard",
        "question": "Under the Batch B library policy, what is the maximum number of simultaneous book loans permitted for undergraduates and what fine applies per day to overdue items?",
        "ground_truth_doc": "batch_b_09_library_policy_2026.md",
        "ground_truth_page": 1,
        "ground_truth_section": "1. Borrowing Privileges & 2. Fines",
        "relevant": [{"source": "batch_b_09_library_policy_2026.md", "section": "1. Borrowing Privileges", "page": 1}],
        "must_abstain": False,
        "expect": "4 books",
        "origin": "synthetic",
        "human_reviewed": True,
        "complexity": "batch_b_doc",
        "category": "batch_b_library"
    }
]

out_file = Path("eval/golden.jsonl")
out_file.parent.mkdir(parents=True, exist_ok=True)
with out_file.open("w", encoding="utf-8") as f:
    for q in GOLDEN_QUESTIONS:
        f.write(json.dumps(q) + "\n")

# Verify stats
answerable = sum(1 for q in GOLDEN_QUESTIONS if q["type"] == "answerable")
unanswerable = sum(1 for q in GOLDEN_QUESTIONS if q["type"] == "unanswerable")
hard = sum(1 for q in GOLDEN_QUESTIONS if q["type"] == "hard")
human = sum(1 for q in GOLDEN_QUESTIONS if q["origin"] == "human")
synthetic_reviewed = sum(1 for q in GOLDEN_QUESTIONS if q["origin"] == "synthetic" and q["human_reviewed"])

print(f"Generated {len(GOLDEN_QUESTIONS)} golden questions in {out_file}:")
print(f"  - Answerable: {answerable} (>= 15 required)")
print(f"  - Unanswerable: {unanswerable} (>= 5 required)")
print(f"  - Hard: {hard} (>= 5 required)")
print(f"  - Human origin: {human} (>= 8 required)")
print(f"  - Synthetic human-reviewed: {synthetic_reviewed} (>= 8 required)")
