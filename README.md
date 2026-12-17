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
