# Інструменти для перевірки workflow

Встановлення: `pip install -r ../requirements.txt` (actionlint-py, shellcheck-py, yamllint, flake8, PyYAML, uv). Версії: `logs/00_install.txt`. Python 3.12 і 3.13 для матриці поставлено через `uv`, бо в системі є лише 3.14.

## Версії actions
Актуальні версії взято з публічного GitHub API (`logs/01_versions_and_template.txt`): `actions/checkout` v7.0.1, `actions/setup-python` v7.1.0, `actions/upload-artifact` v7.0.2, `codecov/codecov-action` v7.1.1. На раннерах доступні Python `3.12.16`, `3.13.18`, `3.14.11`.

## actionlint, shellcheck, yamllint
`logs/02_actionlint_yamllint.txt`. З відносним шляхом у `PATH` actionlint пише `Rule "shellcheck" was disabled: shellcheck resolves to executable in current directory` і не перевіряє `run:`-скрипти, хоча результат усе одно «0 errors». Тому shellcheck треба викликати з абсолютним шляхом.

## `check_workflows.py`
actionlint не знає, чи існують папки з `working-directory` і чи додано файли в git. `check_workflows.py` бере список файлів з `git ls-files` (те, що отримає `actions/checkout`) і перевіряє:
- шляхи і `working-directory`;
- оголошені `inputs`;
- що в cron задано день тижня;
- версії actions;
- що workflow лежать у `.github/workflows/` кореня репозиторію і додані в git;
- що всі `name` різні.

## Негативний тест (`logs/04_negative_check.txt`)
У тимчасовій копії репозиторію внесено 8 помилок:

| № | Помилка | Хто знайшов |
|---|---|---|
| 1 | `working-directory: 01_unitest` (одруківка) | `check_workflows.py` |
| 2 | `${{ matrix.pyton }}` | actionlint: `property "pyton" is not defined` |
| 3 | `inputs.labb` (не оголошено) | actionlint і `check_workflows.py` |
| 4 | cron без дня тижня `'30 7 * * *'` | `check_workflows.py` |
| 5 | `actions/checkout@v4` (застаріла) | `check_workflows.py` |
| 6 | `cd $GITHUB_WORKSPACE/...` без лапок | actionlint → shellcheck `SC2086` |
| 7 | workflow у `05_github_actions/.github/workflows/` | `check_workflows.py` |
| 8 | workflow не доданий у git | `check_workflows.py` |

## `local_ci.py`
Читає YAML і виконує кроки так, як раннер:
- `actions/checkout` бере проіндексований стан (`git checkout-index`), тож видно лише те, що додано через `git add`;
- `actions/setup-python` створює новий venv потрібної версії;
- `run:` виконує через `bash --noprofile --norc -eo pipefail`, як GitHub на `ubuntu-latest`;
- обчислює `if:`, `${{ matrix.* }}`, `inputs.*`, `needs.*.result`, `always()`, `contains()`;
- `GITHUB_STEP_SUMMARY` пише у файл і друкує його вміст.

Не емулюється: `concurrency`, `permissions`, `timeout-minutes`, кеш pip, справжні раннери, відправка артефактів і в Codecov.

| Лог | Workflow / подія |
|---|---|
| `05_local_python-app.txt` | `python-app.yml`, push |
| `06_local_labs-ci.txt` | `labs-ci.yml`, push |
| `07_local_manual_default.txt` | `manual.yml`, inputs за замовчуванням |
| `08_local_manual_custom.txt` | `manual.yml`, `name=Ігор, lab=04_integration_testing, python=3.12, run_cli=false` |
| `09_local_cron.txt` | `cron.yml`, подія `schedule` |
| `10_local_failure_demo.txt` | `labs-ci.yml` з навмисно зламаним тестом №2 (у копії) |
