# Лаб 13: Автомат тест үүсгэлт (Pynguin, Hypothesis, LLM)

Овог нэр: Д. Баттөмөр
Оюутны код: B242270025
Хичээл: F.CSA313 Программ хангамжийн чанарын баталгаа ба тест

## Орчин

```
$ python3 --version
Python 3.13.5

$ pip freeze | grep -iE "pynguin|hypothesis|pytest|mutmut"
hypothesis==6.170.36
mutmut==3.10.0
pynguin==0.48.0
pytest==8.4.2
pytest-cov==7.1.0
```

Debian 13 дээр хийсэн. calc.py-г Starter commit-оос хойш өөрчлөөгүй (`git diff Starter HEAD -- calc.py` хоосон гарна).

Ажиллуулах:

```bash
python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt
pytest
```

## Хэсэг A: Pynguin

```bash
export PYNGUIN_DANGER_AWARE=1
pynguin --project-path . --module-name calc --output-path tests_pynguin --maximum-search-time 60 2>&1 | tee results/pynguin-run.txt
pytest tests_pynguin --cov=calc --cov-branch --cov-report=term-missing --cov-report=json:results/cov-pynguin.json 2>&1 | tee results/pytest-pynguin.txt
python covpct.py results/cov-pynguin.json
```

Pynguin 26 тест үүсгэсэн, бүгд passed. covpct.py-ийн гаралт:

```
results/cov-pynguin.json: Line 38/39 = 97.4%  Branch 29/30 = 96.7%
```

Хамрагдаагүй ганц мөр нь 53-р мөр (`return 70`).

### Тестүүдээс харсан зүйл

- `test_0`: `letter_grade(score=True)` дуудаад `"F"` гэж шалгасан. True нь 1 гэсэн үг учраас F гарч байгаа. Хүн бол ийм утга сонгохгүй, 59.99, 60 гэх мэт заагийн утга шалгана.
- `test_14`: `scholarship(3.8, 1314.84, [])` нь 100 буцаасныг шалгаад, тэр 100-г `letter_grade`-д дамжуулж `"A"` гэж шалгасан. Нэг функцийн гаралтыг нөгөөд нь оролт болгон хэрэглэж байна. Утгын хувьд хачин боловч шинэ салаа хамарсан болохоор үлдсэн байх.
- `test_10`, `test_17`: `total_score`-д complex, string, dict, bytes, lambda зэргийг дамжуулаад ValueError хүлээсэн. Гэхдээ ValueError нь өмнө нь орсон `lab=-1020.77` эсвэл `lab=100`-аас болж гарсан, бусад хачин аргументууд огт шалгагдаагүй.

Pynguin-ийн assert-ууд одоо функц юу буцааж байгааг л бичиж авдаг, regression тест шиг. Бид тестийг спек харж бичдэг бол Pynguin спекийг мэдэхгүй, зөвхөн хамралт нэмэгдүүлэхийг хичээдэг.

### xfail

Миний ажиллуулалтад Pynguin xfail тест үүсгээгүй (`grep xfail tests_pynguin/` хоосон). Хэрэв жишээ нь `letter_grade("abc")` гэж дуудвал TypeError гарна. ValueError биш өөр exception гарсан учраас Pynguin тэр тестийг `xfail(strict=True)` гэж тэмдэглэдэг. Энэ нь алдаа олсон гэсэн үг биш. String дамжуулсан нь өөрөө буруу оролт, TypeError гарах нь хэвийн.

### Pynguin нуугдсан алдааг олсон уу?

Үгүй. Хамралт 97.4% / 96.7% байгаа ч lab-ийг 40-50 хооронд өгсөн тест нэг ч байхгүй. Өгсөн байлаа ч Pynguin гарсан утгыг нь зөв гэж assert хийх байсан, учир нь спекийг мэдэхгүй. Энэ удаад буруу зан төлөвийг зөв гэж хадгалсан тест гараагүй. Хамралт өндөр байна гэдэг нь мөрүүд ажилласан гэсэн үг, үр дүн зөв гэсэн үг биш.

## Хэсэг B: Hypothesis

`tests_hypothesis/test_properties.py` дотор 12 шинж чанар бичсэн (parametrize-тай нийт 16 тест). 5 төрөл ашигласан:

