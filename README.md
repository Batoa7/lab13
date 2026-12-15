# Лаб 13 — Автомат тест үүсгэлт: Pynguin, Hypothesis, LLM

- **Овог нэр:** Д. Баттөмөр
- **Оюутны код:** B242270025
- **Хичээл:** F.CSA313 — Программ хангамжийн чанарын баталгаа ба тест (2026)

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

Үйлдлийн систем: Debian 13 (Linux 6.12). `calc.py` нь Starter commit-оос хойш өөрчлөгдөөгүй (`git diff Starter HEAD -- calc.py` хоосон).

Дахин ажиллуулах:

```bash
python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt
pytest            # бүх багц: ногоон + xfailed
```

---

## Хэсэг A: Pynguin — хайлтад суурилсан үүсгэлт

Команд:

```bash
export PYNGUIN_DANGER_AWARE=1
pynguin --project-path . --module-name calc --output-path tests_pynguin --maximum-search-time 60 2>&1 | tee results/pynguin-run.txt
pytest tests_pynguin --cov=calc --cov-branch --cov-report=term-missing --cov-report=json:results/cov-pynguin.json 2>&1 | tee results/pytest-pynguin.txt
python covpct.py results/cov-pynguin.json
```

Үр дүн (`results/pytest-pynguin.txt`, `results/covpct-pynguin.txt`):

| Тестийн тоо | Line % | Branch % | Дутуу мөр |
|---|---|---|---|
| 26 passed | 38/39 = **97.4%** | 29/30 = **96.7%** | 53 (`return 70`) |

### Үүссэн тестүүдийн ажиглалт

1. `test_0`: `calc_.letter_grade(score=True)` → `assert var_55 == "F"`. Pynguin `bool`-ийг тоо болгон (True == 1) дамжуулсан бөгөөд функцийн **одоогийн** гаралтыг assert болгон бичсэн. Хүн ийм тест бичихгүй: спекийн зааг утга (59.99/60, 89.99/90) биш, санамсаргүй утга.
2. `test_14`: `scholarship(gpa_val=3.8, credits=1314.84, has_violation=[])` → `100`, дараа нь тэр 100-г `letter_grade`-д дамжуулж `"A"` гэж шалгасан. Хайлт өмнөх дуудлагын гаралтыг дараагийн дуудлагын оролт болгож хэрэглэдэг (`has_violation=[]` нь falsy) — утга учиргүй ч шинэ салаа хамарсан тул үлдээсэн.
3. `test_10`, `test_17`: `total_score`-д `complex`, `str`, `dict`, `bytes`, lambda дамжуулж `pytest.raises(ValueError)` гэж хүлээсэн. Үнэндээ ValueError нь эхний хүчингүй тоон аргументаас (`test_10`-д `lab=-1020.77`, `test_17`-д `lab=100`) гарч, араас нь орсон хачин төрлүүд хэзээ ч шалгагдаагүй.

Дүгнэвэл Pynguin-ийн assertion-ууд **regression маягийн**: «одоо юу буцааж байна, тэрийгээ хадгал» гэсэн зарчмаар бичигдсэн. Хүний бичсэн тест спекээс («B нь 80–89.99») хүлээлтээ авдаг бол Pynguin-д спек огт байхгүй — зөвхөн хамралтыг нэмэгдүүлэх хайлт хийдэг.

### `@pytest.mark.xfail(strict=True)`

Энэ удаагийн ажиллуулалтад Pynguin xfail тест үүсгээгүй (`grep xfail tests_pynguin/` хоосон). Pynguin нь ажиллуулалтын үеэр ValueError-оос өөр exception (жишээ нь `letter_grade(score="abc")` → `TypeError: '<' not supported between instances of 'str' and 'int'`) гарвал түүнийг «хүлээгдээгүй exception» гэж үзээд тестийг `xfail(strict=True)`-ээр тэмдэглэдэг. Энэ нь **алдаа олсон гэсэн үг биш**: Pynguin төрлийн тайлбаргүй функцэд string дамжуулсан нь буруу оролт бөгөөд TypeError гарах нь Python-ы хэвийн зан төлөв. Pynguin зүгээр л «энэ exception-ыг баталж чадахгүй, гэхдээ тэмдэглэе» гэж байгаа юм.

