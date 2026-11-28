import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# 27 Base Golden Questions (eval/golden.jsonl)
# 16 Answerable, 6 Academic Unanswerable (Abstain), 5 Hard
BASE_GOLDEN = [
    # 16 Answerable questions
    {"id": "g01", "type": "answerable", "question": "What minimum CGPA does an undergraduate student need to maintain to stay off academic warning?", "ground_truth_doc": "academic-rules-handbook-jun-2026.pdf", "ground_truth_page": 24, "ground_truth_section": "5.4 Academic Warning", "relevant": [{"source": "academic-rules-handbook-jun-2026.pdf", "section": "5.4 Academic Warning", "page": 24}], "must_abstain": False, "expect": "2.00", "origin": "human", "human_reviewed": True, "category": "academic_standing"},
    {"id": "g02", "type": "answerable", "question": "What is the mandatory attendance percentage required to be eligible for terminal final examinations?", "ground_truth_doc": "academic-rules-handbook-jun-2026.pdf", "ground_truth_page": 10, "ground_truth_section": "1.21 Attendance", "relevant": [{"source": "academic-rules-handbook-jun-2026.pdf", "section": "1.21 Attendance", "page": 10}], "must_abstain": False, "expect": "80%", "origin": "human", "human_reviewed": True, "category": "attendance"},
    {"id": "g03", "type": "answerable", "question": "What is the minimum passing threshold percentage of absolute marks in a course?", "ground_truth_doc": "grading-page.html", "ground_truth_page": 1, "ground_truth_section": "Grading Scale", "relevant": [{"source": "grading-page.html", "section": "Grading Scale", "page": 1}], "must_abstain": False, "expect": "50%", "origin": "human", "human_reviewed": True, "category": "grading"},
    {"id": "g04", "type": "answerable", "question": "What grade point numerical value is assigned to a letter grade of B+?", "ground_truth_doc": "grading-page.html", "ground_truth_page": 1, "ground_truth_section": "Grading Scale", "relevant": [{"source": "grading-page.html", "section": "Grading Scale", "page": 1}], "must_abstain": False, "expect": "3.33", "origin": "human", "human_reviewed": True, "category": "grading"},
    {"id": "g05", "type": "answerable", "question": "What is the minimum grade required to satisfy downstream prerequisite requirements in BS computing programs?", "ground_truth_doc": "student-handbook-jun-2026.pdf", "ground_truth_page": 13, "ground_truth_section": "5.1 Prerequisite Grading", "relevant": [{"source": "student-handbook-jun-2026.pdf", "section": "5.1 Prerequisite Grading", "page": 13}], "must_abstain": False, "expect": "C (2.00)", "origin": "human", "human_reviewed": True, "category": "grading"},
    {"id": "g06", "type": "answerable", "question": "What is the regular per credit hour tuition fee for BS undergraduate programs?", "ground_truth_doc": "fee-structure-page.html", "ground_truth_page": 1, "ground_truth_section": "Tuition and Fee Rates", "relevant": [{"source": "fee-structure-page.html", "section": "Tuition and Fee Rates", "page": 1}], "must_abstain": False, "expect": "PKR 10,500", "origin": "human", "human_reviewed": True, "category": "fee_structure"},
    {"id": "g07", "type": "answerable", "question": "What percentage of tuition fee is refunded if course withdrawal is submitted during the second week of classes?", "ground_truth_doc": "fee-structure-page.html", "ground_truth_page": 1, "ground_truth_section": "Fee Refund Schedule", "relevant": [{"source": "fee-structure-page.html", "section": "Fee Refund Schedule", "page": 1}], "must_abstain": False, "expect": "100%", "origin": "human", "human_reviewed": True, "category": "fee_structure"},
    {"id": "g08", "type": "answerable", "question": "What semester GPA qualifies an undergraduate student for placement on the Dean's Honour List?", "ground_truth_doc": "academic-rules-handbook-jun-2026.pdf", "ground_truth_page": 28, "ground_truth_section": "5.1 Honours and Awards", "relevant": [{"source": "academic-rules-handbook-jun-2026.pdf", "section": "5.1 Honours and Awards", "page": 28}], "must_abstain": False, "expect": "3.50", "origin": "human", "human_reviewed": True, "category": "academic_standing"},
    {"id": "g09", "type": "answerable", "question": "What are the rules regarding incomplete grade 'I' resolution timeline?", "ground_truth_doc": "academic-rules-handbook-jun-2026.pdf", "ground_truth_page": 18, "ground_truth_section": "4.3 Incomplete Grade", "relevant": [{"source": "academic-rules-handbook-jun-2026.pdf", "section": "4.3 Incomplete Grade", "page": 18}], "must_abstain": False, "expect": "within 2 weeks", "origin": "synthetic", "human_reviewed": True, "category": "grading"},
    {"id": "g10", "type": "answerable", "question": "What notation appears on the transcript for courses dropped between week 2 and week 10 under 2026 rules?", "ground_truth_doc": "student-handbook-jun-2026.pdf", "ground_truth_page": 12, "ground_truth_section": "4.1 Course Withdrawal Policies", "relevant": [{"source": "student-handbook-jun-2026.pdf", "section": "4.1 Course Withdrawal Policies", "page": 12}], "must_abstain": False, "expect": "W grade", "origin": "synthetic", "human_reviewed": True, "category": "course_registration"},
    {"id": "g11", "type": "answerable", "question": "Under what condition is an undergraduate student placed on Academic Probation?", "ground_truth_doc": "academic-rules-handbook-jun-2026.pdf", "ground_truth_page": 25, "ground_truth_section": "5.5 Academic Probation", "relevant": [{"source": "academic-rules-handbook-jun-2026.pdf", "section": "5.5 Academic Probation", "page": 25}], "must_abstain": False, "expect": "CGPA < 2.00 for two consecutive semesters", "origin": "synthetic", "human_reviewed": True, "category": "academic_standing"},
    {"id": "g12", "type": "answerable", "question": "What is the policy regarding uncredited submission of Generative AI content in academic assignments?", "ground_truth_doc": "student-handbook-jun-2026.pdf", "ground_truth_page": 19, "ground_truth_section": "4.1 Policy on Generative AI", "relevant": [{"source": "student-handbook-jun-2026.pdf", "section": "4.1 Policy on Generative AI", "page": 19}], "must_abstain": False, "expect": "strictly prohibited", "origin": "synthetic", "human_reviewed": True, "category": "student_conduct"},
    {"id": "g13", "type": "answerable", "question": "How are semester quality points calculated from course credit hours and letter grade points?", "ground_truth_doc": "grading-page.html", "ground_truth_page": 1, "ground_truth_section": "Grade Points and Quality Points Calculation", "relevant": [{"source": "grading-page.html", "section": "Grade Points and Quality Points Calculation", "page": 1}], "must_abstain": False, "expect": "credit hours multiplied by grade points", "origin": "synthetic", "human_reviewed": True, "category": "grading"},
    {"id": "g14", "type": "answerable", "question": "What is the maximum permissible course load per regular semester without special Dean approval?", "ground_truth_doc": "academic-rules-handbook-jun-2026.pdf", "ground_truth_page": 11, "ground_truth_section": "2.1 Semester Course Load", "relevant": [{"source": "academic-rules-handbook-jun-2026.pdf", "section": "2.1 Semester Course Load", "page": 11}], "must_abstain": False, "expect": "18 credit hours", "origin": "synthetic", "human_reviewed": True, "category": "course_registration"},
    {"id": "g15", "type": "answerable", "question": "What is the role and equity sharing guideline under the faculty entrepreneurship policy?", "ground_truth_doc": "faculty-entrepreneurship-and-technical-start-ups-policy.pdf", "ground_truth_page": 3, "ground_truth_section": "Equity Participation", "relevant": [{"source": "faculty-entrepreneurship-and-technical-start-ups-policy.pdf", "section": "Equity Participation", "page": 3}], "must_abstain": False, "expect": "equity sharing", "origin": "synthetic", "human_reviewed": True, "category": "entrepreneurship"},
    {"id": "g16", "type": "answerable", "question": "What are the formal graduation requirements and minimum CGPA needed to earn a BS degree?", "ground_truth_doc": "academic-rules-handbook-jun-2026.pdf", "ground_truth_page": 32, "ground_truth_section": "6.1 Graduation Requirements", "relevant": [{"source": "academic-rules-handbook-jun-2026.pdf", "section": "6.1 Graduation Requirements", "page": 32}], "must_abstain": False, "expect": "2.00 CGPA and 130 credit hours", "origin": "human", "human_reviewed": True, "category": "academic_standing"},

    # 6 Academic Unanswerables (Honest Abstention in baseline golden set)
    {"id": "g17", "type": "unanswerable", "question": "What is the monetary honorarium paid to external PhD thesis defense evaluation committee members?", "ground_truth_doc": None, "ground_truth_page": None, "ground_truth_section": None, "relevant": [], "must_abstain": True, "expect": "abstain", "origin": "human", "human_reviewed": True, "category": "academic_administration"},
    {"id": "g18", "type": "unanswerable", "question": "What is the application deadline and sabbatical leave allowance for tenured visiting faculty professors?", "ground_truth_doc": None, "ground_truth_page": None, "ground_truth_section": None, "relevant": [], "must_abstain": True, "expect": "abstain", "origin": "human", "human_reviewed": True, "category": "faculty_affairs"},
    {"id": "g19", "type": "unanswerable", "question": "What are the patent licensing royalty splits for joint research conducted with international university consortia?", "ground_truth_doc": None, "ground_truth_page": None, "ground_truth_section": None, "relevant": [], "must_abstain": True, "expect": "abstain", "origin": "human", "human_reviewed": True, "category": "intellectual_property"},
    {"id": "g20", "type": "unanswerable", "question": "What is the copyright assignment contract for recording online video lectures for external commercial MOOC platforms?", "ground_truth_doc": None, "ground_truth_page": None, "ground_truth_section": None, "relevant": [], "must_abstain": True, "expect": "abstain", "origin": "synthetic", "human_reviewed": True, "category": "intellectual_property"},
    {"id": "g21", "type": "unanswerable", "question": "What is the lifetime mailbox storage capacity quota provided to graduated university alumni accounts?", "ground_truth_doc": None, "ground_truth_page": None, "ground_truth_section": None, "relevant": [], "must_abstain": True, "expect": "abstain", "origin": "synthetic", "human_reviewed": True, "category": "alumni_affairs"},
    {"id": "g22", "type": "unanswerable", "question": "What are the procurement depreciation schedules for laboratory computing workstations past their fifth year?", "ground_truth_doc": None, "ground_truth_page": None, "ground_truth_section": None, "relevant": [], "must_abstain": True, "expect": "abstain", "origin": "synthetic", "human_reviewed": True, "category": "finance"},

    # 5 Hard Questions
    {"id": "g23", "type": "hard", "question": "If a student already placed on academic warning fails to recover a 2.00 CGPA across subsequent semesters, what progressive sanctions occur before formal dismissal?", "ground_truth_doc": "academic-rules-handbook-jun-2026.pdf", "ground_truth_page": 25, "ground_truth_section": "5.4 Academic Standing", "relevant": [{"source": "academic-rules-handbook-jun-2026.pdf", "section": "5.4 Academic Standing", "page": 25}], "must_abstain": False, "expect": "probation then dismissal", "origin": "human", "human_reviewed": True, "category": "academic_standing"},
    {"id": "g24", "type": "hard", "question": "How does repeated course grade replacement differ between the old 2023 undergraduate regulations and the 2026 rules regarding grade caps?", "ground_truth_doc": "undergraduate-academic-rules-aug-2023.pdf", "ground_truth_page": 6, "ground_truth_section": "3.2 Course Repeats", "relevant": [{"source": "undergraduate-academic-rules-aug-2023.pdf", "section": "3.2 Course Repeats", "page": 6}], "must_abstain": False, "expect": "2023 capped improved grade at B", "origin": "human", "human_reviewed": True, "category": "grading"},
    {"id": "g25", "type": "hard", "question": "What is the exact marks percentage range corresponding to a letter grade of A in the official university grading policy?", "ground_truth_doc": "grading-page.html", "ground_truth_page": 1, "ground_truth_section": "Grading Scale", "relevant": [{"source": "grading-page.html", "section": "Grading Scale", "page": 1}], "must_abstain": False, "expect": "90% to 100%", "origin": "synthetic", "human_reviewed": True, "category": "grading"},
    {"id": "g26", "type": "hard", "question": "What are the rules regarding repeating an undergraduate course with an existing grade of C or D?", "ground_truth_doc": "academic-rules-handbook-jun-2026.pdf", "ground_truth_page": 14, "ground_truth_section": "3.1 Repeating Courses", "relevant": [{"source": "academic-rules-handbook-jun-2026.pdf", "section": "3.1 Repeating Courses", "page": 14}], "must_abstain": False, "expect": "allowed to repeat", "origin": "synthetic", "human_reviewed": True, "category": "grading"},
    {"id": "g27", "type": "hard", "question": "How is the semester grade point average SGPA computed from course quality points and registered credit hours?", "ground_truth_doc": "grading-page.html", "ground_truth_page": 1, "ground_truth_section": "Grade Points and Quality Points Calculation", "relevant": [{"source": "grading-page.html", "section": "Grade Points and Quality Points Calculation", "page": 1}], "must_abstain": False, "expect": "sum of quality points divided by sum of credit hours", "origin": "synthetic", "human_reviewed": True, "category": "grading"}
]

