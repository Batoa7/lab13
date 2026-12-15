"""Second-pass pytest tests for calc.py, derived from the module docstring spec.

Covers exact-boundary valid inputs, float boundaries, mixed-grade GPA,
violation/best-input scholarship cases, and the total_score 0-100 invariant.
"""

import itertools
import sys
from pathlib import Path

import pytest

# Make the project root (where calc.py lives) importable regardless of how pytest is invoked.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import calc  # noqa: E402


# ---------------------------------------------------------------------------
# letter_grade: exact and float boundaries
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "score, expected",
    [
        (89.999, "B"),
        (90.0, "A"),
        (79.999, "C"),
        (69.999, "D"),
        (59.999, "F"),
        (0.0, "F"),
        (100.0, "A"),
    ],
)
def test_letter_grade_float_boundaries(score, expected):
    assert calc.letter_grade(score) == expected


# ---------------------------------------------------------------------------
# gpa: 0/4 extremes and mixed letter grades
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "scores, expected",
    [
        ([100, 89.999, 79.999, 69.999, 59.999], 2.0),  # A, B, C, D, F -> (4+3+2+1+0)/5
        ([90, 0, 90, 0], 2.0),                         # A, F, A, F
        ([80, 60, 70, 95], 2.5),                       # B, D, C, A -> (3+1+2+4)/4
        ([0, 0, 0], 0.0),
        ([100, 100, 100], 4.0),
    ],
)
def test_gpa_mixed_grades(scores, expected):
    assert calc.gpa(scores) == pytest.approx(expected)


# ---------------------------------------------------------------------------
# scholarship: extremes, violation, best input
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "gpa_val, credits, expected",
    [
        (0.0, 0, 0),       # gpa lower bound, credits lower bound
        (4.0, 0, 50),      # gpa upper bound, but not enough credits for higher tiers
        (4.0, 12, 70),     # 12 credits meets the 70 tier only
        (4.0, 15, 100),    # best tier
        (4.0, 1000, 100),  # very large credits still capped at 100
    ],
)
def test_scholarship_extreme_valid_inputs(gpa_val, credits, expected):
    assert calc.scholarship(gpa_val, credits, False) == expected


def test_scholarship_best_input_with_violation_is_zero():
    assert calc.scholarship(4.0, 100, True) == 0


def test_scholarship_zero_gpa_with_violation_is_zero():
    assert calc.scholarship(0.0, 0, True) == 0


# ---------------------------------------------------------------------------
# total_score: exact boundaries and 0-100 invariant
# ---------------------------------------------------------------------------

MAXIMA = (10, 40, 10, 10, 30)
MINIMA = (0, 0, 0, 0, 0)


@pytest.mark.parametrize(
    "combo",
    list(itertools.product(*zip(MINIMA, MAXIMA))),
    ids=lambda c: "-".join(str(v) for v in c),
)
def test_total_score_invariant_over_min_max_combinations(combo):
    result = calc.total_score(*combo)
    assert result == sum(combo)
    assert 0 <= result <= 100


@pytest.mark.parametrize("field_index", range(5))
def test_total_score_each_field_at_max_others_at_zero(field_index):
    args = [0, 0, 0, 0, 0]
    args[field_index] = MAXIMA[field_index]
    assert calc.total_score(*args) == MAXIMA[field_index]


@pytest.mark.parametrize(
    "args, expected",
    [
        ((10, 40, 10, 10, 30), 100),
        ((9, 39, 9, 9, 29), 95),
        ((1, 1, 1, 1, 1), 5),
    ],
)
def test_total_score_near_maximum(args, expected):
    assert calc.total_score(*args) == expected
