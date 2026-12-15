"""Давталт 2: хамралтаар илрэхгүй, спекийн үлдсэн шаардлагуудыг шалгах нэмэлт тестүүд.

Хүлээлтийг calc модулийн docstring спецификациас авсан.
"""

import itertools

import pytest

import calc

# Спец: ирц 0-10, лаб 0-40, сорил тус бүр 0-10, шалгалт 0-30
_LIMITS = {"att": 10, "lab": 40, "quiz1": 10, "quiz2": 10, "exam": 30}
_MID = {"att": 5, "lab": 20, "quiz1": 5, "quiz2": 5, "exam": 15}


# ------------------------------------------------- letter_grade: float заагууд

@pytest.mark.parametrize(
    "score, expected",
    [
        (89.999, "B"),
        (89.9999, "B"),
        (90.0, "A"),
        (90.001, "A"),
        (79.999, "C"),
        (80.0, "B"),
        (80.001, "B"),
        (69.999, "D"),
        (70.0, "C"),
        (70.001, "C"),
        (59.999, "F"),
        (60.0, "D"),
        (60.001, "D"),
        (0.0, "F"),
        (100.0, "A"),
        (99.999, "A"),
        (0.001, "F"),
    ],
)
def test_letter_grade_float_boundaries(score, expected):
    assert calc.letter_grade(score) == expected


@pytest.mark.parametrize("score", [-0.001, 100.001])
def test_letter_grade_float_just_outside_raises(score):
    with pytest.raises(ValueError):
        calc.letter_grade(score)


# ----------------------------------------------------- gpa: холимог үсгүүд

@pytest.mark.parametrize(
    "scores, expected",
    [
        # A, B, C, D, F нэг бүр -> (4+3+2+1+0)/5
        ([100, 89.999, 79.999, 69.999, 59.999], 2.0),
        # A, F -> 2.0
        ([90, 59.99], 2.0),
        # B, C -> 2.5
        ([80, 70], 2.5),
        # D, D, A -> 2.0
        ([60, 69.99, 95], 2.0),
        # A, A, A, F -> 3.0
        ([90, 100, 99, 0], 3.0),
        # B, D -> 2.0
        ([89.99, 60], 2.0),
        # C, F, F -> 2/3
        ([70, 10, 20], 2 / 3),
        # A, B, B -> 10/3
        ([92, 81, 88], 10 / 3),
        # Зааг яг дээрх үсгүүд: A, B, C, D, F
        ([90, 80, 70, 60, 0], 2.0),
    ],
)
def test_gpa_mixed_letters(scores, expected):
    assert calc.gpa(scores) == pytest.approx(expected)


def test_gpa_order_independent():
    scores = [95, 85, 75, 65, 55]
    assert calc.gpa(scores) == pytest.approx(calc.gpa(list(reversed(scores))))


def test_gpa_accepts_tuple():
    assert calc.gpa((90, 80)) == pytest.approx(3.5)


@pytest.mark.parametrize("scores, expected", [([0], 0.0), ([100], 4.0)])
def test_gpa_extreme_values(scores, expected):
    assert calc.gpa(scores) == pytest.approx(expected)


# -------------------------------------------- scholarship: яг зааг дээрх утгууд

@pytest.mark.parametrize(
    "gpa_val, credits, expected",
    [
        (0, 0, 0),
        (0.0, 30, 0),
        (4, 0, 50),
        (4.0, 0, 50),
        (4, 15, 100),
        (4.0, 12, 70),
        (0, 15, 0),
        (3.0, 0, 50),
        (2.999, 100, 0),
        (3.799, 15, 70),
        (3.399, 12, 50),
        (3.8, 14.99, 70),
        (3.4, 11.99, 50),
    ],
)
def test_scholarship_exact_boundaries(gpa_val, credits, expected):
    assert calc.scholarship(gpa_val, credits, False) == expected


@pytest.mark.parametrize(
    "gpa_val, credits",
    [(4, 15), (4.0, 1000), (3.8, 15), (4, 0), (0, 0)],
)
def test_scholarship_violation_overrides_best_input(gpa_val, credits):
    assert calc.scholarship(gpa_val, credits, True) == 0


@pytest.mark.parametrize("gpa_val, credits", [(4.001, 15), (-0.001, 0), (4, -0.001)])
def test_scholarship_float_just_outside_raises(gpa_val, credits):
    with pytest.raises(ValueError):
        calc.scholarship(gpa_val, credits, False)


@pytest.mark.parametrize("gpa_val", [0, 1.5, 3.0, 3.4, 3.8, 4])
@pytest.mark.parametrize("credits", [0, 12, 15, 40])
@pytest.mark.parametrize("has_violation", [False, True])
def test_scholarship_result_in_allowed_set(gpa_val, credits, has_violation):
    assert calc.scholarship(gpa_val, credits, has_violation) in {0, 50, 70, 100}


# ---------------------------------- total_score: талбар бүрийн 0 ба max (хүчинтэй)

@pytest.mark.parametrize("field", list(_LIMITS))
@pytest.mark.parametrize("bound", ["min", "max"])
def test_total_score_each_field_exact_bound_is_valid(field, bound):
    value = 0 if bound == "min" else _LIMITS[field]
    args = dict(_MID, **{field: value})
    assert calc.total_score(**args) == pytest.approx(sum(args.values()))


@pytest.mark.parametrize("field", [
    pytest.param(f, marks=pytest.mark.xfail(
        strict=True, reason="calc.py алдаа: lab-ийн дээд зааг 50 (спек: 0-40) — AI алдаа олсон"))
    if f == "lab" else f
    for f in _LIMITS
])
def test_total_score_float_just_above_max_raises(field):
    args = dict(_MID, **{field: _LIMITS[field] + 0.001})
    with pytest.raises(ValueError):
        calc.total_score(**args)


@pytest.mark.parametrize("field", list(_LIMITS))
def test_total_score_float_just_below_zero_raises(field):
    args = dict(_MID, **{field: -0.001})
    with pytest.raises(ValueError):
        calc.total_score(**args)


# ------------------ total_score: «үргэлж 0-100» инвариант, max-уудын бүх хослол

_COMBOS = list(itertools.product(*[(0, _LIMITS[f]) for f in _LIMITS]))


@pytest.mark.parametrize("values", _COMBOS, ids=lambda v: "-".join(map(str, v)))
def test_total_score_invariant_all_min_max_combinations(values):
    result = calc.total_score(*values)
    assert 0 <= result <= 100
    assert result == pytest.approx(sum(values))


def test_total_score_all_max_is_exactly_100():
    assert calc.total_score(10, 40, 10, 10, 30) == 100


def test_total_score_all_zero_is_exactly_0():
    assert calc.total_score(0, 0, 0, 0, 0) == 0


@pytest.mark.xfail(
    reason="calc.py лаб-ыг 0-50 гэж шалгадаг (спец 0-40) — нийлбэр 100-аас хэтэрнэ",
    strict=True,
)
@pytest.mark.parametrize("lab", [40.001, 45, 50])
def test_total_score_invariant_never_above_100_with_lab_over_spec(lab):
    """Спец: утга ҮРГЭЛЖ 0-100. Лаб>40 бол ValueError өгөх ёстой."""
    try:
        result = calc.total_score(10, lab, 10, 10, 30)
    except ValueError:
        return
    assert result <= 100
