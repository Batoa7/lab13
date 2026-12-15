#  This file was automatically generated using Pynguin.

import pytest
import sys
import calc

calc_ = sys.modules["calc"]


def test_0():
    var_55 = calc_.letter_grade(score=True)
    assert var_55 == "F"


def test_1():
    with pytest.raises(ValueError):
        calc_.letter_grade(score=-3661)


def test_2():
    var_59 = calc_.gpa(scores={False, True})
    assert var_59 == pytest.approx(0.0, abs=0.01, rel=0.01)


def test_3():
    var_0 = calc_.scholarship(gpa_val=3, credits=391.14, has_violation=2752)
    assert var_0 == 0


def test_4():
    var_59 = calc_.gpa(scores={False, True})
    assert var_59 == pytest.approx(0.0, abs=0.01, rel=0.01)
    var_65 = calc_.total_score(
        att=var_59, lab=var_59, quiz1=var_59, quiz2=var_59, exam=var_59
    )
    assert var_65 == pytest.approx(0.0, abs=0.01, rel=0.01)
    with pytest.raises(ValueError):
        calc_.scholarship(gpa_val=254.2, credits=var_65, has_violation=-4061)


def test_5():
    var_0 = calc_.scholarship(gpa_val=3, credits=391.14, has_violation=2752)
    assert var_0 == 0
    with pytest.raises(ValueError):
        calc_.gpa(scores=[])


def test_6():
    with pytest.raises(ValueError):
        calc_.gpa(scores=b"\x0e+\xe2n\xd4w_:\xca-\xa8n\xe3")


def test_7():
    var_59 = calc_.gpa(scores={False, True})
    assert var_59 == pytest.approx(0.0, abs=0.01, rel=0.01)
    var_65 = calc_.total_score(
        att=var_59, lab=var_59, quiz1=var_59, quiz2=var_59, exam=var_59
    )
    assert var_65 == pytest.approx(0.0, abs=0.01, rel=0.01)


def test_8():
    var_55 = calc_.letter_grade(score=True)
    assert var_55 == "F"
    var_57 = lambda *args, **kwargs: 459
    with pytest.raises(ValueError):
        calc_.total_score(att=713.1, lab=var_55, quiz1=var_55, quiz2=set(), exam=var_57)


def test_9():
    with pytest.raises(ValueError):
        calc_.scholarship(
            gpa_val=-2159.7, credits=["].oDl`sEF?XF(&", False], has_violation=()
        )


def test_10():
    with pytest.raises(ValueError):
        calc_.total_score(
            att=True,
            lab=-1020.77,
            quiz1=complex(2512.0, 3051.5),
            quiz2="Шалгалт 0-30 хоорондЛаб 0-40 хоорондЛаб 0-40 хооронд",
            exam=complex(-1838.4290137, 1693.0),
        )


def test_11():
    var_0 = calc_.scholarship(gpa_val=False, credits=3.4, has_violation=set())
    assert var_0 == 0


def test_12():
    with pytest.raises(ValueError):
        calc_.gpa(scores=b"9D\xd3N\xde")


def test_13():
    var_61 = calc_.total_score
    with pytest.raises(ValueError):
        calc_.total_score(att=-3364, lab=var_61, quiz1=var_61, quiz2=var_61, exam=set())


def test_14():
    var_0 = calc_.scholarship(gpa_val=3.8, credits=1314.84, has_violation=[])
    assert var_0 == 100
    var_57 = calc_.letter_grade(score=var_0)
    assert var_57 == "A"


def test_15():
    var_0 = calc_.scholarship(gpa_val=2, credits=1282.12, has_violation=None)
    assert var_0 == 0
    var_94 = calc_.total_score(
        att=var_0, lab=var_0, quiz1=var_0, quiz2=var_0, exam=var_0
    )
    assert var_94 == 0
    with pytest.raises(ValueError):
        calc_.gpa(scores=b"P\xd4\xf3Q>\x920\xdcx\xe6\x99R")


def test_16():
    var_0 = calc_.scholarship(gpa_val=3, credits=391.14, has_violation=2752)
    assert var_0 == 0
    with pytest.raises(ValueError):
        calc_.gpa(scores=b"OX\x84Co0\xe3\x19\xe9\x1d")


def test_17():
    var_0 = calc_.scholarship(gpa_val=3.8, credits=1314.84, has_violation=[])
    assert var_0 == 100
    with pytest.raises(ValueError):
        calc_.total_score(
            att=False,
            lab=var_0,
            quiz1='84CzoJ"?k',
            quiz2={"Оноо 0-100 хооронд байх ёстой: ": -2287.45},
            exam=b"S\x9bhh\x10y\xfb\xc5\xdc\x99A\xc1\x12\xaf\n",
        )


def test_18():
    var_0 = calc_.scholarship(gpa_val=True, credits=False, has_violation=None)
    assert var_0 == 0
    with pytest.raises(ValueError):
        calc_.total_score(
            att=3.4,
            lab=False,
            quiz1=var_0,
            quiz2=2072,
            exam=lambda *args, **kwargs: False,
        )


def test_19():
    var_59 = calc_.gpa(scores={False, True})
    assert var_59 == pytest.approx(0.0, abs=0.01, rel=0.01)
    var_65 = -1267
    with pytest.raises(ValueError):
        calc_.scholarship(gpa_val=var_59, credits=var_65, has_violation=-186)


def test_20():
    var_59 = calc_.gpa(scores={False, True})
    assert var_59 == pytest.approx(0.0, abs=0.01, rel=0.01)
    with pytest.raises(ValueError):
        calc_.total_score(
            att=var_59, lab=var_59, quiz1=var_59, quiz2=-1410.35, exam=var_59
        )


def test_21():
    var_0 = calc_.scholarship(gpa_val=False, credits=3.4, has_violation=set())
    assert var_0 == 0
    var_49 = bool
    with pytest.raises(ValueError):
        calc_.total_score(
            att=var_0,
            lab=False,
            quiz1=-2209,
            quiz2=var_49,
            exam=b"*(:\x90\xc4D\x8e\xb5\xd2\x1f\x11\xd7\x95\xf9",
        )


def test_22():
    var_0 = calc_.scholarship(gpa_val=True, credits=False, has_violation=None)
    assert var_0 == 0
    with pytest.raises(ValueError):
        calc_.total_score(att=True, lab=var_0, quiz1=2486, quiz2=var_0, exam=var_0)


def test_23():
    var_0 = calc_.scholarship(gpa_val=3.8, credits=1314.84, has_violation=[])
    assert var_0 == 100


def test_24():
    var_0 = calc_.scholarship(gpa_val=2, credits=1282.12, has_violation=None)
    assert var_0 == 0
    with pytest.raises(ValueError):
        calc_.total_score(att=False, lab=var_0, quiz1=var_0, quiz2=var_0, exam=2334)


def test_25():
    var_0 = calc_.scholarship(gpa_val=2, credits=1282.12, has_violation=None)
    assert var_0 == 0
    var_103 = calc_.scholarship(gpa_val=3.0, credits=var_0, has_violation=var_0)
    assert var_103 == 50
