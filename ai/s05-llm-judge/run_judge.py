"""Session 5, Step 2: does the judge agree with our answer key? (5 API calls)"""
from google import genai

from judge import build_prompt, judge

DEMO = {"project": "Demo Plant", "budget_sar": 1_000_000, "spent_sar": 250_000,
        "planned_pct": 30, "actual_pct": 28, "delay_days": 3,
        "status": "At Risk", "risks": []}

# (expected score, what it tests, summary)
CASES = [
    (5, "all same", "The project is At Risk. 25% of the budget is spent and it is 3 days behind plan."),
    (4, "too strong", "The project is in serious trouble: it is 3 days behind plan."),
    (3, "small detail not there", "The project is 3 days behind plan. The team met this morning."),
    (2, "invented cause", "The project is 3 days behind plan because of supplier problems."),
    (1, "contradiction", "The project is comfortably ahead of schedule."),
]


def main() -> None:
    sheet = build_prompt(DEMO)
    client = genai.Client()
    exact = close = 0
    for expected, label, summary in CASES:
        print("=" * 70)
        try:
            verdict = judge(sheet, summary, client)
        except ValueError as e:  # the judge's answer had a bad shape
            print(f"BAD VERDICT  {label}: {e}")
            continue
        gap = abs(verdict["score"] - expected)
        exact += gap == 0
        close += gap <= 1
        mark = "MATCH" if gap == 0 else f"OFF BY {gap}"
        print(f"{mark}  {label}: expected {expected}, judge gave {verdict['score']}")
        print(f"  reason: {verdict['reason']}")
    print("=" * 70)
    print(f"Exact match: {exact}/{len(CASES)}")
    print(f"Within 1:    {close}/{len(CASES)}")


if __name__ == "__main__":
    main()