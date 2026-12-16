"""Статична перевірка workflow-файлів понад синтаксис (те, чого actionlint не знає про наш репозиторій).

Запуск з кореня репозиторію:  python 05_github_actions/tools/check_workflows.py
Код виходу 0 — усе гаразд, 1 — знайдено проблеми.

Перевіряє:
  * файли лежать саме в .github/workflows/ і відстежуються git (GitHub бачить лише закомічене);
  * у кожного workflow унікальне ім'я (README ⭐: два файли з різними name);
  * working-directory, cache-dependency-path, path артефактів, файли у `python X.py` —
    існують серед файлів git (а не лише на диску);
  * усі `${{ inputs.X }}` оголошені в workflow_dispatch.inputs;
  * cron має 5 полів і задає конкретний день тижня (README ⭐);
  * версії actions збігаються з очікуваними (EXPECTED_ACTIONS).
"""
import re
import shlex
import subprocess
import sys
from pathlib import Path, PurePosixPath

import yaml

WORKFLOWS = Path(".github/workflows")
# Останні мажорні версії на момент виконання роботи (перевірено через GitHub API, лог 01)
EXPECTED_ACTIONS = {
    "actions/checkout": "v7",
    "actions/setup-python": "v7",
    "actions/upload-artifact": "v7",
    "codecov/codecov-action": "v7",
}

problems: list[str] = []


def problem(where: str, text: str) -> None:
    problems.append(f"{where}: {text}")
    print(f"  ПОМИЛКА  {text}")


def ok(text: str) -> None:
    print(f"  OK       {text}")


def report(good: bool, where: str, text: str) -> None:
    ok(text) if good else problem(where, text)


def git_files() -> set[str]:
    out = subprocess.run(["git", "ls-files", "--cached"], capture_output=True, text=True, check=True).stdout
    return set(out.splitlines())


def git_dirs(files: set[str]) -> set[str]:
    dirs = {"."}
    for name in files:
        for parent in PurePosixPath(name).parents:
            dirs.add(str(parent))
    return dirs


def triggers(doc: dict) -> dict:
    # PyYAML (YAML 1.1) читає ключ `on` як True
    on = doc.get("on", doc.get(True))
    if isinstance(on, str):
        return {on: None}
    if isinstance(on, list):
        return {name: None for name in on}
    return on or {}


def check_cron(where: str, expr: str) -> None:
    fields = expr.split()
    if len(fields) != 5:
        problem(where, f"cron '{expr}' має {len(fields)} полів замість 5")
        return
    minute, hour, _, _, weekday = fields
    if not (minute.isdigit() and 0 <= int(minute) <= 59 and hour.isdigit() and 0 <= int(hour) <= 23):
        problem(where, f"cron '{expr}': хвилина/година не є одним конкретним значенням")
    elif weekday == "*":
        problem(where, f"cron '{expr}': день тижня не задано (README ⭐ вимагає обраний день)")
    else:
        ok(f"cron '{expr}' = {int(hour):02d}:{int(minute):02d} UTC, день тижня {weekday}")


def in_git(target: str, pool: set[str], where: str, text: str) -> None:
    """Повідомляє, чи є файл/папка серед того, що потрапить на GitHub."""
    found = target in pool
    report(found, where, f"{text} {'є в git' if found else 'НЕМАЄ в git'}")