| # | Тест | Функц | Төрөл |
|---|---|---|---|
| 1 | test_letter_grade_in_valid_set | letter_grade | гаралтын олонлог |
| 2 | test_letter_grade_monotonic | letter_grade | монотон |
| 3 | test_letter_grade_out_of_range_raises | letter_grade | алдааны гэрээ |
| 4 | test_gpa_in_range | gpa | муж (0..4) |
| 5 | test_gpa_permutation_and_duplication | gpa | метаморф |
| 6 | test_gpa_empty_raises | gpa | алдааны гэрээ |
| 7 | test_scholarship_output_set | scholarship | гаралтын олонлог |
| 8 | test_scholarship_monotonic_in_gpa | scholarship | монотон |
| 9 | test_scholarship_invalid_raises | scholarship | алдааны гэрээ |
| 10 | test_total_score_valid_in_0_100_and_is_sum | total_score | муж + нийлбэр |
| 11 | test_total_score_field_out_of_range_raises | total_score | алдааны гэрээ, талбар бүрээр |
| 12 | test_total_score_lab_below_zero_raises | total_score | алдааны гэрээ (B2 дээр нэмсэн) |

11-р тест дээр нэг талбарыг мужаас гадуур (0-оос бага эсвэл дээд заагаас их), бусад 4-ийг мужид нь үүсгэсэн. Талбар бүрийг parametrize-аар тусад нь шалгасан.

### Унасан тест (results/hypothesis-bug.txt)

```
FAILED tests_hypothesis/test_properties.py::test_total_score_field_out_of_range_raises[lab]
E       Failed: DID NOT RAISE <class 'ValueError'>
E       Failing test case: test_total_score_field_out_of_range_raises(
E           field='lab',
E           data=data(...),
E       )
E       Draw 1 (att): 0.0  # or any other generated value
E       Draw 2 (lab): 0.0  # or any other generated value
E       Draw 3 (quiz1): 0.0  # or any other generated value
E       Draw 4 (quiz2): 0.0  # or any other generated value
E       Draw 5 (exam): 0.0  # or any other generated value
E       Draw 6 (bad_lab): 41.0
E           These lines were always and only run by failing test cases:
E               .../calc.py:64
========================= 1 failed, 14 passed in 2.12s =========================
```

(B1 commit хийх үед 11 шинж чанар, 15 тест байсан. 12 дахийг B2 дээр нэмсэн.)

Сөрөг жишээ: `total_score(att=0, lab=41.0, quiz1=0, quiz2=0, exam=0)`. ValueError гарах ёстой байтал 41.0 буцаасан.

Спекд лаб 0-40 гэж байгаа. Код дээр `if lab < 0 or lab > 50` гэж бичсэн байна, гэтэл алдааны мессеж нь "Лаб 0-40 хооронд" гэсэн хэвээр. Тэгэхээр дээд заагийг 40 биш 50 гэж буруу бичсэн. Үүнээс болоод lab 41-50 байхад алдаа гарахгүй, бүх талбар хамгийн их утгатай үед `total_score(10, 50, 10, 10, 30) = 110` болж "үргэлж 0-100" гэсэн нөхцөл ч зөрчигдөнө. Hypothesis утгыг хумиад lab=41.0, бусдыг 0 болгож өгсөн, мөн calc.py:64 мөрийг заасан.

10-р шинж (0-100 хооронд) ногоон гарсан. Учир нь оролтыг зөвхөн спекийн мужид үүсгэдэг болохоор энэ алдааг хэзээ ч олохгүй. Тест ногоон байна гээд алдаагүй гэсэн үг биш.

### @example + xfail

Олдсон жишээ зөвхөн `.hypothesis/` хавтсанд хадгалагддаг, тэр нь gitignore-д байгаа. Багш clone хийгээд ажиллуулахад дахин олдохгүй байж магадгүй. Тиймээс тестээ ингэж өөрчилсөн:

```python
@pytest.mark.parametrize("field", [
    "att",
    pytest.param("lab", marks=pytest.mark.xfail(
        strict=True,
        reason="calc.py алдаа: lab-ийн дээд заагийг 40 биш 50 гэж шалгадаг "
               "(спек: лаб 0-40). Hypothesis-ийн сөрөг жишээ: lab=41.0")),
    "quiz1", "quiz2", "exam",
])
@example(att=0.0, lab=0.0, quiz1=0.0, quiz2=0.0, exam=0.0, delta=1.0)  # lab=40+1=41.0
@given(**{name: in_range(hi) for name, hi in FIELDS.items()}, delta=bad_delta)
def test_total_score_field_out_of_range_raises(field, att, lab, quiz1, quiz2, exam, delta): ...
```

