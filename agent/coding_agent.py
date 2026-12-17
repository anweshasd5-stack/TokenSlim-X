import re
import shutil
import tempfile
import time
from pathlib import Path

from agent.baseline import run_tests
from agent.context_optimizer import build_context


SYSTEM_PROMPT = """You are TokenSlim X, an expert Python coding agent.

Fix the failing tests using the smallest possible code change.
Return your fix ONLY using one or more SEARCH/REPLACE blocks in this exact format:

FILE: relative/path.py
<<<<<<< SEARCH
exact existing lines to replace
=======
new fixed lines
>>>>>>> REPLACE

RULES:
1. Do not modify test files.
2. Preserve existing APIs and behavior.
3. Copy the SEARCH lines verbatim from the source code shown, keeping it minimal (1-3 contiguous lines, exact indentation, including any comments in between).
4. Do not add explanations outside the blocks.
"""

PATCH_BLOCK_RE = re.compile(
    r"FILE:\s*(\S+)\s*\n"
    r"<<<<<<< SEARCH\s*\n(.*?)\n"
    r"=======\s*\n(.*?)\n"
    r">>>>>>> REPLACE",
    re.DOTALL,
)


def is_safe_source_path(raw, workdir):
    if not raw or raw == "/dev/null":
        return False

    if raw.startswith(("a/", "b/")):
        raw = raw[2:]

    candidate = Path(raw)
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
    return target.is_relative_to(workdir) and target.is_file()


def apply_patch(reply, workdir):
    """Apply SEARCH/REPLACE blocks safely inside the temporary workdir."""
    matches = PATCH_BLOCK_RE.findall(reply.strip())
    if not matches:
        return False, "No valid SEARCH/REPLACE block found."

    applied_count = 0
    for rel_path, search_text, replace_text in matches:
        if not is_safe_source_path(rel_path, workdir):
            return False, f"Unsafe or invalid target path: {rel_path}"

        target = (Path(workdir) / rel_path.removeprefix("a/").removeprefix("b/")).resolve()
        content = target.read_text(encoding="utf-8")

        if search_text in content:
            new_content = content.replace(search_text, replace_text, 1)
        else:
            # Fallback: match stripped lines to handle minor LLM whitespace/indentation drift
            c_lines = content.splitlines(keepends=True)
            s_lines = [l.strip() for l in search_text.strip().splitlines()]
            match_idx = None
            if s_lines:
                for i in range(len(c_lines) - len(s_lines) + 1):
                    if [c_lines[i + j].strip() for j in range(len(s_lines))] == s_lines:
                        match_idx = i
                        break
            if match_idx is None:
                return False, f"SEARCH block did not match any lines in {rel_path}."
            rep = replace_text if replace_text.endswith("\n") else replace_text + "\n"
            new_content = "".join(c_lines[:match_idx]) + rep + "".join(c_lines[match_idx + len(s_lines):])
        target.write_text(new_content, encoding="utf-8")
        applied_count += 1

    if applied_count == 0:
        return False, "Patch applied 0 changes."

    return True, f"Applied {applied_count} SEARCH/REPLACE block(s)."


def run_optimized(task_dir, llm, task_description=None, max_repair_attempts=2):
    """Self-healing, token-optimized coding agent with execution trace."""
    task_dir = Path(task_dir).resolve()

    start_prompt_tokens = llm.prompt_tokens
    start_completion_tokens = llm.completion_tokens
    start_calls = llm.calls
    start_time = time.perf_counter()

    timeline = []

    with tempfile.TemporaryDirectory(prefix="tokenslim_optimized_") as temp:
        workdir = Path(temp) / task_dir.name
        shutil.copytree(task_dir, workdir)

        initial_pass, test_output = run_tests(workdir)
        timeline.append({"step": "initial_test", "passed": initial_pass})

        if initial_pass:
            return {
                "task": task_dir.name,
                "passed": True,
                "initial_pass": True,
                "patch_applied": False,
                "tokens": 0,
                "prompt_tokens": 0,
                "completion_tokens": 0,
                "calls": 0,
                "latency_seconds": round(time.perf_counter() - start_time, 3),
                "timeline": timeline,
            }

        description = task_description or "Fix the failing Python project tests."
        optimized = build_context(workdir, description, test_output)
        timeline.append({
            "step": "context_selection",
            "files_selected": optimized["files_selected"],
            "files_available": optimized["files_available"],
            "context_characters": optimized["context_characters"],
        })

        user_message = (
            f"TASK:\n{description}\n\n"
            f"FAILING TESTS:\n{test_output}\n\n"
            f"RELEVANT SOURCE CODE:\n{optimized['context']}\n\n"
            "Return the minimal SEARCH/REPLACE fix."
        )
        prompt_characters = len(SYSTEM_PROMPT) + len(user_message)
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ]

        applied = False
        passed = False
        verification = ""

        for attempt in range(1, max_repair_attempts + 1):
            reply = llm.chat(messages)
            applied, apply_msg = apply_patch(reply, workdir)

            if not applied:
                verification = apply_msg
                timeline.append({
                    "step": f"repair_attempt_{attempt}",
                    "patch_applied": False,
                    "reason": apply_msg,
                })
                if attempt < max_repair_attempts:
                    messages.append({"role": "assistant", "content": reply})
                    messages.append({
                        "role": "user",
                        "content": (
                            f"Your patch failed: {apply_msg}\n"
                            "Return ONLY a valid FILE / <<<<<<< SEARCH / ======= / >>>>>>> REPLACE block."
                        ),
                    })
                continue

            passed, verification = run_tests(workdir)
            timeline.append({
                "step": f"repair_attempt_{attempt}",
                "patch_applied": True,
                "passed": passed,
            })

            if passed:
                break

            if attempt < max_repair_attempts:
                messages.append({"role": "assistant", "content": reply})
                messages.append({
                    "role": "user",
                    "content": (
                        f"Patch applied, but tests still fail:\n{verification[:1000]}\n"
                        "Return ONLY a minimal SEARCH/REPLACE block to fix the remaining failure."
                    ),
                })

        return {
            "task": task_dir.name,
            "passed": passed,
            "initial_pass": False,
            "patch_applied": applied,
            "files_selected": optimized["files_selected"],
            "files_available": optimized["files_available"],
            "context_characters": optimized["context_characters"],
            "prompt_characters": prompt_characters,
            "prompt_tokens": llm.prompt_tokens - start_prompt_tokens,
            "completion_tokens": llm.completion_tokens - start_completion_tokens,
            "tokens": (
                (llm.prompt_tokens - start_prompt_tokens)
                + (llm.completion_tokens - start_completion_tokens)
            ),
            "calls": llm.calls - start_calls,
            "latency_seconds": round(time.perf_counter() - start_time, 3),
            "verification_output": verification[:2000],
            "timeline": timeline,
        }