### Pynguin нуугдсан алдааг олсон уу?

**Үгүй.** Хамралт 97.4% / 96.7% өндөр ч нэг ч тест `lab`-ийг 40 < lab ≤ 50 мужид дамжуулаагүй бөгөөд хэрэв дамжуулсан байсан ч Pynguin одоогийн гаралтыг (жишээ нь 45) «зөв» гэж assert хийх байсан — спекгүй учраас «буруу» гэж хэлж чадахгүй. Энэ ажиллуулалтад алдаатай зан төлөвийг «зөв» гэж хадгалсан тест үүсээгүй ч, `lab`-ийн дээд заагийг ValueError-оор шалгасан тест ч байхгүй (`test_10` нь доод зааг `lab=-1020.77`). Өндөр хамралт нь «мөр бүр ажилласан» гэдгийг л харуулна; гаралт **зөв эсэхийг** баталгаажуулахгүй.

---

## Хэсэг B: Hypothesis — шинж чанарт суурилсан тест

Файл: `tests_hypothesis/test_properties.py` — **12 шинж чанар** (parametrize-тай нийлээд 16 тест), **5 өөр төрөл**:

| # | Тест | Функц | Төрөл |
|---|---|---|---|
| 1 | `test_letter_grade_in_valid_set` | letter_grade | гаралтын олонлог |
| 2 | `test_letter_grade_monotonic` | letter_grade | монотон |
| 3 | `test_letter_grade_out_of_range_raises` | letter_grade | алдааны гэрээ (доод/дээд) |
| 4 | `test_gpa_in_range` | gpa | муж/инвариант (0..4) |
| 5 | `test_gpa_permutation_and_duplication` | gpa | метаморф (холих, давхардуулах) |
| 6 | `test_gpa_empty_raises` | gpa | алдааны гэрээ |
| 7 | `test_scholarship_output_set` | scholarship | гаралтын олонлог {0,50,70,100} |
| 8 | `test_scholarship_monotonic_in_gpa` | scholarship | монотон |
| 9 | `test_scholarship_invalid_raises` | scholarship | алдааны гэрээ |
| 10 | `test_total_score_valid_in_0_100_and_is_sum` | total_score | муж/инвариант + нийлбэр |
| 11 | `test_total_score_field_out_of_range_raises[att/lab/quiz1/quiz2/exam]` | total_score | алдааны гэрээ, **талбар бүрд** |
| 12 | `test_total_score_lab_below_zero_raises` (B2-т нэмсэн) | total_score | алдааны гэрээ (lab доод тал) |

№11-д заавар ёсоор НЭГ талбарыг спекийн мужаас гадуур — доод тал (`< 0`) эсвэл дээд тал (`hi < x ≤ hi+100`) — үүсгэж, бусад дөрвийг өөрийн мужид үүсгэсэн. Таван талбарыг `parametrize`-аар тусад нь шалгадаг тул «бусад нь хүчинтэй» тохиолдол ховор болох асуудал гарахгүй.

### Унасан гаралт ба сөрөг жишээ (`results/hypothesis-bug.txt`)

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

(B1 commit-ын үед 11 шинж чанар / 15 тест байсан; №12-ыг B2-т нэмсэн.)

Хумисан (shrink хийсэн) хамгийн жижиг сөрөг жишээ: **`total_score(att=0, lab=41.0, quiz1=0, quiz2=0, exam=0)`** → ValueError гарах ёстой байтал `41.0` буцаасан.

