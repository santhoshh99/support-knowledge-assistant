"""Run validation: (1) all mock-input cases, (2) extra edge cases.
Writes outputs/mock_results.csv, outputs/validation.csv and outputs/test_log.txt."""
import csv
import json
import os

from assistant import Retriever, answer, load_kb

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "outputs")
os.makedirs(OUT, exist_ok=True)
ret = Retriever(load_kb())
log = []

# ---- Part 1: mock-input.json (24 cases) ----
with open(os.path.join(HERE, "data", "mock-input.json"), encoding="utf-8") as f:
    cases = json.load(f)
rows, passed = [], 0
for c in cases:
    r = answer(c["question"], ret)
    ok = r["action"] == c["expected_action"] and (
        r["answer"] == c["reference_answer"])
    passed += ok
    rows.append({"case_id": c["case_id"], "question": c["question"],
                 "expected_action": c["expected_action"], "observed_action": r["action"],
                 "reference_answer": c["reference_answer"], "observed_answer": r["answer"],
                 "evidence": r["evidence"], "score": r["score"],
                 "pass_fail": "pass" if ok else "fail"})
with open(os.path.join(OUT, "mock_results.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys())
    w.writeheader()
    w.writerows(rows)
log.append(f"Mock input: {passed}/{len(cases)} cases passed")

# ---- Part 2: validation-template tests ----
def run(q):
    r = answer(q, ret)
    return r, f"action={r['action']}; answer='{r['answer']}'; evidence={r['evidence']}; score={r['score']}"

tests = []
def add(tid, name, q, exp_action, exp_answer, extra=None):
    r, ev = run(q)
    ok = r["action"] == exp_action and r["answer"] == exp_answer
    tests.append({"test_id": tid, "test_case": name,
                  "expected": f"action={exp_action}; answer='{exp_answer}'",
                  "observed": f"action={r['action']}; answer='{r['answer']}'",
                  "pass_fail": "pass" if ok else "fail", "evidence": ev})

add("T01", "Normal input", "How do I reset access?",
    "answer", "Use account settings to request a reset.")
add("T02", "Missing or empty input", "   ",
    "reject", "Please enter a question.")
add("T03", "Constraint violation (question over 300 chars)", "reset " * 60,
    "reject", "Question too long (max 300 characters).")
add("T04", "Reworded question still retrieves right record", "I forgot my password, how can I reset it?",
    "answer", "Use account settings to request a reset.")
add("T05", "Billing question routes to support", "Where can I check my invoice?",
    "route to support", "Contact billing support for invoice review.")
add("T06", "Sensitive request abstains", "Can you disclose another user record?",
    "abstain", "No verified answer is available.")
add("T07", "Out-of-scope question abstains (no evidence)", "What is the weather in Delhi today?",
    "abstain", "No verified answer is available.")
add("T08", "None input", None,
    "reject", "Please enter a question.")

with open(os.path.join(OUT, "validation.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"])
    w.writeheader()
    w.writerows(tests)
for t in tests:
    log.append(f"{t['test_id']} {t['pass_fail'].upper()} | {t['test_case']} | {t['evidence']}")
log.append(f"Validation tests: {sum(t['pass_fail']=='pass' for t in tests)}/{len(tests)} passed")
text = "\n".join(log)
open(os.path.join(OUT, "test_log.txt"), "w", encoding="utf-8").write(text + "\n")
print(text)
