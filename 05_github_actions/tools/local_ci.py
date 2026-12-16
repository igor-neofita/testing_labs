"""Локальне виконання workflow GitHub Actions: ті самі команди, що в YAML, без копіювання вручну.

Запуск з кореня репозиторію:
    python 05_github_actions/tools/local_ci.py .github/workflows/labs-ci.yml \
        --python 3.12=/шлях/python3.12 --python 3.13=... --python 3.14=/usr/bin/python3.14 \
        [--event workflow_dispatch] [--input name=Ігор ...] --workdir /tmp/...

Що емулюється (і як):
  actions/checkout       -> копія ЗАКОМІЧЕНОГО/проіндексованого стану (git checkout-index), а не робочої папки;
  actions/setup-python   -> новий venv з потрібною версією Python, його bin/ першим у PATH;
  run:                   -> bash --noprofile --norc -eo pipefail (так запускає GitHub на ubuntu-latest);
  if:, ${{ }}, matrix, needs, inputs, env, secrets (порожні) -> власний обчислювач виразів;
  GITHUB_STEP_SUMMARY    -> тимчасовий файл, вміст друкується після job;
  upload-artifact, codecov -> не відправляються; друкується, ЩО було б відправлено.
Не емулюється: concurrency, permissions, timeout-minutes, кеш pip, справжні раннери GitHub.
"""
import argparse
import itertools
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import yaml

TOKEN = re.compile(r"\s*(?:(?P<str>'(?:[^']|'')*')|(?P<op>==|!=|&&|\|\||!|\(|\)|,)"
                   r"|(?P<num>\d+(?:\.\d+)?)|(?P<name>[A-Za-z_][\w\-]*(?:\.(?:[\w\-]+|\*))*))")


class Context:
    def __init__(self, data: dict, status: str = "success"):
        self.data, self.status = data, status

    def lookup(self, dotted: str):
        parts = dotted.split(".")
        if parts[:2] == ["github", "event"] and len(parts) > 2 and parts[2] == "inputs":
            parts = ["inputs", *parts[3:]]
        value = self.data
        for i, part in enumerate(parts):
            if part == "*":
                rest = ".".join(parts[i + 1:])
                return [Context(v).lookup(rest) if rest else v for v in value.values()]
            value = value.get(part, "") if isinstance(value, dict) else ""
        return value


def evaluate(expr: str, ctx: Context):
    """Перекладає вираз GitHub Actions у Python і обчислює його в обмеженому просторі імен."""
    out, pos = [], 0
    while pos < len(expr.rstrip()):
        m = TOKEN.match(expr, pos)
        if not m:
            raise ValueError(f"Невідомий синтаксис у виразі: {expr!r}")
        pos = m.end()
        if m["str"]:
            out.append(repr(m["str"][1:-1].replace("''", "'")))
        elif m["op"]:
            out.append({"&&": " and ", "||": " or ", "!": " not "}.get(m["op"], m["op"]))
        elif m["num"]:
            out.append(m["num"])
        else:
            name = m["name"]
            following = expr[pos:].lstrip()[:1]
            if following == "(":
                if name not in {"always", "success", "failure", "cancelled", "contains"}:
                    raise ValueError(f"Функція {name}() не підтримується")
                out.append(f"_{name}")
            elif name in {"true", "false", "null"}:
                out.append({"true": "True", "false": "False", "null": "None"}[name])
            else:
                out.append(f"_get({name!r})")
    namespace = {
        "_get": ctx.lookup,
        "_always": lambda: True,
        "_success": lambda: ctx.status == "success",
        "_failure": lambda: ctx.status == "failure",
        "_cancelled": lambda: False,
        "_contains": lambda haystack, needle: needle in haystack,
    }
    return eval("".join(out), {"__builtins__": {}}, namespace)  # noqa: S307 — лише перекладені токени


def condition(raw, ctx: Context) -> bool:
    if raw is None:
        return ctx.status == "success"
    text = str(raw).strip()
    if text.startswith("${{") and text.endswith("}}"):
        text = text[3:-2]
    if not re.search(r"\b(always|success|failure|cancelled)\(", text):
        text = f"success() && ({text})"
    return bool(evaluate(text, ctx))


def render(value, ctx: Context) -> str:
    def one(m):
        result = evaluate(m.group(1), ctx)
        if isinstance(result, bool):
            return "true" if result else "false"
        return "" if result is None else str(result)
    return re.sub(r"\$\{\{\s*(.*?)\s*\}\}", one, str(value))


