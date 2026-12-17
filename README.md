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
