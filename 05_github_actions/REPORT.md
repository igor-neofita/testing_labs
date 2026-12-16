# Звіт до лабораторної роботи №5
## Тема: Автоматизація за допомогою GitHub Actions
**Предмет:** Тестування ПС та К
**Виконав:** Неофіт Ігор, група КН-310

### Мета роботи
Навчитися автоматизувати перевірку коду через GitHub Actions: створити workflow з шаблону і власні, запускати їх за push, вручну з параметрами і за розкладом, використати кілька jobs, умови `if:` і баджі.

Завдання: [it_college/notes/08_github_actions](https://github.com/BobasB/it_college/tree/main/notes/08_github_actions), матеріали групи [2025_kn31_oop/.github/workflows](https://github.com/BobasB/2025_kn31_oop/tree/main/.github/workflows).

Репозиторій: https://github.com/igor-neofita/testing_labs. Спершу workflow перевірив локально тими самими командами, потім виконав на GitHub; результати з GitHub наведено в розділі «Запуски на GitHub».

---
### Виконання роботи
Усі workflow лежать у `.github/workflows/` кореня репозиторію: `python-app.yml`, `labs-ci.yml`, `manual.yml`, `cron.yml` і `coverage.yml` з роботи №3.

#### 1. Перший workflow з шаблону (⭐ ознайомитись з файлом)
`python-app.yml` зроблено з шаблону «Python application» (`actions/starter-workflows/ci/python-app.yml`, текст у `logs/01_versions_and_template.txt`). Що він робить:
1. `checkout` завантажує код на віртуальну машину;
2. `setup-python` ставить Python;
3. `pip install flake8 pytest` встановлює залежності;
4. `flake8` двічі: перший раз зупиняє збірку на синтаксичних помилках, другий лише друкує зауваження (`--exit-zero`);
5. `pytest` запускає тести.

`$default-branch` замінив на `main`, версії actions оновив до `@v7`, Python — 3.14.

Шаблон на GitHub: `Actions` → `New workflow` → `Python application` → `Configure`. У редакторі шаблону стоять `actions/checkout@v4`, `actions/setup-python@v3` і Python 3.10. Сторінку закрито без коміту, бо в репозиторії вже є змінена версія `python-app.yml`.
![Шаблон Python application](./screenshots/06_github_template.png "Actions -> New workflow -> Python application -> Configure")

#### 2. Редагування workflow (⭐ крок, що запускає код з попередніх занять)
```yaml
      # 5. ⭐ Запуск коду з попередніх занять
      - name: Run Python
        run: |
          python 01_unittest/manual_check.py
          python 03_coverage/cli.py 03_coverage/sample_figures.txt

      # 6. Тести роботи №1 (unittest зі стандартної бібліотеки, залежності не потрібні)
      - name: Test lab 01 with unittest
        working-directory: 01_unittest
        run: python -m unittest discover -v
```
Локально (`logs/05_local_python-app.txt`) крок `Run Python` виконався, тести роботи №1 дали `Ran 42 tests` `OK`.

На GitHub крок `Run Python` виконався так само (повний лог: `logs/13_github_python_app.txt`):
![Крок Run Python на GitHub](./screenshots/09_github_python_app.png "Python application -> build -> Run Python")

#### 3. Запуск вручну та за розкладом (⭐ параметр, ⭐ день тижня і година)
`manual.yml` має 4 вхідні параметри:
```yaml
on:
  workflow_dispatch:
    inputs:
      name:    {type: string,  default: Executer}   # ⭐ параметр
      lab:     {type: choice,  default: all, options: [all, 01_unittest, 02_pytest, 04_integration_testing]}
      python:  {type: choice,  default: "3.14", options: ["3.12", "3.13", "3.14"]}
      run_cli: {type: boolean, default: true}
```
Форма `Run workflow` на GitHub з усіма 4 параметрами:
![Форма Run workflow](./screenshots/10_github_manual_form.png "Ручний запуск з параметрами -> Run workflow")

`cron.yml` запускається щосереди о 09:30 UTC (11:30 за Києвом):
```yaml
on:
  schedule:
    # хвилина година день-місяця місяць день-тижня (час UTC)
    # 09:30 UTC щосереди = 11:30 за Києвом узимку (UTC+2), 12:30 влітку (UTC+3)
    - cron: '30 9 * * 3'
  workflow_dispatch:     # щоб перевірити вручну, не чекаючи середи
```
Спочатку був `'30 7 * * 3'` (07:30 UTC). Push відбувся в середу 2026-12-16 о 09:07 UTC, тому годину перенесено на 09:30 UTC того ж дня (окремий коміт `ЛР5: cron на 09:30 UTC (середа)`). Жодного запуску за розкладом GitHub у день здачі не виконав. Слот 09:30 UTC пропущено. Тоді о 10:22 UTC розклад тимчасово змінив на `'*/10 * * * *'` (коміт `27ad4f9`), але й за понад годину (до 11:26 UTC) не було жодного запуску з `event=schedule`. Документація GitHub попереджає, що події `schedule` можуть затримуватись під час навантаження, а частина запланованих запусків може бути пропущена. О 11:26 UTC повернув один розклад `'30 9 * * 3'` (коміт `d7b8cbc`).

Роботу самого workflow перевірив ручним запуском (`gh workflow run cron.yml`, `event=workflow_dispatch`, лог `logs/16_github_cron_manual_dispatch.txt`). Це **не** запуск за розкладом: крок «Чим запущено» друкує `Подія: workflow_dispatch` і порожній `Розклад:`. Тести роботи №1 дали `Ran 42 tests` `OK`. Workflow лишається увімкненим, тож якщо розклад спрацює пізніше, запуск з'явиться в `Actions` з подією `schedule`.
![Workflow «Запуск за розкладом»](./screenshots/13_github_cron_workflow.png "cron.yml: єдиний запуск #1 — Manually run (workflow_dispatch)")

#### 4. Кілька workflow і завдань (⭐ різні `name`, ⭐ власні jobs)
5 workflow мають різні імена. `labs-ci.yml` має 5 jobs: тести робіт 01, 02, 04 на Python 3.12 / 3.13 / 3.14 (матриця, `fail-fast: false`), робота 03 після 02 (`needs`) і підсумок:
```yaml
  lab3-coverage:
    name: "03 coverage (поріг 90%)"
    needs: lab2-pytest          # робота №3 побудована на коді роботи №2
  ...
  summary:
    name: Підсумок
    needs: [lab1-unittest, lab2-pytest, lab3-coverage, lab4-integration]
    if: always()               # виконується навіть якщо якась робота впала
```
Локально (`logs/06_local_labs-ci.txt`):
```text
lab1-unittest        запусків: 3  success success success    -> success
lab2-pytest          запусків: 3  success success success    -> success
lab3-coverage        запусків: 1  success                    -> success
lab4-integration     запусків: 3  success success success    -> success
summary              запусків: 1  success                    -> success
```
![Локальне виконання labs-ci.yml](./screenshots/02_local_labs_ci.png "labs-ci.yml: матриця 3.12/3.13/3.14")

На Python 3.12 робота №4 дає `45 passed, 2 skipped, 11 deselected, 3 xfailed`, бо там sqlite3 не попереджає про незакриті з'єднання і ці два тести пропускаються (звіт №4).

Якщо тест зламати (`logs/10_local_failure_demo.txt`), робота 03 пропускається, а `summary` робить workflow червоним:
```text
FAILED tests/test_basics.py::test_square_angles - AssertionError: assert 4 == 5
lab2-pytest          запусків: 3  failure failure failure    -> failure
lab3-coverage        запусків: 1  skipped                    -> skipped
summary              запусків: 1  failure                    -> failure
```
![Червоний статус і негативна перевірка](./screenshots/04_failure_and_negative_logs.png "Червоний статус")

#### 5. Умови `if:` (⭐ власна умова)
У `manual.yml`:
- крок `Send greeting` виконується, лише якщо `inputs.name != 'Executer'`;
- кожна робота перевіряється, лише якщо `inputs.lab == 'all'` або дорівнює її папці;
- job `goodbye` має `if: inputs.name == 'Executer'`.

Запуск з `name=Ігор, lab=04_integration_testing, python=3.12, run_cli=false` (`logs/08_local_manual_custom.txt`):
```text
Hello, Ігор! Обрано lab=04_integration_testing, Python 3.12
[пропущено] if: inputs.lab == 'all' || inputs.lab == '01_unittest'
[пропущено] if: inputs.lab == 'all' || inputs.lab == '02_pytest'
45 passed, 2 skipped, 11 deselected, 3 xfailed in 0.55s
[пропущено] if: inputs.run_cli
[пропущено] умова job: if: inputs.name == 'Executer'
```
![Ручний запуск: inputs та if](./screenshots/03_manual_inputs_if.png "manual.yml: за замовчуванням і з параметрами")

#### 6. Баджі
Перший рядок `README.md` у корені містить 4 баджі `https://github.com/igor-neofita/testing_labs/actions/workflows/<файл>.yml/badge.svg` (`labs-ci`, `python-app`, `manual`, `coverage`). Після push усі 4 показують `passing`:
![Баджі в README](./screenshots/15_github_badges.png "Баджі на головній сторінці репозиторію")

#### 7. Coverage (додатково)
У `labs-ci.yml` робота №3 перевіряє поріг 90% і пише таблицю покриття в `GITHUB_STEP_SUMMARY`. Крок `codecov/codecov-action@v7` виконується, лише якщо задано секрет `CODECOV_TOKEN`.

#### Перевірка workflow
Синтаксис перевірив actionlint з shellcheck і yamllint, а шляхи й `working-directory` відносно git — власний `tools/check_workflows.py`. Що це за інструменти і як працює локальний запуск, описано в [tools/README.md](./tools/README.md).
```text
verbose: Found 0 errors in 5 files
Workflow: 5, унікальних імен: 5, проблем: 0
```
![Статичні перевірки](./screenshots/01_static_checks.png "actionlint, yamllint, check_workflows.py")

На копії з 8 навмисними помилками перевірки знайшли всі 8 (`logs/04_negative_check.txt`).

---
### Запуски на GitHub
Push у `main` 2026-12-16 о 09:07 UTC, 7 комітів (по одному на роботи 1–4, ЛР5, перенесення cron, баджі). Список запусків: `logs/11_github_run_list.txt`, повні логи: `logs/12`–`16_github_*.txt` (`gh run view --log`).

| Workflow | Подія | Результат | Що показав |
|---|---|---|---|
| `Тести лабораторних 01–04` #3 | push | success, 49 s | 11 jobs: 01 `Ran 42 tests OK` ×3; 02 `77 passed` ×3; 03 `102 passed`, покриття 100.00% (поріг 90%); 04 `46 passed, 11 deselected, 4 xfailed` на 3.13/3.14 і `45 passed, 2 skipped, 11 deselected, 3 xfailed` на 3.12 |
| `Тести лабораторних 01–04` #1, #2 | push | cancelled | скасовані `concurrency: cancel-in-progress`, бо наступний push прийшов за кілька секунд |
| `Python application (Неофіт Ігор)` #1–#3 | push | success | крок `Run Python` виконав `manual_check.py` і `cli.py`, тести роботи №1 `Ran 42 tests OK` |
| `coverage-03` #1 | push | success | запустився лише раз, бо наступні коміти не змінювали `03_coverage/` (фільтр `paths`) |
| `Ручний запуск з параметрами` #1 | workflow_dispatch, параметри за замовчуванням | success | `Send greeting` пропущено, `Ім'я не передано (Executer)`; job `Прощання` виконано (`Goodbye, Executer`); Python 3.14.10: 42 / 77 / 46 тестів пройдено |
| `Ручний запуск з параметрами` #2 | `name=Ігор, lab=04_integration_testing, python=3.12, run_cli=false` | success | `Hello, Ігор! Обрано lab=04_integration_testing, Python 3.12`; кроки 01, 02 і `cli.py` пропущено; job `Прощання` skipped; Python 3.12.16: `45 passed, 2 skipped, 11 deselected, 3 xfailed` |
| `Python application (Неофіт Ігор)` #6, спроба 2 | re-run | success | додатковий запуск з браузера під час зйомки скриншотів |
| `Ручний запуск з параметрами` #3 | workflow_dispatch, параметри за замовчуванням | success | додатковий запуск з браузера під час зйомки скриншотів |
| `Запуск за розкладом` | schedule (`'30 9 * * 3'`, тимчасово `'*/10 * * * *'`) | не виконано | GitHub не запустив жодного разу з 09:07 до 11:26 UTC |
| `Запуск за розкладом` #1 | workflow_dispatch (вручну) | success, 11 s | `Подія: workflow_dispatch`, `Ran 42 tests` `OK`; підтверджує роботу workflow, але не розкладу |

Результати на GitHub збіглися з локальними (розділи 2, 4, 5).

![Вкладка Actions](./screenshots/05_github_actions_tab.png "Вкладка Actions: 5 workflow і 9 запусків")

![labs-ci: граф jobs](./screenshots/07_github_labs_ci_graph.png "labs-ci.yml: матриці 01, 02, 04, needs 03 -> Підсумок")

![labs-ci: Summary](./screenshots/08_github_labs_ci_summary.png "labs-ci.yml: таблиця покриття 03_coverage (100.00%) і таблиця результатів робіт")

![Ручний запуск за замовчуванням](./screenshots/11_github_manual_default.png "manual.yml #1: Executer, виконано Прощання")

![Ручний запуск з параметрами](./screenshots/12_github_manual_custom.png "manual.yml #2: Ігор, 04_integration_testing, Python 3.12; Прощання skipped")

Посилання на роботу: https://github.com/igor-neofita/testing_labs/tree/main/05_github_actions

---
### Висновок
- **Що зроблено:** створив 4 workflow (шаблон з кроком `Run Python`, тести робіт 01–04 з матрицею і `needs`, ручний запуск з параметрами і `if:`, запуск за розкладом), додав баджі, перевірив workflow лінтерами і виконав їх кроки локально.
- **Чи досягнуто мети:** так: на GitHub усі workflow, запущені за push і вручну, завершились `success`, результати збіглися з локальними.
- **Нові знання:** workflow видно, лише якщо вони лежать у `.github/workflows/` кореня; cron працює в UTC; `fail-fast`, `needs` і `always()` визначають, що станеться після падіння однієї job; дані користувача краще передавати в shell через `env`.
- **Чи вдалось відповісти на всі питання:** так.
- **Чи вдалося виконати всі завдання:** усі, крім запуску за розкладом: розклад налаштовано, але GitHub у день здачі не виконав жодного scheduled-запуску; workflow перевірено ручним запуском.
- **Складності:** до push workflow не можна було запустити на GitHub, тому написав утиліту, яка виконує їхні кроки локально; матриця показала, що на Python 3.12 тест роботи №4 поводиться інакше; перші два запуски `labs-ci` скасувала `concurrency`, бо push-і йшли один за одним. GitHub не виконав жодного запуску за розкладом навіть з тимчасовим `'*/10 * * * *'`.
- **Feedback:** корисна робота: тести тепер запускаються автоматично.
- **Suggestions:** у README оновити версії actions у прикладах до `@v7`.