def load(path: Path) -> dict:
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    doc["on"] = doc.pop(True, doc.get("on"))  # YAML 1.1: ключ `on` читається як True
    return doc


def first_cron(doc: dict) -> str:
    """github.event.schedule = рядок cron, яким запущено workflow (беремо перший із YAML)."""
    on = doc["on"] if isinstance(doc["on"], dict) else {}
    return (on.get("schedule") or [{}])[0].get("cron", "")


def job_order(jobs: dict) -> list[str]:
    done, order = set(), []
    while len(order) < len(jobs):
        for job_id, job in jobs.items():
            needs = job.get("needs", [])
            needs = [needs] if isinstance(needs, str) else needs
            if job_id not in done and all(n in done for n in needs):
                done.add(job_id)
                order.append(job_id)
    return order


def banner(text: str, char: str = "=") -> None:
    print(f"\n{char * 4} {text} {char * max(4, 76 - len(text))}", flush=True)


def run_job(job_id, job, combo, base, args, workflow_ctx, root: Path) -> str:
    ctx_data = {**workflow_ctx, "matrix": combo, "env": {}}
    ctx = Context(ctx_data)
    ctx_data["env"] = {k: render(v, ctx) for k, v in (job.get("env") or {}).items()}
    title = render(job.get("name", job_id), ctx)
    banner(f"JOB {job_id}: {title}")
    if "if" in job and not condition(job["if"], Context(ctx_data, "success")):
        print(f"[пропущено] умова job: if: {job['if']}")
        return "skipped"

    workspace = root / f"ws-{job_id}-{'-'.join(map(str, combo.values())) or 'single'}"
    summary = root / f"summary-{workspace.name}.md"
    summary.write_text("", encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.startswith(("VIRTUAL_ENV", "PYTHON", "COVERAGE"))}
    env.update(GITHUB_STEP_SUMMARY=str(summary), GITHUB_EVENT_NAME=args.event, CI="true",
               GITHUB_ACTIONS="true", PIP_DISABLE_PIP_VERSION_CHECK="1", PYTHONDONTWRITEBYTECODE="1",
               PIP_CACHE_DIR=str(root / "pip-cache"), **ctx_data["env"])
    default_wd = ((job.get("defaults") or {}).get("run") or {}).get("working-directory", ".")
    status = "success"
    for number, step in enumerate(job["steps"], 1):
        ctx = Context(ctx_data, status)
        name = render(step.get("name") or step.get("uses") or step.get("run", "").splitlines()[0], ctx)
        if not condition(step.get("if"), ctx):
            print(f"\n--- крок {number}: {name}\n[пропущено] if: {step.get('if', 'success()')}")
            continue
        print(f"\n--- крок {number}: {name}", flush=True)
        uses = step.get("uses", "")
        with_ = {k: render(v, ctx) for k, v in (step.get("with") or {}).items()}
        workspace.mkdir(exist_ok=True)  # на раннері папка робочого простору існує навіть без checkout
        if uses.startswith("actions/checkout@"):
            shutil.copytree(base, workspace, dirs_exist_ok=True)
            count = sum(1 for p in workspace.rglob("*") if p.is_file())
            print(f"[checkout] {count} файлів з індексу git -> {workspace.name}/")
            continue
        if uses.startswith("actions/setup-python@"):
            version = with_["python-version"]
            interpreter = args.python[version]
            venv = root / f"venv-{workspace.name}"
            subprocess.run([interpreter, "-m", "venv", str(venv)], check=True)
            env["PATH"] = f"{venv / 'bin'}{os.pathsep}{env['PATH']}"
            env["VIRTUAL_ENV"] = str(venv)
            real = subprocess.run([venv / "bin/python", "--version"], capture_output=True, text=True).stdout.strip()
            cache = with_.get("cache")
            note = f"; cache: {cache} ({with_.get('cache-dependency-path')}), локально не кешується" if cache else ""
            print(f"[setup-python] python-version: {version} -> {real}{note}")
            continue
        if uses.startswith("actions/upload-artifact@"):
            target = workspace / with_["path"]
            found = [p for p in (target.rglob("*") if target.is_dir() else [target]) if p.is_file()]
            print(f"[upload-artifact] name={with_['name']}: {len(found)} файл(ів) у {with_['path']}, "
                  "локально не завантажується")
            continue
        if uses:
            print(f"[{uses}] зовнішній сервіс — локально не викликається; with: {sorted(with_)}")
            continue
        wd = workspace / step.get("working-directory", default_wd)
        script = render(step["run"], ctx)
        step_env = {**env, **{k: render(v, ctx) for k, v in (step.get("env") or {}).items()}}
        print("\n".join(f"  $ {line}" for line in script.strip().splitlines()), flush=True)
        started = time.monotonic()
        result = subprocess.run(["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", script],
                                cwd=wd, env=step_env, stdin=subprocess.DEVNULL)
        print(f"[exit code {result.returncode}, {time.monotonic() - started:.1f} с]", flush=True)
        if result.returncode != 0:
            status = "failure"
    if summary.read_text(encoding="utf-8").strip():
        print("\n[GITHUB_STEP_SUMMARY]\n" + summary.read_text(encoding="utf-8").rstrip())
    print(f"\n==> job {job_id} {'/'.join(map(str, combo.values()))}: {status}")
    return status


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("workflow", type=Path)
    parser.add_argument("--python", action="append", default=[], help="версія=шлях до інтерпретатора")
    parser.add_argument("--event", default="push")
    parser.add_argument("--input", action="append", default=[], help="name=value для workflow_dispatch")
    parser.add_argument("--workdir", type=Path, required=True, help="тимчасова папка (видаляється в кінці)")
    args = parser.parse_args()
    args.python = dict(item.split("=", 1) for item in args.python)

    doc = load(args.workflow)
    dispatch = (doc["on"] or {}).get("workflow_dispatch") or {} if isinstance(doc["on"], dict) else {}
    inputs = {k: v.get("default", "") for k, v in (dispatch.get("inputs") or {}).items()}
    for item in args.input:
        key, value = item.split("=", 1)
        if key not in inputs:
            raise SystemExit(f"Невідомий input: {key}")
        inputs[key] = {"true": True, "false": False}.get(value, value) if isinstance(inputs[key], bool) else value
    if args.event != "workflow_dispatch":
        inputs = {}

    args.workdir.mkdir(parents=True, exist_ok=False)
    root = Path(tempfile.mkdtemp(dir=args.workdir))
    base = root / "checkout"
    subprocess.run(["git", "checkout-index", "--all", f"--prefix={base}/"], check=True)
    banner(f"WORKFLOW {doc['name']} ({args.workflow}), подія: {args.event}", "#")
    if inputs:
        print("inputs:", ", ".join(f"{k}={v!r}" for k, v in inputs.items()))

    workflow_ctx = {"inputs": inputs, "needs": {}, "secrets": {},
                    "github": {"event_name": args.event, "ref": "refs/heads/main",
                               "event": {"schedule": first_cron(doc) if args.event == "schedule" else ""}}}
    results = []
    try:
        for job_id in job_order(doc["jobs"]):
            job = doc["jobs"][job_id]
            needs = job.get("needs", [])
            needs = [needs] if isinstance(needs, str) else needs
            visible = {n: workflow_ctx["needs"][n] for n in needs}
            failed_need = any(v["result"] != "success" for v in visible.values())
            ctx_for_job = {**workflow_ctx, "needs": visible}
            matrix = (job.get("strategy") or {}).get("matrix") or {}
            combos = [dict(zip(matrix, values)) for values in itertools.product(*matrix.values())] or [{}]
            statuses = []
            for combo in combos:
                if failed_need and "always()" not in str(job.get("if", "")):
                    banner(f"JOB {job_id}")
                    print(f"[пропущено] залежність needs не успішна: {visible}")
                    statuses.append("skipped")
                    continue
                statuses.append(run_job(job_id, job, combo, base, args, ctx_for_job, root))
            result = "failure" if "failure" in statuses else "skipped" if set(statuses) == {"skipped"} else "success"
            workflow_ctx["needs"][job_id] = {"result": result}
            results.append((job_id, len(combos), statuses, result))
    finally:
        shutil.rmtree(args.workdir)

    banner("ПІДСУМОК", "#")
    for job_id, count, statuses, result in results:
        print(f"{job_id:<20} запусків: {count}  {' '.join(statuses):<26} -> {result}")
    final = "failure" if any(r[3] == "failure" for r in results) else "success"
    print(f"workflow: {final}; тимчасову папку видалено: {not args.workdir.exists()}")
    return 0 if final == "success" else 1


if __name__ == "__main__":
    sys.exit(main())