**Спецификацитай харьцуулалт:** спекд «лаб 0-40; гадуур бол ValueError» гэсэн. Код нь `if lab < 0 or lab > 50` гэж шалгадаг (алдааны мессеж нь хүртэл «Лаб 0-40 хооронд» гэсэн хэвээр) — дээд заагийг 40-ийн оронд 50 гэж бичсэн **off-by-10 заагийн алдаа**. Үр дагавар нь 40 < lab ≤ 50 үед хүчингүй оноо хүлээн авагдаж, бүх талбар дээд утгатай үед `total_score(10, 50, 10, 10, 30) = 110` болж «буцаах утга ҮРГЭЛЖ 0-100» гэсэн инвариант ч зөрчигдөнө. Shrinking `bad_lab`-ийг 41.0 хүртэл (40-өөс хэтэрсэн хамгийн энгийн бүхэл тоо), бусад бүх талбарыг 0.0 хүртэл багасгаж, Explanation хэсэг нь `calc.py:64` (`return att + lab + ...`) мөрийг яг заасан.

Анхаарах зүйл: №10 «буцаах утга 0–100» шинж нь оролтыг спекийн мужид үүсгэдэг тул энэ алдааг хэзээ ч олохгүй — шинж ногоон байгаа нь алдаагүйн баталгаа биш.

### Сөрөг жишээг тогтоох (`@example` + `xfail(strict=True)`)

Олдсон жишээ зөвхөн `.hypothesis/` (gitignore-д) хавтсанд хадгалагддаг тул багшийн clone дээр дахин олдохгүй байж болно. Тиймээс `test_total_score_field_out_of_range_raises`-ийг шууд аргументтай болгож:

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

`delta > 0` үед талбар = дээд зааг + delta тул `[lab]` хувилбарт `@example` нь яг `total_score(0, 41.0, 0, 0, 0)`-ийг санамсаргүй үүсгэлтээс үл хамааран **үргэлж** ажиллуулна. xfail-ийг зөвхөн `[lab]` параметрт тавьсан тул бусад 4 талбар ногоон хэвээр. `strict=True` нь хэн нэгэн `calc.py`-г засвал XPASS → улаан болгоно. `calc.py`-г засаагүй.

Засварын явцад гарсан хоёр зүйл:
- Эхний хувилбарт `delta`-ийн дээд талыг `exclude_min=True, min_value=0` гэж авсан тул Hypothesis `delta=5e-324` үүсгэж `10 + 5e-324 == 10` болсон (float-ын нарийвчлал) — энэ нь тестийн өөрийнх нь алдаа байсан тул `min_value=1e-6` болгож зассан.
- `[lab]` хувилбар `@example` дээрээ шууд унаж зогсдог тул lab-ийн **доод** талын салаа (`calc.py:63`) хамрагдахгүй болсон. Үүнийг `test_total_score_lab_below_zero_raises`-ээр тусад нь шалгасан.

Үр дүн (`results/pytest-hypothesis.txt`, `results/covpct-hypothesis.txt`):

| Тест | Line % | Branch % |
|---|---|---|
| 15 passed, 1 xfailed | 39/39 = **100.0%** | 30/30 = **100.0%** |

---

## Хэсэг C: LLM — хоёр AI-гийн уралдаан

| | AI 1 | AI 2 |
|---|---|---|
| Загвар | **Claude Opus 5.5** (`claude-opus-5-5`) | **Claude Haiku 5.5** (`claude-haiku-5-5`) |
| Хэрэгсэл | Claude Code — тусдаа агент, зөвхөн `calc.py`-г уншина | Claude Code — тусдаа агент, зөвхөн `calc.py`-г уншина |
| Prompt | `prompts/ai1.md` | `prompts/ai2.md` |
| Тестүүд | `tests_ai1/test_calc.py`, `tests_ai1/test_calc_iter2.py` | `tests_ai2/test_calc.py`, `tests_ai2/test_calc_iter2.py` |

