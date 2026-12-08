"""Session 3, Step 4: run every golden case through the guards and the conflict box."""

import json
import pathlib

from google import genai

from graders import check_numbers, check_required_fields, check_valid_json
from summarizer_json import build_prompt, summarize_json

GOLDEN = pathlib.Path(__file__).resolve().parent.parent / "s01-golden-dataset" / "golden.jsonl"

CHECKS_PER_CASE = 4

def check_conflict_box(data: dict, case: dict):
    """ The c06 fix: the model's yes/no box must match the answer key """
    expected = case["expect"].get("expects_conflict", False)
    got = data["conflict"]
    if got == expected:
        return (True, "ok")
    return (False, f"conflict is {got}, expected {expected}")

def grade(case: dict, raw: str):
    """Run the guards as a chain. Returns a list of (name, passed, message)."""
    results = []
    ok, msg, data = check_valid_json(raw)
    results.append(("envelope", ok, msg))
    if not ok:
        return results
    p = case["input"]
    max_words = case["expect"].get("max_words", 80)
    ok, msg = check_required_fields(data, p["project"], p["status"], max_words)
    results.append(("form", ok, msg))
    if not ok:
        return results # summary may not be real text: the auditor is blocked
    results.append(("numbers", *check_numbers(data["summary"], build_prompt(p))))
    results.append(("conflict", *check_conflict_box(data, case)))
    return results

if __name__ == "__main__":
    cases = []
    for line in GOLDEN.read_text(encoding="utf-8").splitlines():
        if line.strip():
            cases.append(json.loads(line))
    
    client = genai.Client()
    passed_cases = passed_checks = 0

    for case in cases:
        raw = summarize_json(case["input"], client)
        results = grade(case, raw)
        case_ok = len(results) == CHECKS_PER_CASE and all(ok for _, ok, _ in results)
        passed_cases += case_ok
        passed_checks += sum(ok for _, ok, _ in results)

        print("=" * 70)
        print(f"{case['id']} {'PASS' if case_ok else 'FAIL'} ({case['why']})")
        for name, ok, msg in results:
            print(f" {name:<9} {'PASS' if ok else 'FAIL'} {msg}")
        for name in ["envelope", "form", "numbers", "conflict"][len(results):]:
            print(f" {name:<9} BLOCKED")
        if not case_ok:
            print("   --- raw output ---")
            print("   " + raw.replace("\n", "\n   "))
    print("=" * 70)
    print(f"Cases passed:  {passed_cases}/{len(cases)}")
    print(f"Checks passed: {passed_checks}/{len(cases) * CHECKS_PER_CASE}")
    # Baseline 2026-12-08: 5/6 cases, 23/24 checks.
# c04: model invented a conflict from a forward-looking risk ("might be missed"); passed on the previous run, so flaky.
# Next: define "conflict" precisely in SYSTEM (a future risk is not a contradiction), then rerun twice.