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