Хоёр AI-д ижил prompt өгсөн. Хоёулаа өөрсдөө тест ажиллуулаагүй — бүх ажиллуулалтыг би хийж, гаралтыг `results/`-д хадгалсан.

### Эхний үр дүн (давталтын өмнө)

| | Тест | Үр дүн | Line % | Branch % | Нотолгоо |
|---|---|---|---|---|---|
| AI 1 | 114 | 109 passed, **5 failed** | 39/39 = 100.0% | 30/30 = 100.0% | `results/pytest-ai1-before.txt`, `cov-ai1-before.json` |
| AI 2 | 61 | 58 passed, **3 failed** | 39/39 = 100.0% | 30/30 = 100.0% | `results/pytest-ai2-before.txt`, `cov-ai2-before.json` |

### Улаан тестүүдийн ангилал (спецификацитай тулгасан)

| Тест | Алдааны мөр (`results/pytest-ai*-before.txt`-ээс, xfail нэмэхээс өмнөх мөрийн дугаар) | Аль нь буруу? | Юу хийсэн |
|---|---|---|---|
| AI1 `test_total_score_out_of_range_raises[lab-40.01]` | `tests_ai1/test_calc.py:193` DID NOT RAISE ValueError | **Код** (спек: лаб 0-40, код `lab > 50`) | устгаагүй, `pytest.param(..., marks=XFAIL_LAB_BUG)` — `xfail(strict=True)` |
| AI1 `test_total_score_out_of_range_raises[lab-41]` | `tests_ai1/test_calc.py:193` DID NOT RAISE | **Код** | `xfail(strict=True)` |
| AI1 `test_total_score_out_of_range_raises[lab-45]` | `tests_ai1/test_calc.py:193` DID NOT RAISE | **Код** | `xfail(strict=True)` |
| AI1 `test_total_score_out_of_range_raises[lab-50]` | `tests_ai1/test_calc.py:193` DID NOT RAISE | **Код** | `xfail(strict=True)` |
| AI1 `test_total_score_lab_above_40_never_exceeds_100` | `tests_ai1/test_calc.py:215` `assert 110 <= 100` | **Код** («ҮРГЭЛЖ 0-100» зөрчигдсөн) | `xfail(strict=True)` |
| AI2 `test_total_score_lab_above_spec_maximum_raises[41]` | `tests_ai2/test_calc.py:159` DID NOT RAISE | **Код** | `xfail(strict=True)` |
| AI2 `test_total_score_lab_above_spec_maximum_raises[45]` | `tests_ai2/test_calc.py:159` DID NOT RAISE | **Код** | `xfail(strict=True)` |
| AI2 `test_total_score_lab_above_spec_maximum_raises[50]` | `tests_ai2/test_calc.py:159` DID NOT RAISE | **Код** | `xfail(strict=True)` |
| AI1 (давталт 2) `test_total_score_float_just_above_max_raises[lab]` | `tests_ai1/test_calc_iter2.py` DID NOT RAISE (lab=40.001) | **Код** | `xfail(strict=True)` (`results/pytest-ai1-iter2-red.txt`) |

**Hallucination (AI-гийн хүлээлт спекийг зөрчсөн) тест олдсонгүй** — хоёр AI-гийн улаан тест бүгд кодын алдаанаас болсон тул нэг ч тестийг засаагүй, устгаагүй. Ногоон тестүүдийг мөн спекээр шүүж үзсэн (жишээ нь AI2 `scholarship(3.0, 0) == 50` — спекд «gpa>=3.0 бол 50» кредит шаардахгүй тул зөв). Жижиг тэмдэглэл: AI2 файлын эхэнд `sys.path.insert(...)` гэсэн шаардлагагүй мөр нэмсэн (`pyproject.toml`-ын `pythonpath` аль хэдийн хангадаг) — хор хөнөөлгүй тул үлдээсэн. AI1 давталт 2-т `test_total_score_invariant_never_above_100_with_lab_over_spec`-ийг ажиллуулалгүйгээр **өөрөө** `xfail(strict=True)` болгосон; strict учраас хэрэв унаагүй бол XPASS → улаан болох байсан, бодитоор xfailed гарсан тул алдааг зөв таамагласан.

