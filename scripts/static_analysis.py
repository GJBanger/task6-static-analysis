import argparse
import os
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CHECKS = [
    ("Black", ["black", "--check", "--diff", "src"]),
    ("Flake8", ["flake8", "src", "--extend-ignore=CCR001"]),
    (
        "Cognitive complexity",
        ["flake8", "src", "--max-cognitive-complexity=7", "--select=CCR001"],
    ),
    ("Pyrefly", ["pyrefly", "check"]),
    ("Vulture", ["vulture", "src", "vulture_whitelist.py"]),
    ("Bandit", ["bandit", "-r", "src"]),
    ("Pytest", ["python", "-m", "pytest", "-q"]),
]
AUDIT = [
    ("Vulture tests", ["vulture", "tests"], {0, 2}),
    ("Bandit tests", ["bandit", "-r", "tests"], {0, 1}),
]


def run(name, command, folder, report):
    print(f"\n=== {name}: {' '.join(command)} ===", flush=True)
    try:
        result = subprocess.run(
            command,
            cwd=folder,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="replace",
            check=False,
        )
        output = result.stdout
        code = result.returncode
    except OSError as exc:
        output = str(exc)
        code = 127
    print(output, end="\n" if not output.endswith("\n") else "", flush=True)
    print(f"Exit code: {code}", flush=True)
    fence = "`" * max(3, max((len(x) for x in re.findall(r"`+", output)), default=0) + 1)
    report.extend([
        f"## {name}",
        f"Команда: `{ ' '.join(command) }`",
        f"Код возврата: **{code}**",
        f"{fence}text\n{output.rstrip() or '(нет вывода)'}\n{fence}",
        "",
    ])
    return code


def baseline(report):
    report.append("# До исправлений (снимок оригинального src)")
    with tempfile.TemporaryDirectory() as directory:
        folder = Path(directory)
        with zipfile.ZipFile(ROOT / "reports/baseline-src.zip") as archive:
            archive.extractall(folder)
        for name in ("pyrefly.toml", ".flake8"):
            shutil.copyfile(ROOT / name, folder / name)
        run("Compile original src", ["python", "-m", "compileall", "-q", "src"], folder, report)
        for name, command in CHECKS[:6]:
            if name == "Vulture":
                command = ["vulture", "src"]
            run(name, command, folder, report)
        report.append("# До рефакторинга: устранён только синтаксический блокер")
        manager = folder / "src/ru/hse/client/AccountManager.py"
        source = manager.read_text(encoding="utf-8")
        manager.write_text(source.replace("\ndef call_register(", "\n    def call_register("), encoding="utf-8")
        for name, command in CHECKS[:6]:
            if name == "Vulture":
                command = ["vulture", "src"]
            run(name, command, folder, report)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline-only", action="store_true")
    args = parser.parse_args()
    report = ["# Отчёт статического анализа", ""]
    failed = False
    if not args.baseline_only:
        report.append("# После исправлений: обязательная цепочка")
        for name, command in CHECKS:
            code = run(name, command, ROOT, report)
            if code != 0:
                failed = True
        report.append("# Дополнительный диагностический анализ tests")
        for name, command, expected in AUDIT:
            code = run(name, command, ROOT, report)
            if code not in expected:
                failed = True
        report.append("# Результат обязательной цепочки")
        report.append("FAILED" if failed else "PASSED")
    baseline(report)
    output = "\n\n".join(report) + "\n"
    target = ROOT / "reports" / ("baseline.md" if args.baseline_only else "static-analysis.md")
    target.write_text(output, encoding="utf-8")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as file:
            file.write(output)
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
