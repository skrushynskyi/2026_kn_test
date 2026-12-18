![Звіт до роботи](https://github.com/BobasB/it_college/raw/main/reports/pictures/logo-lit.jpg)

**Звіт до Роботи**

**Тема роботи: Тестування з бібліотекою pytest**

---

**1. Встановлення pytest**

Бібліотека встановлюється у віртуальне середовище з попередньої роботи командою:

```bash
pip install pytest
```

Перевірка версії: `pytest --version`

![Скріншот-1: встановлення pytest та версія](img/1_install.png)

---

**2. Основи**

У файлі `test_app.py` функції з префіксом `test_` pytest розпізнає як тести автоматично. Для перевірки використовується звичайний `assert`, а винятки перевіряються через `pytest.raises`.

```python
def test_triangle_type():
    triangle = Figure("трикутник", 4)
    assert triangle.type == "трикутник"


def test_invalid_length():
    with pytest.raises(AssertionError):
        Figure("квадрат", 0)
```

**2.1. Запуск усіх тестів з `-v`**

```bash
pytest -v
```

![Скріншот-2: результат pytest -v](img/2_pytest_v.png)

**2.2. Запуск одного тесту**

```bash
pytest test_app.py::test_triangle_type -v
```

![Скріншот-3: запуск одного тесту](img/3_single_test.png)

---

**3. Параметризація та fixtures**

**3.1. ⭐ Параметризований тест для всіх дозволених фігур**

```python
@pytest.mark.parametrize("figure", Figure.FIGURES)
def test_allowed_figure(figure):
    assert Figure(figure, 1).type == figure
```

```bash
pytest test_app.py -k test_allowed_figure -v
```

![Скріншот-4: параметризований тест](img/4_parametrize.png)

**3.2. ⭐ Fixture, що повертає фігуру з довжиною 10**

```python
@pytest.fixture
def length():
    return 10

@pytest.fixture
def square(length):
    return Figure("квадрат", length)

def test_square_fixture(square):
    assert square.type == "квадрат"
    assert square.get_figure_length == 10
    assert square.get_angles() == 4
```

Fixture `square` залежить від fixture `length`, pytest сам визначає порядок їх створення.

```bash
pytest test_app.py::test_square_fixture -v
```

![Скріншот-5: fixture square](img/5_fixture.png)

**3.3. 🔥 Тести для кожного неправильного типу та кожного неправильного значення довжини**

```python
@pytest.mark.parametrize("bad_type", ["коло", "", "Квадрат", 5, None])
def test_invalid_type(bad_type):
    with pytest.raises(AssertionError):
        Figure(bad_type, 1)


@pytest.mark.parametrize("bad_length", [0, -1, -0.5, "10", None, True])
def test_invalid_length_values(bad_length):
    with pytest.raises(AssertionError):
        Figure("квадрат", bad_length)
```

```bash
pytest test_app.py -k "invalid" -v
```

![Скріншот-6: неправильні типи та довжини](img/6_invalid.png)

**3.4. Fixture з `yield` (очищення) та вбудовані `tmp_path`, `capsys`**

```python
@pytest.fixture
def text_file(tmp_path):
    path = tmp_path / "result.txt"
    path.write_text("готово", encoding="utf-8")
    yield path
    path.unlink()   # виконається після тесту

def test_text_file(text_file):
    assert text_file.read_text(encoding="utf-8") == "готово"
```

```bash
pytest test_app.py -k "text_file or capsys" -v
```

![Скріншот-7: fixture з yield та capsys](img/7_yield_capsys.png)

---

**4. Розширені можливості pytest**

**4.1. ⭐ Маркер `unit` для двох тестів і запуск лише їх**

Маркер `@pytest.mark.unit` додано до `test_triangle_type` та `test_invalid_length`. Маркери зареєстровані в `pyproject.toml`:

```toml
[tool.pytest.ini_options]
markers = [
    "unit: швидкі юніт-тести",
    "slow: повільні тести",
]
```

```bash
pytest -m unit -v
```

![Скріншот-8: запуск лише тестів із маркером unit](img/8_marker_unit.png)

**4.2. ⭐ Fixture зі `scope="module"` у двох тестах**

У `conftest.py`:

```python
@pytest.fixture(scope="module")
def allowed_figures():
    return Figure.FIGURES
```

Використовується у двох тестах: `test_allowed_figures_not_empty` та `test_allowed_figures_contains_square`. Fixture створюється один раз на модуль і повторно використовується обома тестами.

```bash
pytest test_app.py -k allowed_figures_ -v --setup-show
```

![Скріншот-9: fixture зі scope=module (--setup-show)](img/9_scope_module.png)

**4.3. `autouse=True` та `conftest.py`**

Спільні fixtures (`length`, `square`, `allowed_figures`) винесені в `conftest.py`, тому їх не потрібно імпортувати в тести. Fixture `log_test` має `autouse=True` і запускається для кожного тесту автоматично (вивід видно з ключем `-s`):

```bash
pytest test_app.py::test_triangle_type -v -s
```

![Скріншот-10: autouse fixture](img/10_autouse.png)

**4.4. Допоміжні команди**

```bash
pytest --collect-only
```

![Скріншот-11: pytest --collect-only](img/11_collect_only.png)

**4.5. 🔥 Навмисно зламаний тест: `pytest -x --tb=short`**

У файлі `broken_demo.py` тест `test_broken_angles` навмисно містить помилку: у квадрата 4 кути, а очікується 3.

```python
def test_broken_angles():
    assert Figure("квадрат", 5).get_angles() == 3
```

```bash
pytest broken_demo.py -x --tb=short
```

![Скріншот-12: pytest -x --tb=short](img/12_broken_x.png)

**Пояснення результату.** Перший тест пройшов (`.`), другий впав (`F`). pytest показав рядок із помилкою та порівняння `assert 4 == 3`. Через `-x` запуск зупинився після першої помилки, тому третій тест `test_never_runs_with_x` взагалі не виконувався. Ключ `--tb=short` скоротив traceback до найважливіших рядків.

---

**5. Загальний результат запуску всіх тестів**

```bash
pytest -v
```

![Скріншот-13: усі тести пройшли](img/13_all_passed.png)

---

**6. Різниця між тестом `unittest.TestCase` та функцією `pytest`**

| | `unittest.TestCase` | `pytest` |
|---|---|---|
| Структура | Обов'язковий клас, що успадковує `TestCase` | Звичайна функція `test_...` |
| Перевірки | Методи `self.assertEqual`, `self.assertTrue`, `self.assertRaises` | Простий `assert` з детальним поясненням помилки |
| Винятки | `with self.assertRaises(...)` | `with pytest.raises(...)` |
| Підготовка даних | `setUp` / `tearDown` | fixtures (`@pytest.fixture`, `yield`, `scope`) |
| Кілька наборів даних | `self.subTest(...)` | `@pytest.mark.parametrize` |
| Підміна `input` | `@patch("builtins.input")` | fixture `monkeypatch` |
| Групування тестів | Лише класи та модулі | Маркери (`-m unit`) |

Приклад однієї й тієї ж перевірки:

```python
# unittest
class TestFigure(unittest.TestCase):
    def test_triangle_type(self):
        self.assertEqual(Figure("трикутник", 4).type, "трикутник")

# pytest
def test_triangle_type():
    assert Figure("трикутник", 4).type == "трикутник"
```

---

**7. Приклади використання параметризації, fixture та маркера**

- **Параметризація:** `@pytest.mark.parametrize("figure", Figure.FIGURES)`: один тест виконується для кожної дозволеної фігури, і кожен набір даних відображається в звіті окремо (на відміну від `subTest`, кожен випадок є самостійним тестом).
- **Fixture:** `square(length)`: готує об'єкт `Figure("квадрат", 10)` для тестів, може залежати від інших fixtures і має область дії `function` за замовчуванням.
- **Маркер:** `@pytest.mark.unit`: дозволяє запускати лише потрібну групу тестів командою `pytest -m unit -v`.

---

**8. Висновок**

У ході роботи я встановив бібліотеку `pytest` та написав тести для класу `Figure`. Було використано звичайний `assert` і `pytest.raises` для перевірки винятків, параметризацію `@pytest.mark.parametrize`, fixtures (залежні, з `yield`, зі `scope="module"`, `autouse`, вбудовані `tmp_path` та `capsys`), а також `conftest.py` для спільних fixtures. Я навчився групувати тести за допомогою маркерів, реєструвати їх у `pyproject.toml` і запускати вибірково (`-m unit`, `-k`), а також користуватися ключами `--collect-only`, `-x`, `--tb=short` для пошуку проблем. Порівняно з `unittest`, pytest дозволяє писати коротші й читабельніші тести та має зручніший механізм підготовки даних.