### Хэмжүүрээр давтах (давталт 2)

Хоёр багцын эхний хамралт аль хэдийн 100% / 100% байсан тул term-missing-ийн **Missing багана хоосон** байв. Тиймээс давталтын prompt-д хамралтын хүснэгтийг өгөөд «хамралтаар илрэхгүй, спекээс үлдсэн зүйлс» (заагийн яг дээрх хүчинтэй утга, float заагууд, «үргэлж 0-100» инвариантыг max-уудын хослолоор)-ийг шинэ файлд нэмүүлсэн (`prompts/ai*.md`, Prompt 2).

| | Өмнө | Дараа | Line % (өмнө → дараа) | Branch % (өмнө → дараа) |
|---|---|---|---|---|
| AI 1 | 114 тест | 272 тест: 263 passed, 9 xfailed | 100.0 → 100.0 | 100.0 → 100.0 |
| AI 2 | 61 тест | 120 тест: 117 passed, 3 xfailed | 100.0 → 100.0 | 100.0 → 100.0 |

(`results/cov-ai{1,2}-{before,after}.json`, `results/covpct-ai.txt`, `results/pytest-ai{1,2}-after.txt`)

Давталт хамралтыг нэмээгүй (дээд хязгаар нь аль хэдийн хүрсэн) — гэхдээ AI1 алдааг шинэ float заагаар (`lab=40.001`) дахин барьсан бол AI2-ийн 59 шинэ тест бүгд ногоон: lab-ийг зөвхөн 0..40 мужид шалгасан тул алдааг дахин барьсангүй. Энэ нь хамралт ижил 100% байхад тестийн чанар (алдаа илрүүлэх чадвар) ялгаатай байж болохыг харуулна.

### Аль нэг AI нуугдсан алдааг олсон уу?

**Тийм — хоёулаа олсон.** AI1 нь `lab` = 40.01, 41, 45, 50 гэсэн 4 утга + «110 ≤ 100» инвариантаар, AI2 нь 41, 45, 50 гэсэн 3 утгаар олсон; хоёулаа тайландаа «спек 0-40, код `lab > 50`» гэж шууд хэлсэн. Энэ нь **зөвхөн спецификаци (docstring) өгсөн учраас** боломжтой болсон: AI хүлээлтээ кодоос биш спекээс («лаб 0-40») авч, кодтой зөрөхөд нь тест улаан болсон. Хэрэв спекгүй зөвхөн кодыг өгсөн бол AI Pynguin шиг `lab > 50`-ийг «зөв зан төлөв» гэж үзээд 50-ийг заагийн утга болгон assert хийх байсан. Мөн кодын доторх мессеж (`"Лаб 0-40 хооронд"`) нь `50`-тай зөрж байгаа нь AI-д нэмэлт сэжүүр болсон.

---

## Харьцуулалт

Тоонууд `results/covpct-*.txt` болон `results/cov-*.json`-оос (AI — давталтын дараах `cov-ai*-after.json`):

| Арга | Тест | Line % | Branch % | Нуугдсан алдааг олсон уу? |
|---|---|---|---|---|
| Pynguin | 26 passed | 97.4% (38/39) | 96.7% (29/30) | **Үгүй** — lab-ийн 40..50 мужийг оролдоогүй, оролдсон ч одоогийн гаралтыг assert хийх байсан |
| Hypothesis | 15 passed, 1 xfailed | 100.0% (39/39) | 100.0% (30/30) | **Тийм** — `total_score(0, 41.0, 0, 0, 0)` (талбар бүрийн алдааны гэрээ) |
| AI 1 (Claude Opus 5.5) | 263 passed, 9 xfailed | 100.0% (39/39) | 100.0% (30/30) | **Тийм** — lab = 40.01/41/45/50, 40.001 ба «110 ≤ 100» |
| AI 2 (Claude Haiku 5.5) | 117 passed, 3 xfailed | 100.0% (39/39) | 100.0% (30/30) | **Тийм** — lab = 41/45/50 |