delta эерэг үед талбар = дээд зааг + delta болно. Тэгэхээр lab дээр @example нь `total_score(0, 41.0, 0, 0, 0)`-ийг заавал ажиллуулна. xfail-ийг зөвхөн lab-д тавьсан, бусад 4 талбар ногоон. calc.py-г хэн нэгэн засвал strict=True учраас тест XPASS болж улаан болно.

Энэ үед хоёр асуудал гарсан:
1. Эхэндээ delta-г `min_value=0, exclude_min=True` гэж авсан. Hypothesis delta=5e-324 гаргаж ирэхэд 10 + 5e-324 нь 10-тай тэнцүү болчихсон, тэгээд att, quiz тестүүд улаан болсон. Энэ миний тестийн алдаа байсан тул `min_value=1e-6` болгосон.
2. lab тест @example дээрээ шууд унаад зогсдог тул lab < 0 салаа (calc.py:63) хамрагдахгүй болсон. Тиймээс 12-р тестийг нэмсэн.

Үр дүн (results/pytest-hypothesis.txt):

```
15 passed, 1 xfailed
results/cov-hypothesis.json: Line 39/39 = 100.0%  Branch 30/30 = 100.0%
```

## Хэсэг C: Хоёр AI

AI 1: Claude Opus 5.5
AI 2: Claude Haiku 5.5

Хоёуланг нь Claude Code дээр тусад нь ажиллуулж, зөвхөн calc.py-г унших боломжтой байлгасан. Prompt-ууд prompts/ai1.md, prompts/ai2.md дотор байгаа. Хоёуланд нь ижил prompt өгсөн. AI тест ажиллуулаагүй, тестүүдийг нь би ажиллуулж гаралтыг results/-д хадгалсан.

Эхний ажиллуулалт:

| | Тест | Үр дүн | Line % | Branch % |
|---|---|---|---|---|
| AI 1 | 114 | 109 passed, 5 failed | 100.0 | 100.0 |
| AI 2 | 61 | 58 passed, 3 failed | 100.0 | 100.0 |

(results/pytest-ai1-before.txt, pytest-ai2-before.txt, cov-ai1-before.json, cov-ai2-before.json)

### Улаан тестүүд

Мөрийн дугаарыг results/pytest-ai*-before.txt-ээс авсан (xfail нэмэхээс өмнөх файлын мөр).

| Тест | Алдааны мөр | Хэн буруу | Юу хийсэн |
|---|---|---|---|
| AI1 test_total_score_out_of_range_raises[lab-40.01] | test_calc.py:193 DID NOT RAISE | код | xfail(strict=True) |
| AI1 test_total_score_out_of_range_raises[lab-41] | test_calc.py:193 DID NOT RAISE | код | xfail(strict=True) |
| AI1 test_total_score_out_of_range_raises[lab-45] | test_calc.py:193 DID NOT RAISE | код | xfail(strict=True) |
| AI1 test_total_score_out_of_range_raises[lab-50] | test_calc.py:193 DID NOT RAISE | код | xfail(strict=True) |
| AI1 test_total_score_lab_above_40_never_exceeds_100 | test_calc.py:215 assert 110 <= 100 | код | xfail(strict=True) |
| AI2 test_total_score_lab_above_spec_maximum_raises[41] | test_calc.py:159 DID NOT RAISE | код | xfail(strict=True) |
| AI2 test_total_score_lab_above_spec_maximum_raises[45] | test_calc.py:159 DID NOT RAISE | код | xfail(strict=True) |
| AI2 test_total_score_lab_above_spec_maximum_raises[50] | test_calc.py:159 DID NOT RAISE | код | xfail(strict=True) |
| AI1 (2-р давталт) test_total_score_float_just_above_max_raises[lab] | test_calc_iter2.py, lab=40.001 DID NOT RAISE | код | xfail(strict=True) |

Бүх улаан тест кодын алдаанаас (lab > 50) болсон. AI спекийг буруу ойлгосон (hallucination) тест олдоогүй, тиймээс нэг ч тестийг устгаагүй, засаагүй. Ногоон тестүүдийг ч спектэй харьцуулж үзсэн. Жишээ нь AI2 `scholarship(3.0, 0) == 50` гэж шалгасан нь зөв, спекд gpa >= 3.0 бол кредитээс үл хамааран 50 гэсэн.