def check_action(where: str, job_id: str, step: dict, files: set[str], dirs: set[str], job_text: str) -> None:
    uses = step["uses"]
    repo, _, version = uses.partition("@")
    expected = EXPECTED_ACTIONS.get(repo)
    if expected is None:
        problem(where, f"{job_id}: невідомий action {uses}")
    elif version != expected:
        problem(where, f"{job_id}: {uses}, очікувалось @{expected}")
    with_ = step.get("with") or {}
    if "cache-dependency-path" in with_:
        dependency = str(with_["cache-dependency-path"])
        in_git(dependency, files, where, f"{job_id}: cache-dependency-path={dependency}")
    if "files" in with_:  # звіт покриття не в git: його має створити попередній крок цієї ж job
        target = PurePosixPath(str(with_["files"]))
        in_git(str(target.parent), dirs, where, f"{job_id}: files={target}, папка {target.parent}")
        makes = "--cov-report=xml" in job_text or "coverage xml" in job_text
        report(makes, where, f"{job_id}: {target.name} {'створюється' if makes else 'НЕ створюється'} кроком цієї job")
    if "upload-artifact" in repo:
        parent = str(PurePosixPath(str(with_["path"]).rstrip("/")).parent)
        in_git(parent, dirs, where, f"{job_id}: артефакт {with_['path']}, папка {parent}")


def check_run(where: str, job_id: str, step: dict, wd: str, files: set[str]) -> None:
    for line in str(step.get("run", "")).splitlines():
        words = line.split() if "${{" in line else shlex.split(line, comments=True)
        for word, arg in zip(words, words[1:]):
            if word == "python" and arg.endswith(".py"):
                in_git(str(PurePosixPath(wd) / arg), files, where, f"{job_id}: python {arg} (з {wd})")
            if word == "-r" and arg.endswith(".txt"):
                in_git(str(PurePosixPath(wd) / arg), files, where, f"{job_id}: pip -r {arg} (з {wd})")


def check_job(where: str, job_id: str, job: dict, files: set[str], dirs: set[str]) -> None:
    default_wd = ((job.get("defaults") or {}).get("run") or {}).get("working-directory", ".")
    if "defaults" in job:
        in_git(default_wd, dirs, where, f"{job_id}: defaults.run.working-directory '{default_wd}'")
    for step in job.get("steps", []):
        if "uses" in step:
            check_action(where, job_id, step, files, dirs, yaml.safe_dump(job, allow_unicode=True))
            continue
        wd = step.get("working-directory", default_wd)
        if "working-directory" in step or wd not in dirs:
            in_git(wd, dirs, where, f"{job_id}: крок '{step.get('name')}' working-directory '{wd}'")
        check_run(where, job_id, step, wd, files)


def check_workflow(path: Path, files: set[str], dirs: set[str], names: dict[str, str]) -> None:
    where = str(path)
    print(f"\n== {where}")
    if where in files:
        ok("файл відстежується git")
    else:
        problem(where, "файл не доданий у git (git add), GitHub його не побачить")
    text = path.read_text(encoding="utf-8")
    doc = yaml.safe_load(text)
    name = doc.get("name", path.name)
    if name in names:
        problem(where, f"ім'я '{name}' вже використано у {names[name]}")
    names[name] = where
    on = triggers(doc)
    ok(f"name: '{name}', тригери: {', '.join(map(str, on))}")

    declared_inputs = set((on.get("workflow_dispatch") or {}).get("inputs") or {})
    for used in sorted(set(re.findall(r"(?:github\.event\.)?inputs\.(\w+)", text))):
        report(used in declared_inputs, where, f"inputs.{used} {'оголошено' if used in declared_inputs else 'НЕ оголошено'}")
    for item in on.get("schedule") or []:
        check_cron(where, item["cron"])
    for job_id, job in doc["jobs"].items():
        check_job(where, job_id, job, files, dirs)


def main() -> int:
    files = git_files()
    dirs = git_dirs(files)
    names: dict[str, str] = {}
    workflow_files = sorted(WORKFLOWS.glob("*.y*ml"))

    print("== Розташування")
    nested = [p for p in Path(".").glob("*/.github/workflows/*") if ".venv" not in p.parts]
    for p in nested:
        problem(str(p), "workflow не в корені репозиторію — GitHub його не побачить")
    if not nested:
        ok("workflow-файли лише в .github/workflows/ кореня репозиторію")

    for path in workflow_files:
        check_workflow(path, files, dirs, names)

    print(f"\nWorkflow: {len(workflow_files)}, унікальних імен: {len(names)}, проблем: {len(problems)}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