Бүх багцыг хамт ажиллуулахад: `421 passed, 13 xfailed` (`results/pytest-all.txt`). `git diff Starter HEAD -- calc.py` хоосон (`Starter` tag нь эхний commit дээр).

## Дүгнэлт

Pynguin хамгийн бага хүчээр (60 секунд, нэг ч мөр код бичилгүй) 97% хамралт өгсөн ч түүний assertion-ууд одоогийн зан төлөвийг хадгалдаг regression oracle тул кодыг өөрчлөхөөс өмнө «хамгаалалтын тор» болгоход л сайн, спекийн алдааг олж чадахгүй. Hypothesis нь спецификацийг шинж чанар болгон бичихийг шаарддаг ч, нэг талбарыг мужаас гадуур, бусдыг мужид нь үүсгэх алдааны гэрээ бичсэн даруйд алдааг олж, сөрөг жишээг `lab=41.0` хүртэл хумиж, `calc.py:64` мөрийг хүртэл заасан. Гэхдээ «буцаах утга 0–100» шинж нь оролтыг зөвхөн спекийн мужид үүсгэсэн тул ногоон байсан — шинжийн чанар нь генераторын мужаас шууд хамаардаг. LLM-үүд спецификацийг уншиж зааг утгуудыг (40/41, 89.99/90) системтэйгээр сонгосон тул хоёулаа алдааг хамгийн хурдан олсон, гэхдээ энэ нь зөвхөн docstring-д спек байсан учраас л боломжтой болсон бөгөөд гаралтыг заавал ажиллуулж, улаан тест бүрийг спектэй тулгах ёстой. Хамгийн чухал ажиглалт: дөрвөн арга бүгд 97–100% хамралттай байхад нэг нь л алдааг олоогүй, мөн AI2-ийн давталт хамралтыг 100%-д байлгаад алдааг дахин барьж чадаагүй. Энэ нь Лекц 9, 11-ийн дүгнэлттэй таарч байна: хамралт нь «код ажилласан» гэдгийг л хэмждэг бол алдаа олох нь **oracle-ийн чанараас** (assertion спекээс ирсэн эсэх) хамаардаг, тиймээс хамралт өндөр нь алдаагүй гэсэн үг биш бөгөөд mutation score эсвэл спекэд суурилсан шинжүүд илүү найдвартай хэмжүүр юм (нэмэлт даалгаварт mutmut-ээр 100% хамралттай гурван багцын mutation score 52–77% гэж ялгарсан). Иймд би спек байхгүй хуучин (legacy) кодыг refactor хийхээс өмнө Pynguin-оор characterization тест үүсгэж, тодорхой инвариант ба мужтай бизнесийн логик (санхүү, оноо, шилжилт)-д Hypothesis-ийг, харин шинэ модулийн анхны тестийн багцыг хурдан босгоход спецификацитай хамт LLM-ийг ашиглаж, AI-гийн гаргасан тест бүрийг өөрөө шалгана.

---

## Нэмэлт даалгавар — Сонголт 1: mutmut шүүлтүүр

`pyproject.toml`-ын `[tool.mutmut]` хэсгийн `pytest_add_cli_args_test_selection` мөрийг багц бүрээр сольж (`["tests_pynguin/"]`, `["tests_hypothesis/"]`, `["tests_ai1/"]`, `["tests_ai2/"]`), `mutmut run` ба `mutmut results` ажиллуулсан. Дууссаны дараа мөрийг анхны `["tests_hypothesis/"]` руу буцаасан. Бүтэн гаралт: `results/mutmut-<багц>.txt`. `calc.py`-д нийт **107 мутант** үүссэн.

