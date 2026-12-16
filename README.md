[![Тести лабораторних 01–04](https://github.com/igor-neofita/testing_labs/actions/workflows/labs-ci.yml/badge.svg)](https://github.com/igor-neofita/testing_labs/actions/workflows/labs-ci.yml) [![Python application](https://github.com/igor-neofita/testing_labs/actions/workflows/python-app.yml/badge.svg)](https://github.com/igor-neofita/testing_labs/actions/workflows/python-app.yml) [![Ручний запуск](https://github.com/igor-neofita/testing_labs/actions/workflows/manual.yml/badge.svg)](https://github.com/igor-neofita/testing_labs/actions/workflows/manual.yml) [![coverage-03](https://github.com/igor-neofita/testing_labs/actions/workflows/coverage.yml/badge.svg)](https://github.com/igor-neofita/testing_labs/actions/workflows/coverage.yml)

# Лабораторні роботи з дисципліни «Тестування ПС та К»
**Виконав:** Неофіт Ігор, група КН-310

| № | Тема | Папка |
|---|---|---|
| 1 | unittest | [01_unittest](./01_unittest/REPORT.md) |
| 2 | pytest | [02_pytest](./02_pytest/REPORT.md) |
| 3 | Покриття коду (coverage) | [03_coverage](./03_coverage/REPORT.md) |
| 4 | Інтеграційне тестування | [04_integration_testing](./04_integration_testing/REPORT.md) |
| 5 | GitHub Actions | [05_github_actions](./05_github_actions/REPORT.md) |

Workflow лежать у [.github/workflows](./.github/workflows):
- `labs-ci.yml`: тести робіт 01–04 на кожен push і PR;
- `python-app.yml`: шаблон «Python application»;
- `manual.yml`: ручний запуск з параметрами;
- `cron.yml`: запуск за розкладом;
- `coverage.yml`: покриття з роботи №3.
