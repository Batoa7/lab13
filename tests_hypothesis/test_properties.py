"""Хэсэг B: calc.py-гийн шинж чанарт суурилсан тестүүд (Hypothesis).

Ашигласан шинж чанарын төрлүүд (Лекц 13-ын каталог):
  [ГАРАЛТ]   гаралтын олонлог
  [МУЖ]      муж / инвариант
  [МОНОТОН]  монотон шинж
  [МЕТАМОРФ] метаморф харьцаа
  [ГЭРЭЭ]    алдааны гэрээ (хүчингүй оролт -> ValueError)
"""
import pytest
from hypothesis import example, given, strategies as st

import calc

valid_score = st.floats(min_value=0, max_value=100, allow_nan=False)
GRADES = {"A", "B", "C", "D", "F"}
ORDER = {"F": 0, "D": 1, "C": 2, "B": 3, "A": 4}


# ---------------------------------------------------------------- letter_grade

@given(score=valid_score)
def test_letter_grade_in_valid_set(score):
    """[ГАРАЛТ] 0..100 оноонд үсэг үргэлж {A,B,C,D,F}-д байна."""
    assert calc.letter_grade(score) in GRADES


@given(a=valid_score, b=valid_score)
def test_letter_grade_monotonic(a, b):
    """[МОНОТОН] Оноо өндөр байх тусам үсэг муудахгүй."""
    lo, hi = min(a, b), max(a, b)
    assert ORDER[calc.letter_grade(lo)] <= ORDER[calc.letter_grade(hi)]


@given(score=st.one_of(
    st.floats(max_value=0, exclude_max=True, allow_nan=False),
    st.floats(min_value=100, exclude_min=True, allow_nan=False),
))
def test_letter_grade_out_of_range_raises(score):
    """[ГЭРЭЭ] 0-ээс доош, 100-аас дээш оноонд ValueError."""
    with pytest.raises(ValueError):
        calc.letter_grade(score)


# ------------------------------------------------------------------------- gpa

@given(scores=st.lists(valid_score, min_size=1, max_size=30))
def test_gpa_in_range(scores):
    """[МУЖ] Голч үргэлж 0..4 хооронд."""
    assert 0 <= calc.gpa(scores) <= 4


@given(scores=st.lists(valid_score, min_size=1, max_size=30), data=st.data())
def test_gpa_permutation_and_duplication(scores, data):
    """[МЕТАМОРФ] Дарааллыг солих, жагсаалтыг давхардуулах нь голчийг өөрчлөхгүй."""
    shuffled = data.draw(st.permutations(scores))
    assert calc.gpa(shuffled) == pytest.approx(calc.gpa(scores))
    assert calc.gpa(scores + scores) == pytest.approx(calc.gpa(scores))


def test_gpa_empty_raises():
    """[ГЭРЭЭ] Хоосон жагсаалтад ValueError."""
    with pytest.raises(ValueError):
        calc.gpa([])


# ----------------------------------------------------------------- scholarship

valid_gpa = st.floats(min_value=0, max_value=4, allow_nan=False)
valid_credits = st.integers(min_value=0, max_value=40)


@given(g=valid_gpa, c=valid_credits, v=st.booleans())
def test_scholarship_output_set(g, c, v):
    """[ГАРАЛТ] Тэтгэлэг зөвхөн 0/50/70/100; зөрчилтэй бол үргэлж 0."""
    result = calc.scholarship(g, c, v)
    assert result in {0, 50, 70, 100}
    if v:
        assert result == 0


@given(g1=valid_gpa, g2=valid_gpa, c=valid_credits)
def test_scholarship_monotonic_in_gpa(g1, g2, c):
    """[МОНОТОН] Кредит ижил үед GPA өсөхөд тэтгэлэг буурахгүй."""
    lo, hi = min(g1, g2), max(g1, g2)
    assert calc.scholarship(lo, c, False) <= calc.scholarship(hi, c, False)


