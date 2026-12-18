![Звіт до роботи](https://github.com/BobasB/it_college/raw/main/reports/pictures/logo-lit.jpg)

**Звіт до Роботи**

**Тема роботи: Покриття коду (coverage)**

---

**1. Встановлення**

```bash
pip install coverage pytest pytest-cov
```

![Скріншот-1: встановлення](img/1_install.png)

---

**2. Запуск тестів**

У проєкті є pytest-тести (`test_app.py`) та unittest-тести (`test_unittest.py`) для класу `Figure`.

```bash
pytest -v
```

![Скріншот-2: pytest -v](img/2_pytest_v.png)

---

**3. Окремі запуски `unittest` і `pytest` з покриттям**

Перед кожним вимірюванням виконується `coverage erase`, щоб результати різних запусків не змішувалися в одному файлі `.coverage`.

**3.1. unittest**

```bash
coverage erase
coverage run -m unittest discover
coverage report -m
```

![Скріншот-3: покриття для unittest](img/3_unittest_cov.png)

**3.2. pytest**

```bash
coverage erase
coverage run -m pytest
coverage report -m
```

![Скріншот-4: покриття для pytest](img/4_pytest_cov.png)

**3.3. Плагін pytest-cov**

```bash
pytest --cov=app --cov-branch --cov-report=term-missing -v
```

![Скріншот-5: pytest-cov](img/5_pytest_cov_plugin.png)

Обидва набори тестів дають однаковий результат: **90 %**, `Stmts 22`, `Miss 2`, `Branch 8`, `BrPart 1`, `Missing 32-33`. Непокритими лишилися рядки 32-33 (код у блоці `if __name__ == "__main__":`). Він виконується лише під час прямого запуску скрипта, а не з тестів.

**Як читати стовпці звіту:**
- `Stmts`: кількість виконуваних операторів;
- `Miss`: скільки з них не виконано;
- `Branch`: кількість можливих переходів умов;
- `BrPart`: переходи, для яких виконано не всі можливі гілки;
- `Missing`: номери рядків, які варто перевірити.

---

**4. Розгалуження: порівняння покриття до і після додавання тестів**

У `app.py` властивість `get_angles` має гілки `if / elif / elif` для трикутника, квадрата і прямокутника та `raise ValueError` для невідомого типу.

**4.1. ДО: тест лише для трикутника** (файл `stage1_only_triangle.py`)

```bash
coverage erase
coverage run -m pytest stage1_only_triangle.py
coverage report -m
```

![Скріншот-6: тільки трикутник](img/6_before_triangle.png)

**4.2. ПІСЛЯ: тести для трикутника, квадрата, прямокутника та інших випадків** (файл `test_app.py`)

```bash
coverage erase
coverage run -m pytest test_app.py
coverage report -m
```

![Скріншот-7: усі фігури](img/7_after_all.png)

| | Покриття | Miss | BrPart | Непокриті рядки |
|---|---|---|---|---|
| До (лише трикутник) | 53 % | 8 | 2 | 18, 24-28, 32-33 |
| Після (усі тести) | 90 % | 2 | 1 | 32-33 |

**Які рядки були пропущені до змін:**
- рядок 18: `return self._length` (властивість `get_figure_length` не викликалась);
- рядки 24-28: гілки `elif` для квадрата і прямокутника та `raise ValueError`;
- рядки 32-33: код у блоці `if __name__ == "__main__":`.

Тест для трикутника проходив лише першу гілку `if`, тому решта умов лишилася непокритою. Після додавання тестів для квадрата, прямокутника, `get_figure_length` та зміненого типу фігури лишилися непокритими лише рядки 32-33.

---

**5. Різниця між покриттям рядків і покриттям розгалужень**

- **Line coverage** показує, чи виконувався рядок коду хоча б один раз.
- **Branch coverage** показує, чи пройшли тести кожен напрямок умовного переходу (і «умова істинна», і «умова хибна»).

Приклад: `if x: do()` має 100 % line coverage, якщо тест викликав `do()`. Але branch coverage буде неповним, поки жоден тест не перевірив випадок, коли `x` хибне. У звіті це видно у стовпці `BrPart`. У нашому прикладі `BrPart = 1` через умову `if __name__ == "__main__":`: з тестів вона завжди хибна, і гілка «істинна» не виконується.

Налаштування `branch = true` у `.coveragerc` вмикає вимірювання розгалужень.

---

**6. Налаштування `.coveragerc`**

```ini
[run]
source = .
branch = true

[report]
omit =
    test_*.py
    stage*.py
    no_assert_demo.py
    */tests/*
    */__init__.py
    */.venv/*
```

- `source = .` означає аналіз Python-файлів у поточній папці;
- `branch = true` вмикає покриття гілок;
- `omit` виключає зі звіту тестові та службові файли. У звіті залишається лише `app.py`, тестових файлів там немає.

Файл потрібен, щоб налаштування зберігалися в проєкті, і не доводилося щоразу передавати параметри в командному рядку.

Аналогічні налаштування можна зберегти в `pyproject.toml`:

```toml
[tool.coverage.run]
source = ["."]
branch = true

[tool.coverage.report]
skip_empty = true
omit = ["test_*.py", "stage*.py", "*/.venv/*"]
exclude_lines = ['if __name__ == "__main__":']
fail_under = 80
```

---

**7. HTML-звіт**

```bash
coverage erase
coverage run -m pytest
coverage html
open htmlcov/index.html
```

![Скріншот-8: htmlcov/index.html](img/8_html_index.png)

Сторінка файлу `app_py.html`: непокриті рядки підсвічені червоним, а рядки з неповним покриттям гілок позначені жовтим.

![Скріншот-9: app_py.html із підсвічуванням](img/9_html_app.png)

**Призначення:** HTML-звіт зручний для людини: можна відкрити його в браузері й побачити, які саме рядки коду не виконувались.

---

**8. XML-звіт**

```bash
coverage xml
head -20 coverage.xml
```

![Скріншот-10: coverage.xml](img/10_xml.png)

**Призначення:** XML-звіт призначений для інструментів: CI-систем (GitHub Actions, Jenkins) і сервісів аналізу покриття (Codecov, SonarQube). Вони читають його автоматично, щоб показувати відсоток покриття або блокувати злиття коду при низькому покритті.

---

**9. `pragma: no cover`**

До змін рядки 32-33 (точка входу скрипта) рахувалися як непокриті, покриття було 90 %. Я позначив рядок із точкою входу:

```python
if __name__ == "__main__":  # pragma: no cover
    figure = Figure("квадрат", 5)
    print(...)
```

![Скріншот-11: код із pragma у VS Code](img/11_pragma_code.png)

```bash
coverage erase
coverage run -m pytest
coverage report -m
```

![Скріншот-12: покриття після pragma](img/12_pragma_report.png)

| | Stmts | Miss | Branch | BrPart | Cover |
|---|---|---|---|---|---|
| Без pragma | 22 | 2 | 8 | 1 | 90 % |
| З pragma | 19 | 0 | 6 | 0 | 100 % |

**Чому використано `pragma: no cover`.** Блок `if __name__ == "__main__":` це лише точка входу для ручного запуску скрипта. Вона не є частиною тестованої поведінки класу `Figure`, а логіка класу при цьому повністю покрита тестами. Тому виключення не приховує важливий код і не змінює покриття логіки `get_angles` та інших методів. Використовувати `pragma` лише для підвищення відсотка некоректно.

---

**10. Чого coverage не доводить**

Тест `no_assert_demo.py` викликає всі методи, але **нічого не перевіряє** (немає жодного `assert`):

```bash
coverage erase
coverage run -m pytest no_assert_demo.py
coverage report -m
```

![Скріншот-13: 100 % без assert](img/13_no_assert.png)

Покриття 100 %, хоча тест нічого не перевіряє.

Тепер у `app.py` навмисно вношу помилку: у гілці квадрата замінюю `return 4` на `return 5` (рядок 25) і запускаю обидва тести:

```bash
pytest no_assert_demo.py -q
```

![Скріншот-14: тест без assert не знайшов помилку](img/14_bug_not_found.png)

```bash
pytest test_app.py -q --tb=short
```

![Скріншот-15: тест з assert знайшов помилку](img/15_bug_found.png)

Після перевірки помилку виправлено назад (`return 4`).

**Висновок.** Тест без `assert` пройшов і мав 100 % покриття, але не помітив неправильне значення. Тест із `assert` (`assert 5 == 4`) одразу виявив помилку. Тому **100 % line coverage не означає відсутності помилок**: coverage показує лише те, що рядок виконувався, а не те, що його результат правильний. Гарантію дають перевірки очікуваних значень (`assert`).

---

**11. Мінімальний поріг покриття (`--cov-fail-under`)**

Власний поріг: **90 %**.

```bash
pytest --cov=app --cov-branch --cov-fail-under=90
```

![Скріншот-16: поріг досягнуто](img/16_fail_under_ok.png)

Результат: `Required test coverage of 90% reached. Total coverage: 100.00%`.

Перевірка негативного випадку: з одним тестом на трикутник поріг не досягається:

```bash
pytest stage1_only_triangle.py --cov=app --cov-branch --cov-fail-under=90
```

![Скріншот-17: поріг не досягнуто](img/17_fail_under_fail.png)

Результат: `FAIL Required test coverage of 90% not reached. Total coverage: 56.00%`. Команда завершується з ненульовим кодом, тому CI позначить таку збірку як невдалу.

---

**12. Перевірка coverage у CI (GitHub Actions)**

Файл `.github/workflows/coverage.yml` запускає тести з порогом 90 %, створює `coverage.xml` і завантажує його як артефакт. Якщо покриття нижче порога, збірка завершується невдало.

```yaml
- name: Tests with coverage (fail under 90%)
  run: pytest --cov=app --cov-branch --cov-report=xml --cov-report=term-missing --cov-fail-under=90
```

---

**13. Службові файли**

У `.gitignore` додано файли, які не потрібно комітити: `__pycache__/`, `.coverage`, `htmlcov/`, `.pytest_cache/`, `coverage.xml`.

---

**14. Висновок**

У ході роботи я навчився вимірювати покриття коду за допомогою `coverage.py` та `pytest-cov` для наборів `unittest` і `pytest`, читати звіт (`Stmts`, `Miss`, `Branch`, `BrPart`, `Missing`) і розрізняти покриття рядків та розгалужень. Додавши тести для всіх гілок `get_angles`, я підвищив покриття з 53 % до 90 %, а після виключення точки входу через `pragma: no cover` отримав 100 %. Також я налаштував `.coveragerc`, створив HTML- та XML-звіти, перевірив мінімальний поріг покриття і переконався на прикладі, що високе покриття саме по собі не гарантує якість тестів: без `assert` тест не знайшов помилку.
