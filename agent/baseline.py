
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path


SYSTEM = (
    "You are a Python coding agent. You are given a Python project "
    "whose tests fail. Fix the bug. Reply with the COMPLETE fixed "
    "contents of every file you change, using exactly this format:\n"
    "FILE: relative/path.py\n```python\n<entire file contents>\n```\n"
    "Do not change test files. Preserve existing APIs and behavior."
)

FILE_BLOCK = re.compile(
    r"FILE:\s*(\S+)\s*\n```(?:python)?\n(.*?)```",
    re.DOTALL
)


def run_tests(workdir):
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-x"],
            cwd=workdir,
            capture_output=True,
            text=True,
            timeout=30
        )
        return result.returncode == 0, result.stdout + result.stderr

    except subprocess.TimeoutExpired:
        return False, "Test execution timed out after 30 seconds."


def is_safe_source_path(rel_path, workdir):
    candidate = Path(rel_path)
    workdir = Path(workdir).resolve()

    if candidate.is_absolute() or ".." in candidate.parts:
        return False

    if candidate.suffix != ".py":
        return False

    if (
        candidate.name.startswith("test_")
        or candidate.name.endswith("_test.py")
        or "tests" in candidate.parts
        or "test" in candidate.parts
    ):
        return False

    target = (workdir / candidate).resolve()

    return (
        target.is_relative_to(workdir)
        and target.is_file()
    )


def run_baseline(task_dir, llm):
    """Baseline agent: sends all Python files and requests complete files."""

    task_dir = Path(task_dir).resolve()

    start_tokens = llm.total_tokens
    start_calls = llm.calls
    start_time = time.perf_counter()

    with tempfile.TemporaryDirectory(prefix="tokenslim_baseline_") as temp:
        workdir = Path(temp) / task_dir.name
        shutil.copytree(task_dir, workdir)

        initial_pass, test_output = run_tests(workdir)

        if initial_pass:
            return {
                "task": task_dir.name,
                "passed": True,
                "initial_pass": True,
                "patch_applied": False,
                "tokens": 0,
                "calls": 0,
                "latency_seconds": round(
                    time.perf_counter() - start_time, 3
                )
            }

        files_text = ""
        files_included = 0

        for path in sorted(workdir.rglob("*.py")):
            if "__pycache__" in path.parts:
                continue

            try:
                source = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue

            files_text += (
                f"FILE: {path.relative_to(workdir).as_posix()}\n"
                f"```python\n{source}\n```\n\n"
            )
            files_included += 1

        user_msg = (
            f"TASK:\nFix the failing Python tests without modifying tests.\n\n"
            f"PROJECT FILES:\n{files_text}\n"
            f"FAILING TESTS:\n{test_output}\n"
        )

        reply = llm.chat([
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": user_msg}
        ])

        files_changed = 0

        for rel_path, content in FILE_BLOCK.findall(reply):
            if not is_safe_source_path(rel_path, workdir):
                continue

            target = (workdir / rel_path).resolve()
            target.write_text(content, encoding="utf-8")
            files_changed += 1

        passed, verification = run_tests(workdir)

        return {
            "task": task_dir.name,
            "passed": passed,
            "initial_pass": False,
            "patch_applied": files_changed > 0,
            "files_included": files_included,
            "files_changed": files_changed,
            "context_characters": len(files_text),
            "tokens": llm.total_tokens - start_tokens,
            "calls": llm.calls - start_calls,
            "latency_seconds": round(
                time.perf_counter() - start_time, 3
            ),
            "verification_output": verification[:2000]
        }
