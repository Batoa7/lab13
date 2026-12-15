"""Pytest tests for calc.py, written from the module docstring specification."""

import sys
from pathlib import Path

import pytest

# Make the project root (where calc.py lives) importable regardless of how pytest is invoked.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import calc  # noqa: E402


# ---------------------------------------------------------------------------
# letter_grade
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "score, expected",
    [
        (100, "A"),
        (95, "A"),
        (90, "A"),
        (89.99, "B"),
        (80, "B"),
        (79.99, "C"),
        (70, "C"),
        (69.99, "D"),
        (60, "D"),
        (59.99, "F"),
        (0, "F"),
    ],
)
def test_letter_grade_boundaries(score, expected):
    assert calc.letter_grade(score) == expected


@pytest.mark.parametrize("score", [-0.01, -1, 100.01, 150])
def test_letter_grade_out_of_range_raises(score):
    with pytest.raises(ValueError):
        calc.letter_grade(score)


# ---------------------------------------------------------------------------
# gpa
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "scores, expected",
    [
        ([95], 4.0),
        ([0], 0.0),
        ([90, 90], 4.0),
        ([85, 75], 2.5),          # (3 + 2) / 2
        ([100, 0], 2.0),          # (4 + 0) / 2
        ([95, 85, 75, 65, 55], 2.0),  # (4 + 3 + 2 + 1 + 0) / 5
    ],
)
def test_gpa_is_mean_of_grade_points(scores, expected):
    assert calc.gpa(scores) == pytest.approx(expected)


@pytest.mark.parametrize("scores", [[], [101], [-5, 80]])
def test_gpa_invalid_input_raises(scores):
    with pytest.raises(ValueError):
        calc.gpa(scores)


# ---------------------------------------------------------------------------
# scholarship
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "gpa_val, credits, expected",
    [
        (4.0, 15, 100),
        (3.8, 15, 100),
        (3.8, 20, 100),
        (3.79, 15, 70),     # just below the 3.8 threshold
        (3.8, 14, 70),      # just below the 15-credit threshold
        (3.4, 12, 70),
        (3.4, 11, 50),      # just below the 12-credit threshold
        (3.39, 12, 50),     # just below the 3.4 threshold
        (3.0, 0, 50),
        (2.99, 30, 0),      # just below the 3.0 threshold
        (0.0, 0, 0),
    ],
)
def test_scholarship_tiers_and_boundaries(gpa_val, credits, expected):
    assert calc.scholarship(gpa_val, credits, False) == expected


@pytest.mark.parametrize(
    "gpa_val, credits",
    [(4.0, 30), (3.8, 15), (3.0, 0)],
)
def test_scholarship_violation_always_zero(gpa_val, credits):
    assert calc.scholarship(gpa_val, credits, True) == 0


@pytest.mark.parametrize(
    "gpa_val, credits, has_violation",
    [
        (-0.01, 10, False),
        (4.01, 10, False),
        (3.0, -1, False),
        (4.5, 10, True),    # input validation happens before the violation check
    ],
)
def test_scholarship_invalid_input_raises(gpa_val, credits, has_violation):
    with pytest.raises(ValueError):
        calc.scholarship(gpa_val, credits, has_violation)


# ---------------------------------------------------------------------------
# total_score
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "args, expected",
    [
        ((10, 40, 10, 10, 30), 100),  # all maxima
        ((0, 0, 0, 0, 0), 0),         # all minima
        ((5, 20, 5, 5, 15), 50),
        ((1, 2, 3, 4, 5), 15),
        ((10, 0, 0, 0, 0), 10),
        ((0, 40, 0, 0, 0), 40),
        ((0, 0, 0, 0, 30), 30),
    ],
)
def test_total_score_valid(args, expected):
    result = calc.total_score(*args)
    assert result == expected
    assert 0 <= result <= 100


@pytest.mark.parametrize(
    "args",
    [
        (-1, 0, 0, 0, 0),   # attendance below 0
        (11, 0, 0, 0, 0),   # attendance above 10
        (0, -1, 0, 0, 0),   # lab below 0
        (0, 0, -1, 0, 0),   # quiz1 below 0
        (0, 0, 11, 0, 0),   # quiz1 above 10
        (0, 0, 0, -1, 0),   # quiz2 below 0
        (0, 0, 0, 11, 0),   # quiz2 above 10
        (0, 0, 0, 0, -1),   # exam below 0
        (0, 0, 0, 0, 31),   # exam above 30
    ],
)
def test_total_score_component_out_of_range_raises(args):
    with pytest.raises(ValueError):
        calc.total_score(*args)


@pytest.mark.xfail(strict=True, reason="calc.py алдаа: lab-ийн дээд зааг 50 (спек: 0-40) — AI алдаа олсон")
@pytest.mark.parametrize("lab", [41, 45, 50])
def test_total_score_lab_above_spec_maximum_raises(lab):
    # Spec: lab is 0-40. The module currently accepts values up to 50.
    with pytest.raises(ValueError):
        calc.total_score(10, lab, 10, 10, 30)
