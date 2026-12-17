<div align="center">

# TokenSlim-X

**Dependency-Aware Context Pruning for Token-Efficient Local AI Coding Agents**

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Ollama](https://img.shields.io/badge/Ollama-qwen2.5%3A3b-000000?style=flat-square)](https://ollama.com/)
[![Benchmark](https://img.shields.io/badge/Token%20Reduction-53.6%25-10B981?style=flat-square)](#benchmark-results)
[![Pass Rate](https://img.shields.io/badge/Tests%20Passing-3%2F3-2563EB?style=flat-square)](#benchmark-results)

*Fix multi-file Python bugs locally with a 3B model — sending only the code that actually matters.*

</div>

---

## Why TokenSlim-X?

Most AI coding agents dump the **entire repository** into the LLM prompt before attempting a fix. That wastes tokens, slows down inference, and distracts smaller local models with unrelated files.

**TokenSlim-X** parses your repository with Python's AST, builds a file-level dependency graph, and sends **only the connected call chain** to a local model (`qwen2.5:3b` via Ollama). It then applies a minimal `SEARCH/REPLACE` patch and verifies the fix with `pytest`.

- **53.6% total token reduction** across 3 benchmark repositories (`3,979 → 1,845` tokens)
- **66.4% reduction** on the 10-file `payroll_pipeline` repo by pruning 7 unrelated modules
- **100% local & free** — no paid API keys required
- **Live interactive dashboard** for inspecting dependency graphs, execution traces, and running benchmarks

---

## How It Works

```text
  [Failing Repo]
        │
        ▼
  1. Initial pytest Run       ──► Confirms the bug exists before editing
        │
        ▼
  2. AST Dependency Graph     ──► Extracts imports, symbols & dependents
        │
        ▼
  3. Context Ranking          ──► Keeps only connected files, drops noise
        │
        ▼
  4. Ollama (qwen2.5:3b)      ──► Generates minimal SEARCH/REPLACE patch
        │
        ▼
  5. pytest Verification      ──► Proves the fix passes (1 call / task)
```

---

## Benchmark Results

Evaluated locally on Apple Silicon using `qwen2.5:3b` via Ollama. Both runs use identical hardware and model weights — the only difference is **full-repo prompting (Baseline)** vs. **AST dependency-ranked context (TokenSlim-X)**.

| Metric | Baseline (Full Repo) | TokenSlim-X (Optimized) | Delta |
| :--- | :---: | :---: | :---: |
| **Tasks Evaluated** | 3 (`average_bug`, `invoice_engine`, `payroll_pipeline`) | 3 | — |
| **Pass Rate (1st Attempt)** | 3 / 3 | 3 / 3 | Maintained |
| **Total Tokens Used** | `3,979` | `1,845` | **−53.6%** |
| **Largest Repo (`payroll_pipeline`, 10 files)** | All 10 files sent | 3-file chain (`payroll.py` → `overtime.py` → `rates.py`) | **−66.4%** |

### Case Study: `payroll_pipeline` (10 nodes · 2 edges)

Instead of prompting all 10 files, TokenSlim-X maps the dependency graph and isolates the exact connected chain:

- **Included (3 files):** `payroll.py` → `overtime.py` → `rates.py`
- **Pruned (7 isolated files):** `audit_trail.py`, `bank_export.py`, `bonus_rules.py`, `department_budget.py`, `holiday_calendar.py`, `leave_tracker.py`, `notify_hr.py`

---

## Quickstart

### Prerequisites
- Python 3.10+
- [Ollama](https://ollama.com/) installed with `qwen2.5:3b` pulled:

```bash
ollama pull qwen2.5:3b
```

### 1. Clone & install

```bash
git clone https://github.com/anweshasd5-stack/TokenSlim-X.git
cd TokenSlim-X
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Verify local LLM connection

```bash
python3 check_llm.py
```

### 3. Launch the interactive dashboard

```bash
uvicorn server:app --reload --port 8000
```

Open **`[http://127.0.0.1:8000/](http://127.0.0.1:8000/)`** in your browser to:
- Switch between `average_bug`, `invoice_engine`, and `payroll_pipeline`
- Inspect the live **Dependency Graph** (files, imports, dependents, and function symbols)
- View the step-by-step **Execution Trace** (`initial_test` → `context_selection` → `repair_attempt_1`)
- Click **Run benchmark** to execute a live repair and update the charts

### 4. Run benchmarks from the CLI

```bash
python3 run_baseline.py
python3 run_optimized.py
```

---

## API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/v1/tasks` | Lists available benchmark repositories |
| `GET` | `/api/v1/benchmarks` | Returns baseline and optimized benchmark JSON results |
| `GET` | `/api/v1/graph/{task}` | Returns AST dependency graph nodes, edges, and symbols for a task |
| `POST` | `/api/v1/missions/{task}/run` | Runs TokenSlim-X live on the specified task and updates results |

---

## Repository Structure

```text
TokenSlim-X/
├── agent/                   # Core agent engine (AST ranking, patching, Ollama client)
├── benchmarks/tasks/        # average_bug, invoice_engine, payroll_pipeline
├── results/                 # Recorded JSON benchmark outputs
├── dashboard.html           # Multi-task interactive benchmark & graph console
├── server.py                # FastAPI backend
├── run_baseline.py          # Full-repo baseline runner
├── run_optimized.py         # TokenSlim-X optimized runner
├── check_llm.py             # Ollama connectivity check
└── pytest.ini
```

---

## Roadmap

- [x] **Milestone 1:** Local Ollama (`qwen2.5:3b`) engine, AST dependency ranking, `SEARCH/REPLACE` patching, 3-task benchmark (**53.6% reduction**), FastAPI + multi-task dashboard
- [ ] **Zero-Trust Verification Gate:** Pre-patch `ast.parse` syntax check and secret/hazard scanning before accepting edits
- [ ] **Autonomous Budget Governor:** Hard per-mission token and retry caps
- [ ] **Parallel Patch Arena:** Evaluate multiple candidate patches in isolated temp directories and keep the cheapest passing fix
- [ ] **Docker Sandbox:** Run untrusted repository tests inside containers

---

## Author

Built by **Anwesha Debta**  
GitHub: [@anweshasd5-stack](https://github.com/anweshasd5-stack)