Бусад анзаарсан зүйл:
- AI2 файлын эхэнд `sys.path.insert(...)` нэмсэн. pyproject.toml-д pythonpath байгаа болохоор хэрэггүй ч саад болохгүй тул үлдээсэн.
- AI1 2-р давталтад `test_total_score_invariant_never_above_100_with_lab_over_spec` тестийг ажиллуулалгүйгээр өөрөө xfail(strict=True) болгосон. Унаагүй бол XPASS болж улаан гарах байсан. Бодитоор xfailed гарсан тул зөв таамагласан байна.

### 2-р давталт (хамралтаар)

Эхний ажиллуулалтаас хамралт аль хэдийн 100% / 100% байсан, Missing багана хоосон. Тиймээс хамралтын гаралтыг AI-д өгөөд, хамралтад харагддаггүй зүйлсийг нэмж шалгахыг хүссэн: заагийн яг дээрх утгууд, float заагууд, бүх max утгын хослолоор 0-100 нөхцөл. Шинэ тестүүд test_calc_iter2.py файлд орсон (prompts/ai*.md, Prompt 2).

| | Өмнө | Дараа | Line % | Branch % |
|---|---|---|---|---|
| AI 1 | 114 тест | 272 тест (263 passed, 9 xfailed) | 100.0 → 100.0 | 100.0 → 100.0 |
| AI 2 | 61 тест | 120 тест (117 passed, 3 xfailed) | 100.0 → 100.0 | 100.0 → 100.0 |

(results/cov-ai1-before.json, cov-ai1-after.json, cov-ai2-before.json, cov-ai2-after.json, covpct-ai.txt)

Хамралт нэмэгдэх боломжгүй байсан. AI1 алдааг lab=40.001 дээр дахин олсон. AI2-ийн 59 шинэ тест бүгд ногоон, lab-ийг зөвхөн 0-40 мужид шалгасан болохоор алдааг дахин олоогүй. Хамралт адилхан 100% байхад тестийн чанар өөр байж болно гэдэг эндээс харагдаж байна.

### AI нуугдсан алдааг олсон уу?

Тийм, хоёулаа олсон. AI1 lab = 40.01, 41, 45, 50 утгууд болон 110 <= 100 шалгалтаар, AI2 lab = 41, 45, 50 утгуудаар олсон. Хоёулаа "спекд 0-40 гэсэн ч код 50 хүртэл зөвшөөрч байна" гэж хариултдаа хэлсэн. Docstring-д спек байсан учраас л олж чадсан. AI хүлээгдэх утгаа кодоос биш спекээс авсан тул код зөрөхөд тест улаан болсон. Спек байхгүй байсан бол AI ч Pynguin шиг 50-ийг зөв гэж үзэх байсан болов уу. Мөн кодын мессеж "Лаб 0-40 хооронд" гэж 50-тай зөрж байгаа нь бас сэжүүр болсон байх.

## Харьцуулалт

Тоонууд results/covpct-*.txt файлуудаас (AI-д давталтын дараах).

| Арга | Line % | Branch % | Нуугдсан алдааг олсон уу? |
|---|---|---|---|
| Pynguin | 97.4 | 96.7 | Үгүй |
| Hypothesis | 100.0 | 100.0 | Тийм, lab=41.0 |
| AI 1 (Claude Opus 5.5) | 100.0 | 100.0 | Тийм, lab=40.01/41/45/50/40.001 |
| AI 2 (Claude Haiku 5.5) | 100.0 | 100.0 | Тийм, lab=41/45/50 |

Бүх тестийг хамт ажиллуулахад `421 passed, 13 xfailed` гарсан (results/pytest-all.txt).

## Дүгнэлт

