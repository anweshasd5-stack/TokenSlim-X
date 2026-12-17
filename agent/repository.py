import ast
import re
from pathlib import Path


def extract_identifiers(text):
    return set(re.findall(r"[A-Za-z_][A-Za-z0-9_]{2,}", text.lower()))


def _is_source_file(path, workdir):
    relative = path.relative_to(workdir)
    return not (
        "__pycache__" in relative.parts
        or any(part.startswith(".") for part in relative.parts)
        or path.name.startswith("test_")
        or path.name.endswith("_test.py")
        or "tests" in relative.parts
        or "test" in relative.parts
    )


def inspect_python_file(path):
    """Extract source, symbols (functions/classes), and imported module names."""
    try:
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source)

        symbols = set()
        imports = set()

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                symbols.add(node.name.lower())
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    imports.add(alias.name.split(".")[0].lower())
            elif isinstance(node, ast.ImportFrom) and node.module:
                imports.add(node.module.split(".")[0].lower())

        return source, symbols, imports

    except (OSError, SyntaxError, UnicodeDecodeError):
        return "", set(), set()


def build_repo_graph(workdir):
    """Build the Neural Repository Digital Twin (nodes, edges, and impact map)."""
    workdir = Path(workdir)
    nodes = {}
    stem_to_paths = {}

    for path in sorted(workdir.rglob("*.py")):
        if not _is_source_file(path, workdir):
            continue

        source, symbols, imports = inspect_python_file(path)
        if not source:
            continue

        rel = path.relative_to(workdir).as_posix()
        nodes[rel] = {
            "path": rel,
            "stem": path.stem.lower(),
            "symbols": sorted(symbols),
            "imports": sorted(imports),
            "source": source,
            "lines": len(source.splitlines()),
        }
        stem_to_paths.setdefault(path.stem.lower(), []).append(rel)

    edges = []
    dependents = {rel: set() for rel in nodes}

    for rel, info in nodes.items():
        for imp in info["imports"]:
            for target_rel in stem_to_paths.get(imp, []):
                if target_rel != rel:
                    edges.append({"source": rel, "target": target_rel, "type": "imports"})
                    dependents[target_rel].add(rel)

    return {
        "nodes": [
            {
                "id": info["path"],
                "symbols": info["symbols"],
                "lines": info["lines"],
                "imports_count": len(info["imports"]),
                "dependents": sorted(dependents[info["path"]]),
            }
            for info in nodes.values()
        ],
        "edges": edges,
        "_raw": nodes,
        "_dependents": dependents,
    }


def predict_change_impact(workdir, changed_path):
    """Return all files that directly or indirectly depend on changed_path."""
    graph = build_repo_graph(workdir)
    dependents = graph["_dependents"]
    visited = set()
    stack = [changed_path]

    while stack:
        current = stack.pop()
        for dep in dependents.get(current, []):
            if dep not in visited:
                visited.add(dep)
                stack.append(dep)

    return sorted(visited)


def rank_files(workdir, task, test_output, max_files=5):
    """Graph-guided file ranking: combines lexical, AST symbol, and 1-hop dependency boost."""
    graph = build_repo_graph(workdir)
    raw_nodes = graph["_raw"]
    def _expand(terms):
        out = set(terms)
        for t in terms:
            for part in t.lower().split("_"):
                if len(part) > 2:
                    out.add(part)
        return out

    query = _expand(extract_identifiers(task + " " + test_output))

    scores = {}
    for rel, info in raw_nodes.items():
        filename_terms = _expand(extract_identifiers(info["stem"]))
        content_terms = _expand(extract_identifiers(info["source"]))
        symbol_terms = _expand(set(info["symbols"]))

        scores[rel] = (
            len(query & filename_terms) * 5
            + len(query & symbol_terms) * 4
            + len(query & content_terms)
        )

    # 2-way 1-hop dependency boost: propagate score along both imports and dependents.
    boost = {rel: 0 for rel in raw_nodes}
    for edge in graph["edges"]:
        src, tgt = edge["source"], edge["target"]
        if scores.get(src, 0) > 0:
            boost[tgt] += max(1, scores[src] // 2)
        if scores.get(tgt, 0) > 0:
            boost[src] += max(1, scores[tgt] // 2)

    ranked = []
    for rel, info in raw_nodes.items():
        total_score = scores[rel] + boost[rel]
        ranked.append({
            "path": rel,
            "source": info["source"],
            "score": total_score,
            "direct_score": scores[rel],
            "graph_boost": boost[rel],
            "symbols": info["symbols"],
        })

    ranked.sort(key=lambda item: (-item["score"], item["path"]))
    selected = [item for item in ranked if item["score"] > 0][:max_files]
    if not selected:
        selected = ranked[:min(3, max_files)]

    return selected


def count_source_files(workdir):
    """Count all eligible Python source files in the repository."""
    graph = build_repo_graph(workdir)
    return len(graph["nodes"])