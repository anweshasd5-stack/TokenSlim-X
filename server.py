import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from agent.coding_agent import run_optimized
from agent.llm import LLM
from agent.repository import build_repo_graph

app = FastAPI(title="TokenSlim X — Mission Control")

ROOT = Path(__file__).parent
RESULTS_DIR = ROOT / "results"
TASKS_DIR = ROOT / "benchmarks" / "tasks"


def _load_json(path: Path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


@app.get("/api/v1/benchmarks")
def get_benchmarks():
    baseline = _load_json(RESULTS_DIR / "baseline_benchmark.json", [])
    optimized = _load_json(RESULTS_DIR / "optimized_benchmark.json", [])
    return {"baseline": baseline, "optimized": optimized}


@app.get("/api/v1/graph/{task_name}")
def get_graph(task_name: str):
    task_path = (TASKS_DIR / task_name).resolve()
    if not task_path.is_relative_to(TASKS_DIR.resolve()) or not task_path.is_dir():
        return {"nodes": [], "edges": []}
    graph = build_repo_graph(task_path)
    return {"nodes": graph["nodes"], "edges": graph["edges"]}


@app.post("/api/v1/missions/{task_name}/run")
def run_mission(task_name: str):
    task_path = (TASKS_DIR / task_name).resolve()
    if not task_path.is_relative_to(TASKS_DIR.resolve()) or not task_path.is_dir():
        return {"error": f"Task '{task_name}' not found."}

    llm = LLM()
    result = run_optimized(task_path, llm)
    result["status"] = "passed" if result.get("passed") else "coding_failure"

    RESULTS_DIR.mkdir(exist_ok=True)
    opt_path = RESULTS_DIR / "optimized_benchmark.json"
    opt_path.write_text(json.dumps([result], indent=2), encoding="utf-8")
    return result


@app.get("/api/v1/tasks")
def list_tasks():
    if not TASKS_DIR.exists():
        return {"tasks": []}
    return {"tasks": sorted(p.name for p in TASKS_DIR.iterdir() if p.is_dir())}


@app.get("/", response_class=HTMLResponse)
def dashboard():
    html_path = ROOT / "dashboard.html"
    if not html_path.exists():
        return "<h1>dashboard.html missing</h1>"
    return html_path.read_text(encoding="utf-8")
