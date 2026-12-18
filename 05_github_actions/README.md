[![Python application](https://github.com/skrushynskyi/2026_kn_test/actions/workflows/python-app.yml/badge.svg)](https://github.com/skrushynskyi/2026_kn_test/actions/workflows/python-app.yml)
[![Manual workflow](https://github.com/skrushynskyi/2026_kn_test/actions/workflows/manual.yml/badge.svg)](https://github.com/skrushynskyi/2026_kn_test/actions/workflows/manual.yml)
[![Scheduled workflow](https://github.com/skrushynskyi/2026_kn_test/actions/workflows/scheduled.yml/badge.svg)](https://github.com/skrushynskyi/2026_kn_test/actions/workflows/scheduled.yml)

![Звіт до роботи](https://github.com/BobasB/it_college/raw/main/reports/pictures/logo-lit.jpg)

**Звіт до Роботи**

**Тема роботи: Автоматизація за допомогою GitHub Actions**

---

**1. Створення першого Workflow з шаблону**

У вкладці `Actions` репозиторію знайдено шаблон `Python application`, натиснуто `Configure` та закомічено файл `.github/workflows/python-app.yml`. Workflow запускається при `push` та `pull_request` у гілку `main`.

![Скріншот-1: вкладка Actions зі списком workflow](img/1_actions_list.png)

**Що робить шаблонний Workflow по кроках:**

| Крок | Призначення |
|---|---|
| `actions/checkout@v4` | завантажує код репозиторію на віртуальну машину |
| `actions/setup-python@v5` | встановлює потрібну версію Python (3.12) |
| `Install dependencies` | оновлює `pip` та встановлює пакети з `requirements.txt` |
| `Lint with flake8` | перевіряє код на синтаксичні помилки та невизначені імена |
| `Test with pytest` | запускає тести |

Результат виконання Workflow:

![Скріншот-2: успішний запуск Python application](img/2_python_app_run.png)

---

**2. Редагування Workflow**

Додано крок, який запускає Python-файл лабораторної:

```yaml
- name: Run Python
  run: |
    python ./lab.py
```

**⭐ Крок, що запускає код з попередніх занять** (програма з класом `Figure`):

```yaml
- name: Run program from previous labs
  run: |
    python ./app.py
```

Обидва кроки виконуються в папці `05_github_actions` (параметр `working-directory`).

![Скріншот-3: виконання кроків Run Python та Run program from previous labs](img/3_run_python_steps.png)

---

**3. Запуск Workflow вручну та по Cron**

**3.1. Ручний запуск (`workflow_dispatch`)**

Файл `manual.yml` має тригер `workflow_dispatch`.

**⭐ Вхідний параметр `name`:**

```yaml
on:
  workflow_dispatch:
    inputs:
      name:
        description: "Ім'я для привітання (Executer = пропустити привітання)"
        required: false
        default: "Executer"
```

Під час ручного запуску (`Run workflow`) з'являється поле для введення параметра:

![Скріншот-4: діалог Run workflow із параметром](img/4_manual_dialog.png)

**3.2. Запуск за розкладом (`schedule`)**

**⭐ Файл `scheduled.yml`: щосереди о 15:00 UTC:**

```yaml
on:
  schedule:
    - cron: "0 15 * * 3"   # хвилина година день місяць день_тижня (3 = середа)
  workflow_dispatch:
```

Значення `cron` підібрано за допомогою [crontab.guru](https://crontab.guru/). Щоб не витрачати безкоштовні хвилини, Workflow виконано лише один раз (вручну через `workflow_dispatch`).

![Скріншот-5: файл scheduled.yml із cron](img/5_schedule_code.png)

![Скріншот-6: одноразовий запуск scheduled workflow](img/6_schedule_run.png)

---

**4. Декілька Workflow та завдань (jobs)**

**⭐ У репозиторії створено три окремі Workflow** (кожен файл у `.github/workflows/` це окремий Workflow зі своїм `name`):

| Файл | `name` | Тригер |
|---|---|---|
| `python-app.yml` | Python application | `push`, `pull_request` |
| `manual.yml` | Manual workflow | `workflow_dispatch` |
| `scheduled.yml` | Scheduled workflow | `schedule` (cron), `workflow_dispatch` |

Скріншот вкладки `Actions` з усіма Workflow наведено вище (Скріншот-1).

**⭐ Власні завдання (jobs).** У `manual.yml` описано два завдання, що виконуються паралельно:

```yaml
jobs:
  first_job:
    name: Run first Job
    ...
  second_job:
    name: Run Second Job
    ...
```

---

**5. Перевірка умов (`if:`)**

**⭐ Власні умови.** Крок привітання виконується лише коли передано ім'я, а весь `second_job` виконується лише за тієї ж умови:

```yaml
- name: Send greeting
  if: github.event.inputs.name != 'Executer'
  run: echo "Hello ${{ github.event.inputs.name }}"

second_job:
  if: github.event.inputs.name != 'Executer'
```

**Запуск 1: параметр за замовчуванням (`Executer`).** Крок привітання та `second_job` **пропущено** (skipped).

![Скріншот-7: запуск із параметром за замовчуванням, завдання пропущено](img/7_manual_default.png)

**Запуск 2: передано ім'я `Студент`.** Крок привітання та обидва завдання **виконано**.

![Скріншот-8: запуск з іменем, усі завдання виконано](img/8_manual_with_name.png)

---

**6. Баджі та статуси**

У першому рядку `README.md` додано Markdown-код баджів, згенерований через `Actions → вибір Workflow → ... → Create status badge`. Баджі показують результат останнього запуску кожного Workflow.

![Скріншот-9: баджі у README на сторінці репозиторію](img/9_badges.png)

---

**7. Висновок**

У ході роботи я створив у репозиторії три Workflow для GitHub Actions: шаблонний `Python application` (встановлення залежностей, flake8, запуск `lab.py`, програми з попередніх занять та тестів pytest), `Manual workflow` з ручним запуском, вхідним параметром, двома завданнями та умовами `if:`, а також `Scheduled workflow` із запуском за розкладом (cron). Я навчився запускати Workflow автоматично при `push`, вручну та за розкладом, керувати виконанням кроків і завдань за допомогою умов, а також додавати статус-баджі до `README.md`. Автоматизація дозволяє перевіряти код та запускати тести при кожній зміні без ручних дій.
