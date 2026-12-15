"""calc модулийн pytest тестүүд — хүлээлтийг модулийн docstring спецификациас авсан."""

import pytest

import calc

# Хэсэг C: AI-гийн тест спекийг зөв баримталсан, КОД буруу -> устгахгүй, xfail(strict=True)
XFAIL_LAB_BUG = pytest.mark.xfail(strict=True, reason="calc.py алдаа: lab-ийн дээд зааг 50 (спек: 0-40) — AI алдаа олсон")


# ---------------------------------------------------------------- letter_grade

@pytest.mark.parametrize(
    "score, expected",
    [
        (100, "A"),
        (95, "A"),
        (90, "A"),
        (89.99, "B"),
        (85, "B"),
        (80, "B"),
        (79.99, "C"),
        (75, "C"),
        (70, "C"),
        (69.99, "D"),
        (65, "D"),
        (60, "D"),
        (59.99, "F"),
        (30, "F"),
        (0.01, "F"),
        (0, "F"),
    ],
)
def test_letter_grade_boundaries(score, expected):
    assert calc.letter_grade(score) == expected


@pytest.mark.parametrize("score", [-0.01, -1, -100, 100.01, 101, 1000])
def test_letter_grade_out_of_range_raises(score):
    with pytest.raises(ValueError):
        calc.letter_grade(score)


# ------------------------------------------------------------------------- gpa

@pytest.mark.parametrize(
    "scores, expected",
    [
        ([100], 4.0),
        ([90], 4.0),
        ([89.99], 3.0),
        ([80], 3.0),
        ([70], 2.0),
        ([60], 1.0),
        ([59.99], 0.0),
        ([0], 0.0),
        ([90, 80], 3.5),
        ([95, 85, 75, 65, 55], 2.0),
        ([100, 100, 0], pytest.approx(8 / 3)),
        ([0, 0, 0, 0], 0.0),
        ([90] * 10, 4.0),
    ],
)
def test_gpa_average(scores, expected):
    assert calc.gpa(scores) == pytest.approx(expected)


def test_gpa_empty_list_raises():
    with pytest.raises(ValueError):
        calc.gpa([])


@pytest.mark.parametrize("scores", [[101], [-1], [90, 80, 100.5], [50, -0.01]])
def test_gpa_invalid_score_raises(scores):
    with pytest.raises(ValueError):
        calc.gpa(scores)


def test_gpa_result_in_range():
    result = calc.gpa([100, 0, 85, 72, 61])
    assert 0.0 <= result <= 4.0


# ----------------------------------------------------------------- scholarship

@pytest.mark.parametrize(
    "gpa_val, credits, expected",
    [
        # 100% — gpa>=3.8 ба credits>=15
        (3.8, 15, 100),
        (4.0, 15, 100),
        (4.0, 30, 100),
        (3.9, 20, 100),
        # 100%-ийн зааг алдах -> 70%
        (3.79, 15, 70),
        (3.8, 14, 70),
        # 70% — gpa>=3.4 ба credits>=12
        (3.4, 12, 70),
        (3.6, 14, 70),
        # 70%-ийн зааг алдах -> 50%
        (3.39, 12, 50),
        (3.4, 11, 50),
        (3.8, 11, 50),
        (4.0, 0, 50),
        # 50% — gpa>=3.0
        (3.0, 0, 50),
        (3.0, 20, 50),
        (3.2, 5, 50),
        # 0 — бусад
        (2.99, 20, 0),
        (2.5, 15, 0),
        (0, 0, 0),
    ],
)
def test_scholarship_no_violation(gpa_val, credits, expected):
    assert calc.scholarship(gpa_val, credits, False) == expected


@pytest.mark.parametrize(
    "gpa_val, credits",
    [(4.0, 30), (3.8, 15), (3.4, 12), (3.0, 0), (2.0, 10), (0, 0)],
)
def test_scholarship_violation_returns_zero(gpa_val, credits):
    assert calc.scholarship(gpa_val, credits, True) == 0


@pytest.mark.parametrize(
    "gpa_val, credits",
    [
        (-0.01, 15),
        (-1, 15),
        (4.01, 15),
        (5, 15),
        (3.5, -1),
        (3.5, -0.01),
        (-1, -1),
    ],
)
@pytest.mark.parametrize("has_violation", [False, True])
def test_scholarship_invalid_input_raises(gpa_val, credits, has_violation):
    with pytest.raises(ValueError):
        calc.scholarship(gpa_val, credits, has_violation)


# ----------------------------------------------------------------- total_score

@pytest.mark.parametrize(
    "att, lab, quiz1, quiz2, exam, expected",
    [
        (0, 0, 0, 0, 0, 0),
        (10, 40, 10, 10, 30, 100),
        (5, 20, 5, 5, 15, 50),
        (10, 0, 0, 0, 0, 10),
        (0, 40, 0, 0, 0, 40),
        (0, 0, 10, 0, 0, 10),
        (0, 0, 0, 10, 0, 10),
        (0, 0, 0, 0, 30, 30),
        (9.5, 39.5, 9.5, 9.5, 29.5, 97.5),
    ],
)
def test_total_score_valid(att, lab, quiz1, quiz2, exam, expected):
    assert calc.total_score(att, lab, quiz1, quiz2, exam) == pytest.approx(expected)


_VALID = {"att": 5, "lab": 20, "quiz1": 5, "quiz2": 5, "exam": 15}


@pytest.mark.parametrize(
    "field, value",
    [
        ("att", -0.01),
        ("att", -1),
        ("att", 10.01),
        ("att", 11),
        ("lab", -0.01),
        ("lab", -1),
        pytest.param("lab", 40.01, marks=XFAIL_LAB_BUG),
        pytest.param("lab", 41, marks=XFAIL_LAB_BUG),
        pytest.param("lab", 45, marks=XFAIL_LAB_BUG),
        pytest.param("lab", 50, marks=XFAIL_LAB_BUG),
        ("lab", 51),
        ("quiz1", -0.01),
        ("quiz1", 10.01),
        ("quiz1", 11),
        ("quiz2", -0.01),
        ("quiz2", 10.01),
        ("quiz2", 11),
        ("exam", -0.01),
        ("exam", -1),
        ("exam", 30.01),
        ("exam", 31),
    ],
)
def test_total_score_out_of_range_raises(field, value):
    args = dict(_VALID, **{field: value})
    with pytest.raises(ValueError):
        calc.total_score(**args)


@pytest.mark.parametrize(
    "att, lab, quiz1, quiz2, exam",
    [
        (10, 40, 10, 10, 30),
        (0, 0, 0, 0, 0),
        (7, 33, 8, 6, 25),
        (10, 40, 0, 0, 30),
    ],
)
def test_total_score_always_between_0_and_100(att, lab, quiz1, quiz2, exam):
    result = calc.total_score(att, lab, quiz1, quiz2, exam)
    assert 0 <= result <= 100


@pytest.mark.xfail(strict=True, reason="calc.py алдаа: lab-ийн дээд зааг 50 (спек: 0-40) — AI алдаа олсон")
def test_total_score_lab_above_40_never_exceeds_100():
    """Спец: буцаах утга ҮРГЭЛЖ 0-100; лаб>40 нь ValueError өгөх ёстой."""
    with pytest.raises(ValueError):
        result = calc.total_score(10, 50, 10, 10, 30)
        assert result <= 100
