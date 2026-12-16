# Звіт до лабораторної роботи №5
## Тема: Автоматизація за допомогою GitHub Actions
**Предмет:** Тестування ПС та К
**Виконав:** Неофіт Ігор, група КН-310

### Мета роботи
Навчитися автоматизувати перевірку коду через GitHub Actions: створити workflow з шаблону і власні, запускати їх за push, вручну з параметрами і за розкладом, використати кілька jobs, умови `if:` і баджі.

Завдання: [it_college/notes/08_github_actions](https://github.com/BobasB/it_college/tree/main/notes/08_github_actions), матеріали групи [2025_kn31_oop/.github/workflows](https://github.com/BobasB/2025_kn31_oop/tree/main/.github/workflows).

Репозиторій ще не відправлено на GitHub, тому workflow виконано локально тими самими командами, а місця для скриншотів з GitHub залишено в кінці.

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
`cron.yml` запускається щосереди о 07:30 UTC (09:30 за Києвом):
```yaml
on:
  schedule:
    # хвилина година день-місяця місяць день-тижня (час UTC)
    # 07:30 UTC щосереди = 09:30 за Києвом узимку (UTC+2), 10:30 влітку (UTC+3)
    - cron: '30 7 * * 3'
  workflow_dispatch:     # щоб перевірити вручну, не чекаючи середи
```
Найближчий запуск (`logs/03_check_workflows.txt`): `2026-12-16 Wed 07:30 UTC = 09:30 за Києвом`. Після першого запуску workflow треба вимкнути, щоб не витрачати хвилини.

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
Перший рядок `README.md` у корені містить 4 баджі `https://github.com/OWNER/REPO/actions/workflows/<файл>.yml/badge.svg`. `OWNER/REPO` заміню після push.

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
### Скриншоти з GitHub
1. Вкладка `Actions`, список workflow: `screenshots/05_github_actions_tab.png`
2. Шаблон `Python application`: `screenshots/06_github_template.png`
3. `labs-ci`, граф jobs: `screenshots/07_github_labs_ci_graph.png`
4. `labs-ci`, Summary: `screenshots/08_github_labs_ci_summary.png`
5. `python-app`, крок `Run Python`: `screenshots/09_github_python_app.png`
6. Форма `Run workflow`: `screenshots/10_github_manual_form.png`
7. Ручний запуск за замовчуванням: `screenshots/11_github_manual_default.png`
8. Ручний запуск з параметрами: `screenshots/12_github_manual_custom.png`
9. Запуск за розкладом: `screenshots/13_github_cron_run.png`
10. Workflow вимкнено: `screenshots/14_github_cron_disabled.png`
11. Баджі: `screenshots/15_github_badges.png`

Посилання на роботу: 

---
### Висновок
- **Що зроблено:** створив 4 workflow (шаблон з кроком `Run Python`, тести робіт 01–04 з матрицею і `needs`, ручний запуск з параметрами і `if:`, запуск за розкладом), додав баджі, перевірив workflow лінтерами і виконав їх кроки локально.
- **Чи досягнуто мети:** локально так, усі jobs `success`; запуск на GitHub буде після push.
- **Нові знання:** workflow видно, лише якщо вони лежать у `.github/workflows/` кореня; cron працює в UTC; `fail-fast`, `needs` і `always()` визначають, що станеться після падіння однієї job; дані користувача краще передавати в shell через `env`.
- **Чи вдалось відповісти на всі питання:** так.
- **Чи вдалося виконати всі завдання:** усі, крім тих, що потребують GitHub: скриншоти вкладки `Actions`, запуск за розкладом і посилання для Google Classroom.
- **Складності:** немає доступу до GitHub, тому написав утиліту, яка виконує кроки workflow локально; матриця показала, що на Python 3.12 тест роботи №4 поводиться інакше.
- **Feedback:** корисна робота: тести тепер запускаються автоматично.
- **Suggestions:** у README оновити версії actions у прикладах до `@v7`.
