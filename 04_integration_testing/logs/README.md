# Логи до роботи №4

| Твердження | Лог |
|---|---|
| Залежності встановлено, версії | `00_install.txt` |
| Приклад it_college: 3 passed і 1 passed | `01_example_it_college.txt` |
| Приклад лишає незакриті з'єднання SQLite | `02_example_resource_warning.txt` |
| Перший запуск (до доповнень з матеріалів групи): 51 passed | `03_first_run.txt` |
| Приклад віддає 500 на `title` як число і на тіло-список, DELETE немає | `04_example_probe_bad_requests.txt` |
| Перевірка на незакриті з'єднання працює: приклад падає, мій код ні | `05_resource_warning_detector.txt`, скриншот 4 |
| Після тестів не лишається тестових даних (`.db`, `tasks.json`), порівняння з типовою поведінкою pytest | `06_no_leftovers.txt`, скриншот 3 |
| Фінальний результат: 57 passed, 4 xfailed (61 тест) | `07_pytest_v.txt`, скриншот 1 |
| Вибірковий запуск: 11 unit і 50 integration (46 passed, 4 xfailed) | `08_markers.txt`, скриншот 2 |
| Запуск одного тесту за README | `09_single_test.txt` |
| У тестах немає mock і patch | `10_no_mocks.txt`, скриншот 3 |
| `capsys` ловить налагоджувальний `print`; traceback Flask іде в `logging`, а не в stderr | `11_capsys_vs_logging_probe.txt` |
| `example_it_college/app.py` — копія прикладу | `12_example_copy_diff.txt` |
| `xfail(strict=True)` стає помилкою, якщо дефект виправлено | `13_xfail_strict_demo.txt` |
| sqlite3 видає ResourceWarning лише з Python 3.13 | `14_resource_warning_by_python_version.txt` |
| Без `skipif` на 3.12 xfail-тест давав `XPASS(strict)` | `15_ci_py312_xpass_before_skipif.txt` |
| На 3.12 з `skipif`: `56 passed, 2 skipped, 3 xfailed` | `16_python312_skipif.txt`, `05_github_actions/logs/06_local_labs-ci.txt` |
| `indirect`-параметризація (3 набори) і видалення з наперед заповненої бази | `07_pytest_v.txt` |
| Попередня версія xfail-тестів лишала папки `tmp*` у `/tmp`; поточна — ні | `17_tempdir_leak_before_fix.txt`, `06_no_leftovers.txt` |