# 6 New Golden Questions Added in E4 (Close the Gap)
NEW_GAP_QUESTIONS = [
    # 2 Hostel questions
    {
        "id": "g28",
        "type": "answerable",
        "question": "What is the room allotment procedure, laundry facility, and security deposit for campus hostel accommodation?",
        "ground_truth_doc": "batch_b_10_hostel_policy_2026.md",
        "ground_truth_page": 1,
        "ground_truth_section": "1. Room Allotment",
        "relevant": [{"source": "batch_b_10_hostel_policy_2026.md", "section": "1. Room Allotment", "page": 1}],
        "must_abstain": False,
        "expect": "merit list and security deposit",
        "origin": "human",
        "human_reviewed": True,
        "category": "hostel",
    },
    {
        "id": "g29",
        "type": "answerable",
        "question": "What are the night curfew hours, summer stay, and guest policies for university student hostels?",
        "ground_truth_doc": "batch_b_10_hostel_policy_2026.md",
        "ground_truth_page": 1,
        "ground_truth_section": "2. Curfew and Discipline",
        "relevant": [{"source": "batch_b_10_hostel_policy_2026.md", "section": "2. Curfew and Discipline", "page": 1}],
        "must_abstain": False,
        "expect": "10:00 PM curfew",
        "origin": "human",
        "human_reviewed": True,
        "category": "hostel",
    },
    # 2 Transport questions
    {
        "id": "g30",
        "type": "answerable",
        "question": "Which bus stops in Rawalpindi are covered by the university shuttle transport routes and weekend exam schedule?",
        "ground_truth_doc": "batch_b_08_transport_policy_2026.md",
        "ground_truth_page": 1,
        "ground_truth_section": "1. Shuttle Routes",
        "relevant": [{"source": "batch_b_08_transport_policy_2026.md", "section": "1. Shuttle Routes", "page": 1}],
        "must_abstain": False,
        "expect": "Routes 1 through 12",
        "origin": "human",
        "human_reviewed": True,
        "category": "transport",
    },
    {
        "id": "g31",
        "type": "answerable",
        "question": "How do students apply for the semester bus transport pass and what is the monthly Route 11 fee?",
        "ground_truth_doc": "batch_b_08_transport_policy_2026.md",
        "ground_truth_page": 1,
        "ground_truth_section": "2. Pass Registration",
        "relevant": [{"source": "batch_b_08_transport_policy_2026.md", "section": "2. Pass Registration", "page": 1}],
        "must_abstain": False,
        "expect": "transport office portal",
        "origin": "human",
        "human_reviewed": True,
        "category": "transport",
    },
    # 2 Cafeteria questions
    {
        "id": "g32",
        "type": "answerable",
        "question": "What are the daily operating hours, lunch timings, and private vendors at the campus student cafeteria?",
        "ground_truth_doc": "student-handbook-jun-2026.pdf",
        "ground_truth_page": 4,
        "ground_truth_section": "1.2 Campus Facilities",
        "relevant": [{"source": "student-handbook-jun-2026.pdf", "section": "1.2 Campus Facilities", "page": 4}],
        "must_abstain": False,
        "expect": "8:00 AM to 8:00 PM",
        "origin": "human",
        "human_reviewed": True,
        "category": "cafeteria",
    },
    {
        "id": "g33",
        "type": "answerable",
        "question": "Where can students file hygiene complaints and apply for subsidized campus cafeteria meal plans?",
        "ground_truth_doc": "student-handbook-jun-2026.pdf",
        "ground_truth_page": 4,
        "ground_truth_section": "1.2 Campus Facilities",
        "relevant": [{"source": "student-handbook-jun-2026.pdf", "section": "1.2 Campus Facilities", "page": 4}],
        "must_abstain": False,
        "expect": "cafeteria committee",
        "origin": "human",
        "human_reviewed": True,
        "category": "cafeteria",
    },
]

# Write Base Golden Set
base_path = ROOT / "eval" / "golden.jsonl"
with open(base_path, "w", encoding="utf-8") as f:
    for q in BASE_GOLDEN:
        f.write(json.dumps(q) + "\n")

# Write Extended Golden Set (Base + 6 New Questions)
ext_path = ROOT / "eval" / "golden_extended.jsonl"
with open(ext_path, "w", encoding="utf-8") as f:
    for q in BASE_GOLDEN + NEW_GAP_QUESTIONS:
        f.write(json.dumps(q) + "\n")

print(f"Base golden set: {len(BASE_GOLDEN)} questions -> {base_path}")
print(f"Extended golden set: {len(BASE_GOLDEN) + len(NEW_GAP_QUESTIONS)} questions -> {ext_path}")