| Багц | Killed 🎉 | Survived 🙁 | Mutation score | Амьд үлдсэн «логикийн» мутант* | Line / Branch % |
|---|---|---|---|---|---|
| Pynguin | 49 | 58 | 45.8% | 33 | 97.4 / 96.7 |
| Hypothesis | 56 | 51 | 52.3% | 26 | 100 / 100 |
| AI 1 (Opus 5.5) | **82** | **25** | **76.6%** | **0** | 100 / 100 |
| AI 2 (Haiku 5.5) | 81 | 26 | 75.7% | 1 | 100 / 100 |

\* Дөрвөн багц бүгд **ижил 25 мутантыг** амьд үлдээсэн: эдгээр нь бүгд алдааны мессежийг өөрчилсөн мутант (`raise ValueError("Ирц 0-10 хооронд")` → `raise ValueError(None)` эсвэл `"XX...XX"`). Ямар ч багц `pytest.raises(ValueError, match=...)` ашиглаагүй тул мессежийг шалгадаггүй — эдгээрийг бараг «эквивалент» мутант гэж үзэж болно. Тиймээс «логикийн» багана нь тэдгээрийг хассан тоо.

Амьд үлдсэн логикийн мутантуудын жишээ:

- **Pynguin (33):** `if score >= 90` → `if score > 90` / `>= 91` (бүх үсгийн заагт), `gpa`-ийн `/ len(scores)` → `* len(scores)` (Pynguin зөвхөн `gpa({False, True}) == 0.0` гэж шалгасан тул 0·2 = 0/2), `att > 10` → `att >= 10`. Pynguin-ийн утгууд санамсаргүй тул спекийн зааг дээр (90, 10, 3.8, 15) бараг очдоггүй.
- **Hypothesis (26):** мөн адил `score >= 90` → `> 90`, `att > 10` → `att >= 10` — санамсаргүй float яг `90.0` эсвэл `10.0` дээр унах магадлал бага. Хамгийн сонирхолтой нь `scholarship`-ийн `gpa_val >= 3.8 and credits >= 15` → **`or`** мутант амьд үлдсэн: миний шинжүүд (гаралтын олонлог, монотон, зөрчил → 0) тэтгэлгийн **яг аль түвшин** гарахыг огт шалгадаггүй. Энэ нь миний B хэсгийн шинж чанаруудын бодит сул тал.
- **AI 1 (0):** логикийн бүх мутантыг алсан — спекийн зааг бүрийг (89.99/90, 3.79/3.8, 14/15, 40/40.01) parametrize-аар тодорхой хүлээлттэй шалгасан.
- **AI 2 (1):** зөвхөн `lab > 50` → `lab > 51` амьд үлдсэн. AI2 lab-ийг 41/45/50 дээр шалгасан ба эдгээр нь хоёр хувилбарт ижил (ValueError гарахгүй) тул ялгаж чадаагүй; AI1-ийн `lab=51` тест энийг алсан.

**Хамралтын хүснэгттэй зөрж байна уу?** Тийм, мэдэгдэхүйц зөрж байна. Hypothesis, AI1, AI2 гурав бүгд 100% / 100% хамралттай ч mutation score нь 52% ба 77% гэж ялгаатай; Pynguin ба Hypothesis-ийн хамралтын зөрүү ердөө 3% боловч AI-гийн багцтай харьцуулахад 25–30 оноогоор доогуур. Хамралт «мөр ажилласан эсэх»-ийг, mutation score «өөрчлөлтийг assertion барьж чадах эсэх»-ийг хэмждэг тул заагийн утгыг тодорхой хүлээлттэй шалгадаг AI-гийн parametrize тестүүд хамгийн хүчтэй гарсан. Hypothesis-ийг сайжруулахын тулд `@example(score=90.0)` гэх мэт заагийн жишээнүүд болон «scholarship(3.8, 15) == 100» маягийн тодорхой oracle нэмэх хэрэгтэй.