@given(data=st.data())
def test_scholarship_invalid_raises(data):
    """[ГЭРЭЭ] gpa 0..4-өөс гадуур эсвэл credits < 0 бол ValueError."""
    bad = data.draw(st.sampled_from(["gpa_low", "gpa_high", "credits_low"]))
    g = data.draw(valid_gpa)
    c = data.draw(valid_credits)
    if bad == "gpa_low":
        g = data.draw(st.floats(max_value=0, exclude_max=True, allow_nan=False))
    elif bad == "gpa_high":
        g = data.draw(st.floats(min_value=4, exclude_min=True, allow_nan=False))
    else:
        c = data.draw(st.integers(max_value=-1))
    with pytest.raises(ValueError):
        calc.scholarship(g, c, False)


# ----------------------------------------------------------------- total_score

# Спецификацийн муж: ирц 0-10, лаб 0-40, сорил тус бүр 0-10, шалгалт 0-30
FIELDS = {"att": 10, "lab": 40, "quiz1": 10, "quiz2": 10, "exam": 30}


def in_range(hi):
    return st.floats(min_value=0, max_value=hi, allow_nan=False)


@given(**{name: in_range(hi) for name, hi in FIELDS.items()})
def test_total_score_valid_in_0_100_and_is_sum(att, lab, quiz1, quiz2, exam):
    """[МУЖ] Хүчинтэй оролтод нийлбэр нь 0..100 бөгөөд талбаруудын нийлбэртэй тэнцүү."""
    result = calc.total_score(att, lab, quiz1, quiz2, exam)
    assert 0 <= result <= 100
    assert result == pytest.approx(att + lab + quiz1 + quiz2 + exam)


# Хүчингүй утгыг "delta"-аар үүсгэнэ: delta < 0 бол талбар = delta (доод талаас гадуур),
# delta > 0 бол талбар = дээд зааг + delta (дээд талаас гадуур).
bad_delta = st.one_of(
    st.floats(max_value=0, exclude_max=True, allow_nan=False, allow_infinity=False),
    st.floats(min_value=1e-6, max_value=100),  # 1e-6: hi + 5e-324 == hi болох float underflow-оос сэргийлнэ
)


@pytest.mark.parametrize("field", [
    "att",
    pytest.param("lab", marks=pytest.mark.xfail(
        strict=True,
        reason="calc.py алдаа: lab-ийн дээд заагийг 40 биш 50 гэж шалгадаг "
               "(спек: лаб 0-40). Hypothesis-ийн сөрөг жишээ: lab=41.0")),
    "quiz1",
    "quiz2",
    "exam",
])
@example(att=0.0, lab=0.0, quiz1=0.0, quiz2=0.0, exam=0.0, delta=1.0)  # lab=40+1=41.0 (hypothesis-bug.txt)
@given(**{name: in_range(hi) for name, hi in FIELDS.items()}, delta=bad_delta)
def test_total_score_field_out_of_range_raises(field, att, lab, quiz1, quiz2, exam, delta):
    """[ГЭРЭЭ] НЭГ талбарыг мужаас гадуур (доод БА дээд тал), бусдыг мужид нь
    үүсгэхэд ValueError гарах ёстой. Талбар бүрийг тусад нь шалгана."""
    args = dict(att=att, lab=lab, quiz1=quiz1, quiz2=quiz2, exam=exam)
    args[field] = delta if delta < 0 else FIELDS[field] + delta
    with pytest.raises(ValueError):
        calc.total_score(**args)


@given(**{name: in_range(hi) for name, hi in FIELDS.items() if name != "lab"},
       lab=st.floats(max_value=0, exclude_max=True, allow_nan=False))
def test_total_score_lab_below_zero_raises(att, lab, quiz1, quiz2, exam):
    """[ГЭРЭЭ] lab-ийн ДООД тал. Дээрх параметрчилсэн тестийн [lab] хувилбар xfail
    болж @example дээрээ зогсдог тул lab < 0 салааг тусад нь шалгана."""
    with pytest.raises(ValueError):
        calc.total_score(att, lab, quiz1, quiz2, exam)
