import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

in_domain_queries = [
    ("l01", "What minimum CGPA does a student need to maintain to stay off academic warning?", "academic_standing"),
    ("l02", "What is the mandatory attendance percentage required to be eligible for terminal exams?", "attendance"),
    ("l03", "What is the minimum passing threshold percentage of absolute marks in an undergraduate course?", "grading"),
    ("l04", "What grade point numerical value is assigned to a letter grade of B+?", "grading"),
    ("l05", "What is the minimum grade required to satisfy downstream prerequisite requirements in computing?", "grading"),
    ("l06", "What is the regular per credit hour tuition fee for BS undergraduate programs?", "fee_structure"),
    ("l07", "What percentage of tuition fee is refunded if withdrawal is submitted during the second week of classes?", "fee_structure"),
    ("l08", "What semester GPA qualifies an undergraduate student for placement on the Dean's Honour List?", "academic_standing"),
    ("l09", "What are the rules regarding incomplete grade I resolution timeline?", "grading"),
    ("l10", "What notation appears on transcript for courses dropped between week 2 and week 10 under 2026 rules?", "course_registration"),
    ("l11", "Under what condition is an undergraduate student placed on Academic Probation?", "academic_standing"),
    ("l12", "What is the university policy regarding uncredited submission of Generative AI content in assignments?", "student_conduct"),
    ("l13", "How are semester quality points calculated from course credit hours and letter grade points?", "grading"),
    ("l14", "What is the maximum permissible course load per regular semester without special Dean approval?", "course_registration"),
    ("l15", "What is the role and equity sharing guideline under the faculty entrepreneurship policy?", "entrepreneurship"),
    ("l16", "What are the formal graduation requirements and minimum CGPA needed to earn a BS degree?", "academic_standing"),
    ("l17", "If a student on academic warning fails to recover a 2.00 CGPA across semesters, what sanctions occur?", "academic_standing"),
    ("l18", "How does repeated course grade replacement differ between old 2023 regulations and 2026 rules?", "grading"),
    ("l19", "What is the exact marks percentage range corresponding to a letter grade of A in grading policy?", "grading"),
    ("l20", "What CGPA is required to avoid academic warning in undergraduate studies?", "academic_standing"),
    ("l21", "What attendance percentage is strictly mandated to sit for terminal final exams?", "attendance"),
    ("l22", "Can an undergraduate student take an overload beyond 18 credit hours per regular semester?", "course_registration"),
    ("l23", "What is the deadline for resolving an incomplete grade I before it turns into an F?", "grading"),
    ("l24", "What are the disciplinary penalties for academic dishonesty and cheating in final exams?", "student_conduct"),
    ("l25", "How is the semester grade point average SGPA computed from quality points?", "grading"),
    ("l26", "What is the tuition fee refund schedule if admission is canceled after classes start?", "fee_structure"),
    ("l27", "What is the minimum grade point average needed for placement on the Dean's List?", "academic_standing"),
    ("l28", "What is the policy for repeating a course with an existing grade of C or D?", "grading"),
]

out_of_domain_queries = [
    ("l29", "What is the room allotment procedure and security deposit for campus hostel accommodation?", "hostel"),
    ("l30", "Can hostel residents stay in their rooms during the summer semester break?", "hostel"),
    ("l31", "What are the night curfew hours and guest policies for university student hostels?", "hostel"),
    ("l32", "Are laundry and ironing facilities included in the hostel accommodation charges?", "hostel"),
    ("l33", "Which bus stops in Rawalpindi are covered by the university shuttle transport routes?", "transport"),
    ("l34", "How do students apply for the semester bus transport pass and smart card?", "transport"),
    ("l35", "What is the monthly transport fee for university shuttle service Route 11 covering Rawalpindi?", "transport"),
    ("l36", "Are transport shuttle routes operational during weekend examination sessions?", "transport"),
    ("l37", "What are the daily operating hours and lunch timings at the campus student cafeteria?", "cafeteria"),
    ("l38", "Is there a subsidized student lunch meal plan or monthly mess card available on campus?", "cafeteria"),
    ("l39", "What private food vendors and tea stalls operate inside the student center?", "cafeteria"),
    ("l40", "Where can students file hygiene complaints regarding cafeteria food quality?", "cafeteria"),
]

records = []
for qid, text, topic in in_domain_queries:
    records.append({"id": qid, "query": text, "expected_domain": "in_domain", "topic": topic})
for qid, text, topic in out_of_domain_queries:
    records.append({"id": qid, "query": text, "expected_domain": "out_of_domain", "topic": topic})

out_path = ROOT / "eval" / "live_query_log.jsonl"
with open(out_path, "w", encoding="utf-8") as f:
    for r in records:
        f.write(json.dumps(r) + "\n")

print(f"Wrote {len(records)} live queries (28 in-domain, 12 out-of-domain) to {out_path}")
