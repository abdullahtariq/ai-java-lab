""" Session 3, Step 2: tests for the three guards. Plain Python 0 API calls. """

import pytest

from graders import check_valid_json, check_required_fields, check_numbers

GOOD = '{"project": "Demo", "status": "On Track", "conflict": false, "summary":"All fine." }'

# --- Grader 1: the envelope guard --- 
def test_valid_json_accepts_good_envelope():
    passed, msg, data = check_valid_json(GOOD)
    assert passed is True, msg
    assert msg == "ok"
    assert data["project"] == "Demo"

@pytest.mark.parametrize(
    "output, reason",
    [
        ("  ", "empty output"),
        ("```json\n"+ GOOD + "\n```", "markdown fences"),
        ("Here is the summary: " + GOOD, "not valid JSON"),
        ('{"project": "Demo", "status":', "not valid JSON"),
        ('["Demo", "On Track"]', "expected a JSON object")
    ],
    ids= ["empty", "fenced", "preamble", "cut off", "a list"],
)

def test_valid_json_rejects_broken_envelopes(output, reason):
    passed, msg, data = check_valid_json(output)
    assert passed is False
    assert reason in msg
    assert data is None

# --- Grader 2: the form clerk ---

BASE = {"project": "Demo", "status": "On Track", "conflict": False, "summary": "All fine."}

def clerk(form):
    """Run the form clerk with the same expected project and status every time."""
    return check_required_fields(form, project="Demo", status="On Track")

def test_clerk_accepts_good_form():
    passed, msg = clerk(BASE)
    assert passed is True
    assert msg == "ok"

@pytest.mark.parametrize(
    "form, reason",
    [
        ({k: v for k, v in BASE.items() if k != "conflict"}, "missing 'conflict'"),
        ({**BASE, "conflict": "false"}, "'conflict' should be bool"),
        ({**BASE, "project": "Other"}, "project is 'Other'"),
        ({**BASE, "status": "on track"}, "status is 'on track'"),
        ({**BASE, "summary": "   "}, "summary is empty"),
        ({**BASE, "summary": "word " * 81}, "81 words"),
    ],
    ids = ["missing box", "text tick", "wrong project", "wrong status", "empty summary", "too long"],
    
)

def test_clerk_rejects_broken_forms(form, reason):
    passed, msg = clerk(form)
    assert passed is False
    assert reason in msg

def test_clerk_allows_exactly_the_word_limit():
    passed, msg = clerk({**BASE, "summary": "word " * 80})
    assert passed is True

def test_clerk_reports_every_problem_at_once():
    passed, msg = clerk({**BASE, "status": "on track", "summary": "word "* 81})
    assert passed is False
    assert "status is 'on track'" in msg
    assert "81 words" in msg
