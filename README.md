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

Файл: `tests_hypothesis/test_properties.py` — **11 шинж чанар** (parametrize-тай нийлээд 15 тест), **5 өөр төрөл**:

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

Хумисан (shrink хийсэн) хамгийн жижиг сөрөг жишээ: **`total_score(att=0, lab=41.0, quiz1=0, quiz2=0, exam=0)`** → ValueError гарах ёстой байтал `41.0` буцаасан.

**Спецификацитай харьцуулалт:** спекд «лаб 0-40; гадуур бол ValueError» гэсэн. Код нь `if lab < 0 or lab > 50` гэж шалгадаг (алдааны мессеж нь хүртэл «Лаб 0-40 хооронд» гэсэн хэвээр) — дээд заагийг 40-ийн оронд 50 гэж бичсэн **off-by-10 заагийн алдаа**. Үр дагавар нь 40 < lab ≤ 50 үед хүчингүй оноо хүлээн авагдаж, бүх талбар дээд утгатай үед `total_score(10, 50, 10, 10, 30) = 110` болж «буцаах утга ҮРГЭЛЖ 0-100» гэсэн инвариант ч зөрчигдөнө. Shrinking `bad_lab`-ийг 41.0 хүртэл (40-өөс хэтэрсэн хамгийн энгийн бүхэл тоо), бусад бүх талбарыг 0.0 хүртэл багасгаж, Explanation хэсэг нь `calc.py:64` (`return att + lab + ...`) мөрийг яг заасан.

Анхаарах зүйл: №10 «буцаах утга 0–100» шинж нь оролтыг спекийн мужид үүсгэдэг тул энэ алдааг хэзээ ч олохгүй — шинж ногоон байгаа нь алдаагүйн баталгаа биш.
