![Звіт до роботи](https://github.com/BobasB/it_college/raw/main/reports/pictures/logo-lit.jpg)

**Звіт до Роботи**

**Тема роботи: Інтеграційне тестування**

---

**1. Мета роботи**

Протестувати невеликий Flask-застосунок: користувач створює завдання через HTTP-запит, застосунок зберігає його в SQLite, а потім експортує список завдань у JSON-файл. На відміну від юніт-тестів, база даних і файлова система **не замінюються mock-об'єктами**: тести використовують тимчасову папку (`tmp_path`) і перевіряють повний сценарій від HTTP-запиту до збережених даних.

---

**2. Встановлення залежностей і запуск**

```bash
pip install flask pytest
```

![Скріншот-1: встановлення залежностей](img/1_install.png)

Запуск усіх тестів:

```bash
pytest -v
```

![Скріншот-2: результат pytest -v](img/2_pytest_v.png)

Запуск одного тесту:

```bash
pytest test_app.py::test_create_task -v
```

![Скріншот-3: тест створення завдання](img/3_create_task.png)

---

**3. Структура застосунку**

| Частина | Призначення |
|---|---|
| `init_db(db_path)` | створює таблицю `tasks` у SQLite |
| `get_tasks(db_path)` | повертає всі завдання, упорядковані за `id` |
| `export_tasks(db_path, export_path)` | записує завдання з бази у JSON-файл |
| `load_tasks_file(path)` | читає JSON-файл, для пошкодженого кидає `ValueError` |
| `POST /tasks` | створює завдання (`201`) або повертає помилку (`400`) |
| `GET /tasks` | повертає список завдань (`200`) |
| `POST /export` | експортує завдання у JSON-файл (`200`) |
| `DELETE /tasks/<id>` | видаляє завдання з бази й оновлює JSON-файл (`200`/`404`) |

**Fixtures для ізоляції тестів:**

```python
@pytest.fixture
def client(db_path, export_path):
    app = create_app(db_path, export_path)   # db_path, export_path лежать у tmp_path
    app.config["TESTING"] = True
    return app.test_client()                  # тестовий клієнт: сервер не запускається
```

Кожен тест отримує **окрему тимчасову базу та окремий JSON-файл**. Робочі дані користувача не змінюються, а після тесту тимчасові файли видаляються автоматично.

---

**4. Тестування вебзастосунку (HTTP-відповіді)**

Flask надає тестовий клієнт, тому справжній сервер не потрібен. Перевіряються статуси `200`, `201`, `400`, `404` та вміст JSON-відповіді.

**4.1. Успішне створення завдання (`201`): перевірка HTTP, SQLite**

```python
def test_create_task(client, db_path):
    response = client.post("/tasks", json={"title": "Вивчити pytest"})

    # HTTP-відповідь
    assert response.status_code == 201
    assert response.get_json() == {"id": 1, "title": "Вивчити pytest"}
    # фактичний запис у SQLite
    assert db_rows(db_path) == [(1, "Вивчити pytest")]
```

Скріншот цього тесту наведено вище (Скріншот-3).

**4.2. ⭐ POST-запит без поля `title` (`400`)**

```python
def test_create_task_without_title(client, db_path):
    response = client.post("/tasks", json={})

    assert response.status_code == 400
    assert "error" in response.get_json()
    assert db_rows(db_path) == []          # у базу нічого не записано
```

Додатково параметризований тест перевіряє порожній, пробільний, нетекстовий `title` та неправильну назву поля.

```bash
pytest -k "title" -v
```

![Скріншот-4: POST без title та неправильні значення](img/4_no_title.png)

---

**5. Тестування бази даних (SQLite)**

`init_db` створює таблицю `tasks`; тести працюють з окремою тимчасовою базою. Перевіряється не лише HTTP-відповідь, а й фактичний запис у таблиці: функція `db_rows` читає базу напряму через `sqlite3`.

**5.1. ⭐ Два завдання та їх порядок у базі**

```python
def test_two_tasks_order_in_db(client, db_path):
    client.post("/tasks", json={"title": "Перше"})
    client.post("/tasks", json={"title": "Друге"})

    assert db_rows(db_path) == [(1, "Перше"), (2, "Друге")]
```

```bash
pytest -k "two_tasks" -v
```

![Скріншот-5: порядок завдань у базі](img/5_two_tasks.png)

---

**6. Тестування файлів (JSON)**

Функція `export_tasks` записує завдання у JSON-файл у тимчасовій папці (`tmp_path`).

```python
def test_export_tasks_to_json(client, export_path):
    client.post("/tasks", json={"title": "Вивчити pytest"})
    client.post("/tasks", json={"title": "Написати звіт"})

    response = client.post("/export")

    assert response.status_code == 200
    assert response.get_json() == {"exported": 2}
    assert json.loads(export_path.read_text(encoding="utf-8")) == [
        {"id": 1, "title": "Вивчити pytest"},
        {"id": 2, "title": "Написати звіт"},
    ]
```

**6.1. ⭐ Порожній список та пошкоджений JSON-файл**

```python
def test_export_empty_list(db_path, export_path):
    init_db(db_path)
    count = export_tasks(db_path, export_path)
    assert count == 0
    assert load_tasks_file(export_path) == []


def test_load_corrupted_json_file(export_path):
    export_path.write_text("{це не json", encoding="utf-8")
    with pytest.raises(ValueError, match="Пошкоджений"):
        load_tasks_file(export_path)
```

```bash
pytest -k "empty or corrupted" -v
```

![Скріншот-6: порожній список та пошкоджений JSON](img/6_empty_corrupted.png)

---

**7. 🔥 Маршрут `DELETE /tasks/<int:task_id>`**

Маршрут видаляє завдання з бази та оновлює JSON-файл, тому видалений запис зникає з обох місць.

```python
def test_delete_task_removes_from_db_and_json(client, db_path, export_path):
    client.post("/tasks", json={"title": "Залишити"})
    client.post("/tasks", json={"title": "Видалити"})
    client.post("/export")
    assert len(load_tasks_file(export_path)) == 2

    response = client.delete("/tasks/2")

    assert response.status_code == 200
    assert response.get_json() == {"deleted": 2}
    assert db_rows(db_path) == [(1, "Залишити")]                          # SQLite
    assert load_tasks_file(export_path) == [{"id": 1, "title": "Залишити"}]  # JSON


def test_delete_missing_task(client):
    response = client.delete("/tasks/999")
    assert response.status_code == 404
```

```bash
pytest -k "delete" -v
```

![Скріншот-7: видалення завдання](img/7_delete.png)

---

**8. Які компоненти взаємодіють у кожному тесті**

| Тест | Компоненти, що взаємодіють | Що перевіряється |
|---|---|---|
| `test_init_db_creates_table` | `init_db` + SQLite | таблиця `tasks` створена |
| `test_create_task` | HTTP-маршрут `POST /tasks` + SQLite | статус `201`, JSON-відповідь, запис у базі |
| `test_two_tasks_order_in_db` | два POST-запити + SQLite | порядок записів у базі |
| `test_list_tasks` | `POST /tasks` + `GET /tasks` + SQLite | статус `200`, список завдань |
| `test_create_task_without_title` | маршрут + валідація + SQLite | статус `400`, база порожня |
| `test_create_task_invalid_title` | маршрут + валідація + SQLite | `400` для неправильних значень |
| `test_export_tasks_to_json` | POST-запити + `POST /export` + SQLite + файлова система | вміст JSON-файла збігається з базою |
| `test_export_empty_list` | `export_tasks` + SQLite + файлова система | порожній масив `[]` |
| `test_load_corrupted_json_file` | `load_tasks_file` + файлова система | `ValueError` для пошкодженого файла |
| `test_delete_task_removes_from_db_and_json` | `DELETE` + SQLite + файлова система | видалення з бази та з JSON |
| `test_delete_missing_task` | маршрут `DELETE` + SQLite | статус `404` |

---

**9. Юніт-тест та інтеграційний тест**

- **Юніт-тест** перевіряє одну функцію ізольовано (залежності замінюють mock-об'єктами).
- **Інтеграційний тест** перевіряє спільну роботу кількох компонентів: маршруту Flask, бізнес-логіки, SQLite та файлової системи. У нашому випадку реальна база й реальний файл у тимчасовій папці.
- **Системний тест** перевіряє програму майже так, як її використовує кінцевий користувач (запущений сервер, реальні запити).

Робочу базу даних у тестах не використовують: для кожного тесту створюються тимчасові ресурси через `tmp_path`.

---

**10. Загальний результат**

Усі 14 тестів пройшли успішно (див. Скріншот-2).

---

**11. Висновок**

У ході роботи я протестував Flask-застосунок з базою SQLite та експортом у JSON. Я використав тестовий клієнт Flask і fixture `tmp_path` для ізоляції тестів, перевірив HTTP-статуси `200`, `201`, `400`, `404` разом з вмістом відповідей, а також фактичні записи в SQLite та вміст JSON-файла. Додатково я перевірив порожній список, пошкоджений JSON, порядок завдань у базі та новий маршрут `DELETE`. Інтеграційні тести перевіряють взаємодію кількох компонентів без mock-об'єктів, тому знаходять помилки, які юніт-тести не помічають.
