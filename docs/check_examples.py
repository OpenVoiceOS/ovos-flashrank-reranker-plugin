"""Compare the documentation tables and Python blocks with the source.

Standard library only. It reads the source as an AST and never imports it.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
MODULE = ast.parse((ROOT / "ovos_flashrank_solver" / "__init__.py").read_text())
PROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
CLASSES = {n.name: n for n in MODULE.body if isinstance(n, ast.ClassDef)}
errors = []


def methods(name):
    return {f.name: f for f in CLASSES[name].body if isinstance(f, ast.FunctionDef)}


def signature(func):
    args = [a.arg for a in func.args.args[1:]]
    defaults = [ast.unparse(d) for d in func.args.defaults]
    first = len(args) - len(defaults)
    shown = [a if i < first else f"{a}={defaults[i - first]}" for i, a in enumerate(args)]
    return f"{func.name}({', '.join(shown)})"


def source_defaults():
    found = {}
    for node in ast.walk(MODULE):
        if isinstance(node, ast.BoolOp) and isinstance(node.values[-1], ast.Dict):
            for key, value in ast.literal_eval(node.values[-1]).items():
                found.setdefault(key, set()).add(json.dumps(value))
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr == "get" and ast.unparse(node.func.value) == "self.config"
                and len(node.args) == 2):
            found.setdefault(node.args[0].value, set()).add(json.dumps(node.args[1].value))
    return found


def tables(path):
    """Yield (header cells, rows) for each markdown table outside code blocks."""
    text = re.sub(r"^```.*?^```", "", path.read_text(), flags=re.S | re.M)
    for block in re.findall(r"(?:^\|.*\|$\n?)+", text, flags=re.M):
        rows = [[c.strip() for c in line.strip("|").split("|")] for line in block.splitlines()]
        yield rows[0], rows[2:]


def plain(cell):
    return cell.strip("`")


def shown(value):
    """A documented default as JSON: `null` and `3` are literals, words are strings."""
    try:
        return json.dumps(json.loads(value))
    except ValueError:
        return json.dumps(value)


defaults = source_defaults()
entry_points = {(group, name, target.split(":")[1])
                for group, entries in PROJECT["entry-points"].items()
                for name, target in entries.items()}
real_methods = {(cls, signature(f)) for cls in CLASSES for n, f in methods(cls).items()
                if n != "__init__"}
strategies = {c.value for node in ast.walk(MODULE) if isinstance(node, ast.Compare)
              and ast.unparse(node.left) == "strategy" for c in node.comparators}
compared = {"keys": 0, "entry points": 0, "methods": 0, "strategies": 0, "imports": 0}

for page in PAGES:
    name = page.relative_to(ROOT)
    for header, rows in tables(page):
        if header[0] == "Key":
            for row in rows:
                key, value = plain(row[0]), shown(plain(row[1]))
                compared["keys"] += 1
                if defaults.get(key) != {value}:
                    errors.append(f"{name}: key {key} default {value}, source {defaults.get(key)}")
            if "Used by" in header and {plain(r[0]) for r in rows} != set(defaults):
                errors.append(f"{name}: key list differs from source {sorted(defaults)}")
        elif header[0] == "Group":
            documented = {tuple(plain(c) for c in row) for row in rows}
            compared["entry points"] += len(documented)
            if documented != entry_points:
                errors.append(f"{name}: entry points differ: {documented ^ entry_points}")
        elif header == ["Class", "Method"]:
            documented = {(plain(r[0]), plain(r[1])) for r in rows}
            compared["methods"] += len(documented)
            if documented != real_methods:
                errors.append(f"{name}: methods differ: {documented ^ real_methods}")
        elif header[0] == "`strategy`":
            documented = {plain(r[0]) for r in rows if r[0].startswith("`")}
            compared["strategies"] += len(documented)
            if documented != strategies:
                errors.append(f"{name}: strategies {documented}, source {strategies}")
    for block in re.findall(r"^```python\n(.*?)^```", page.read_text(), flags=re.S | re.M):
        for node in ast.walk(ast.parse(block)):
            if isinstance(node, ast.ImportFrom) and node.module == "ovos_flashrank_solver":
                for alias in node.names:
                    compared["imports"] += 1
                    if alias.name not in CLASSES:
                        errors.append(f"{name}: no class {alias.name}")

for kind, count in compared.items():
    print(f"compared {kind}: {count}")
    if not count:
        errors.append(f"no {kind} found to compare")
print("not compared: the pipeline keys and log lines (another repository), "
      "the FlashRank model names (another package), the output comments (they need a model)")
for error in errors:
    print(error)
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