Pynguin хамгийн хялбар нь байсан, 60 секундэд кодгүйгээр 97% хамралт гаргасан. Гэхдээ одоо байгаа үр дүнг л assert хийдэг болохоор алдааг олж чадаагүй, тиймээс кодоо өөрчлөхөөс өмнө одоогийн зан төлөвийг хадгалах тест хэрэгтэй үед ашиглахад тохиромжтой. Hypothesis-д шинж чанараа өөрөө бодож бичих хэрэгтэй, гэхдээ алдааны гэрээг талбар бүрээр бичсэн даруйд алдааг олж, lab=41.0 гэсэн жижиг жишээ гаргаж өгсөн. Нөгөө талаар 0-100 гэсэн шинж ногоон байсан, тэгэхээр оролтыг ямар мужаас үүсгэх нь маш чухал. AI-ууд спекийг уншаад заагийн утгуудыг сайн сонгосон тул хамгийн амархан олсон, гэхдээ спек байсан болохоор л тэр. AI-ийн бичсэн тестийг заавал ажиллуулж, улаан болсон бүрийг спектэй тулгаж шалгах хэрэгтэй. Дөрвөн аргын хамралт бүгд 97-100% байсан ч Pynguin алдааг олоогүй, AI2-ийн 2-р давталт ч мөн олоогүй. Энэ нь Лекц 9, 11-д үзсэнтэй адил: хамралт өндөр байх нь алдаа олдоно гэсэн үг биш, тестийн assert спекээс ирж байгаа эсэх нь илүү чухал. mutmut ажиллуулахад ч 100% хамралттай гурван багцын mutation score 52%-77% гэж зөрсөн. Тиймээс спекгүй хуучин код дээр Pynguin, тодорхой дүрэм, мужтай логик дээр Hypothesis, шинэ модульд хурдан тест бичихэд спектэй хамт AI ашиглах нь зүгээр гэж бодож байна.

## Нэмэлт даалгавар: mutmut

pyproject.toml-ын `pytest_add_cli_args_test_selection` мөрийг багц бүрээр сольж `mutmut run`, `mutmut results` ажиллуулсан. Дараа нь мөрийг анхны `["tests_hypothesis/"]` болгож буцаасан. Гаралт: results/mutmut-pynguin.txt, mutmut-hypothesis.txt, mutmut-ai1.txt, mutmut-ai2.txt. Нийт 107 мутант үүссэн.

| Багц | Killed | Survived | Mutation score | Логикийн амьд мутант | Line / Branch % |
|---|---|---|---|---|---|
| Pynguin | 49 | 58 | 45.8% | 33 | 97.4 / 96.7 |
| Hypothesis | 56 | 51 | 52.3% | 26 | 100 / 100 |
| AI 1 | 82 | 25 | 76.6% | 0 | 100 / 100 |
| AI 2 | 81 | 26 | 75.7% | 1 | 100 / 100 |

Дөрвөн багц бүгд ижил 25 мутантыг алж чадаагүй. Эдгээр нь зөвхөн алдааны мессежийг өөрчилдөг мутант, жишээ нь `raise ValueError("Ирц 0-10 хооронд")` нь `raise ValueError(None)` болсон. Ямар ч тест `pytest.raises(..., match=...)` ашиглаагүй тул мессеж шалгагдахгүй. Тиймээс "логикийн амьд мутант" баганад эдгээрийг хасаж тоолсон.

Амьд үлдсэн мутантуудаас:
- Pynguin: `score >= 90` нь `score > 90` болсон мутант (бусад заагууд дээр ч гэсэн), `gpa`-д `/ len` нь `* len` болсон мутант. Pynguin зөвхөн `gpa({False, True}) == 0.0` шалгасан, 0-г хуваасан ч үржүүлсэн ч 0 гардаг. Санамсаргүй утга авдаг болохоор 90, 10, 3.8 зэрэг заагууд дээр бараг очдоггүй.
- Hypothesis: мөн `score >= 90` нь `> 90` болсон мутант амьд үлдсэн, санамсаргүй float яг 90.0 гарах нь ховор. Бас `gpa_val >= 3.8 and credits >= 15` нь `or` болсон мутант амьд үлдсэн. Миний бичсэн шинжүүд аль тэтгэлэг гарахыг яг шалгадаггүй, энэ бол миний B хэсгийн сул тал.
- AI 1: бүх логикийн мутантыг алсан, бүх заагийг тодорхой утгатай шалгасан.
- AI 2: зөвхөн `lab > 50` нь `lab > 51` болсон мутант үлдсэн. AI2 lab-ийг 41, 45, 50 дээр шалгасан, тэр утгууд дээр хоёр хувилбар адилхан ажилладаг. AI1-ийн lab=51 тест үүнийг алсан.

Хамралтын хүснэгттэй харьцуулахад нэлээд зөрж байна. Гурван багц 100% хамралттай ч mutation score 52% ба 77% гэж ялгаатай байна. Хамралт нь мөр ажилласан эсэхийг, mutation score нь өөрчлөлтийг тест барьж байгаа эсэхийг хэмждэг. Hypothesis-ийг сайжруулахын тулд `@example(score=90.0)` шиг заагийн жишээ, `scholarship(3.8, 15) == 100` шиг тодорхой шалгалт нэмэх хэрэгтэй.
