# TokenSlim-X

Dependency-aware context pruning for local, token-efficient AI coding agents.

**TokenSlim-X** reduces prompt size during automated bug repair by constructing a file-level Abstract Syntax Tree (AST) dependency graph and passing only the connected call chain to a local LLM (`qwen2.5:3b` via Ollama). Patches are applied as minimal `SEARCH/REPLACE` edits and verified against `pytest`.

---

## Summary of Results

| Benchmark Metric | Baseline (Full Repo) | TokenSlim-X (AST-Ranked) | Delta |
| :--- | :---: | :---: | :---: |
| Tasks Evaluated | 3 | 3 | — |
| First-Attempt Pass Rate | 3 / 3 | 3 / 3 | 0% |
| Total Prompt Tokens | `3,979` | `1,845` | **-53.6%** |
| Largest Task (`payroll_pipeline`, 10 files) | 10 files sent | 3-file chain | **-66.4%** |

*Environment: Apple Silicon, Ollama (`qwen2.5:3b`), identical model weights and temperature across baseline and optimized runs.*

---

## Problem Statement

Conventional coding agents serialize the entire repository into the prompt context prior to generating a patch. On multi-file repositories this causes:

1. **Token overhead** proportional to total codebase size rather than fault scope.
2. **Context dilution**, which degrades patch accuracy on smaller, locally hosted models.
3. **Higher inference latency** during prefill.

TokenSlim-X constrains context selection to the minimal connected subgraph relevant to the failing test suite.

---

## Architecture

```mermaid
flowchart LR
    A[Failing Repository] --> B[pytest: Reproduce Failure]
    B --> C[AST Dependency Graph]
    C --> D[Context Ranker]
    D --> E["Ollama (qwen2.5:3b)"]
    E --> F[SEARCH/REPLACE Patch]
    F --> G[pytest: Verify Fix]
```

### Pipeline Stages

1. **Failure Reproduction:** Executes `pytest` prior to any modification to confirm the baseline failure state.
2. **Static Analysis:** Parses Python source files with the standard-library `ast` module to extract imports, defined symbols, and cross-file references.
3. **Subgraph Selection:** Ranks and retains only files within the connected dependency chain; isolated modules are excluded.
4. **Patch Generation:** Queries local `qwen2.5:3b` to emit minimal `SEARCH/REPLACE` blocks instead of full-file rewrites.
5. **Verification:** Re-runs `pytest` to validate the applied patch.

---

## Evaluation Methodology

Both baseline and optimized runners execute against the same three self-contained Python benchmark repositories under identical hardware and model parameters:

- `average_bug` — small single-utility regression
- `invoice_engine` — multi-module pricing/tax calculation bug
- `payroll_pipeline` — 10-file repository (`2` dependency edges) containing 7 isolated modules

### Case Study: `payroll_pipeline`

- **Retained (3 files):** `payroll.py` -> `overtime.py` -> `rates.py`
- **Pruned (7 isolated files):** `audit_trail.py`, `bank_export.py`, `bonus_rules.py`, `department_budget.py`, `holiday_calendar.py`, `leave_tracker.py`, `notify_hr.py`

Reproducible benchmark outputs are recorded in `results/baseline_benchmark.json` and `results/optimized_benchmark.json`.

---

## Quickstart

### Prerequisites

- Python 3.10+
- [Ollama](https://ollama.com/) with `qwen2.5:3b` available locally:

```bash
ollama pull qwen2.5:3b
```

### Installation

```bash
git clone [https://github.com/anweshasd5-stack/TokenSlim-X.git](https://github.com/anweshasd5-stack/TokenSlim-X.git)
cd TokenSlim-X
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Verify LLM Connectivity

```bash
python3 check_llm.py
```

### Run Benchmarks (CLI)

```bash
python3 run_baseline.py
python3 run_optimized.py
```

### Launch Inspection Dashboard

```bash
uvicorn server:app --reload --port 8000
```

Navigate to `http://127.0.0.1:8000/` to inspect dependency graphs, execution traces (`initial_test` -> `context_selection` -> `repair_attempt_1`), and trigger live benchmark runs.

---

## HTTP API

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/v1/tasks` | Lists available benchmark repositories. |
| `GET` | `/api/v1/benchmarks` | Returns recorded baseline and optimized JSON results. |
| `GET` | `/api/v1/graph/{task}` | Returns AST dependency graph nodes, edges, and symbols for `{task}`. |
| `POST` | `/api/v1/missions/{task}/run` | Executes TokenSlim-X against `{task}` and updates benchmark results. |

---

## Repository Layout

```text
TokenSlim-X/
├── agent/                   # AST analyzer, context ranker, patcher, Ollama client
├── benchmarks/tasks/        # average_bug, invoice_engine, payroll_pipeline
├── results/                 # Recorded JSON benchmark outputs
├── dashboard.html           # Interactive graph & benchmark console
├── server.py                # FastAPI service
├── run_baseline.py          # Full-repository baseline runner
├── run_optimized.py         # AST-ranked optimized runner
├── check_llm.py             # Ollama connectivity check
└── pytest.ini               # Test runner configuration
```

---

## Current Limitations & Planned Work

- **Static resolution only:** Dynamic imports (`importlib`), reflection, and runtime dependency injection are not yet captured in the AST graph.
- **Unisolated test execution:** Benchmark tests currently execute on the host environment; container sandboxing is planned.

### Roadmap

- [x] Milestone 1: Local Ollama (`qwen2.5:3b`) inference, AST dependency ranking, `SEARCH/REPLACE` patching, 3-task benchmark (`-53.6%` tokens), FastAPI dashboard.
- [ ] Pre-patch verification gate (`ast.parse` syntax validation and basic secret/hazard scanning).
- [ ] Hard per-mission token and retry budget caps.
- [ ] Parallel candidate patch evaluation in isolated temporary directories.
- [ ] Docker-based execution sandbox for untrusted repositories.

---

## Author

Anwesha Debta — [@anweshasd5-stack](https://github.com/anweshasd5-stack)
