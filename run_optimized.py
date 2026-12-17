import json
from pathlib import Path

from openai import APIError

from agent.llm import LLM
from agent.coding_agent import run_optimized


def main():
    task_root = Path("benchmarks/tasks")

    if not task_root.exists():
        raise FileNotFoundError(f"Benchmark directory not found: {task_root}")

    task_dirs = sorted(path for path in task_root.iterdir() if path.is_dir())

    if not task_dirs:
        raise RuntimeError("No benchmark tasks found.")

    results = []

    for task_dir in task_dirs:
        print(f"\nRunning TokenSlim on: {task_dir.name}")

        try:
            llm = LLM()

            outcome = run_optimized(
                task_dir,
                llm,
                task_description=(
                    "Fix the failing Python tests without modifying tests."
                )
            )

            outcome["status"] = (
                "passed" if outcome["passed"] else "coding_failure"
            )
            results.append(outcome)

            label = "PASS" if outcome["passed"] else "FAIL"
            print(
                f"{task_dir.name}: {label} | "
                f"Tokens: {outcome['tokens']} | "
                f"Calls: {outcome['calls']}"
            )

        except APIError as error:
            print(f"{task_dir.name}: API ERROR | {type(error).__name__}")
            results.append({
                "task": task_dir.name,
                "passed": False,
                "status": "api_error",
                "error_type": type(error).__name__,
                "error": str(error)
            })

        except Exception as error:
            print(f"{task_dir.name}: RUNTIME ERROR | {type(error).__name__}")
            results.append({
                "task": task_dir.name,
                "passed": False,
                "status": "runtime_error",
                "error_type": type(error).__name__,
                "error": str(error)
            })

    Path("results").mkdir(exist_ok=True)
    Path("results/optimized_benchmark.json").write_text(
        json.dumps(results, indent=2)
    )

    completed = [item for item in results if "tokens" in item]
    passed = sum(item["passed"] for item in completed)
    failed = len(completed) - passed
    api_errors = sum(item["status"] == "api_error" for item in results)
    runtime_errors = sum(item["status"] == "runtime_error" for item in results)
    total_tokens = sum(item["tokens"] for item in completed)

    print("\nTOKENSLIM X BENCHMARK")
    print(f"Tasks attempted: {len(results)}")
    print(f"Completed: {len(completed)}")
    print(f"Passed: {passed}")
    print(f"Coding failures: {failed}")
    print(f"API errors: {api_errors}")
    print(f"Runtime errors: {runtime_errors}")
    print(f"Total tokens: {total_tokens}")
    print("Saved: results/optimized_benchmark.json")


if __name__ == "__main__":
    main()
