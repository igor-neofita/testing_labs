# Оригінальний приклад it_college (лише як об'єкт тестів)

`app.py` — **дослівна копія** `it_college/example/testing/04_integration_testing/app.py`
(BobasB/it_college, коміт `f04f701`). Файл не змінювався і застосунком цієї роботи не використовується.

Навіщо: `tests/test_example_defects.py` фіксує відомі дефекти прикладу через `@pytest.mark.xfail(strict=True)`.
Копія потрібна, щоб ці тести працювали й у CI, де репозиторію `it_college` поруч немає.
Дослівність перевірено: `logs/12_example_copy_diff.txt`.
