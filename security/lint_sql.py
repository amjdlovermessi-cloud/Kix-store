"""Cheap static checks for SQL files (no database needed)."""
import re
import sys
from pathlib import Path

bad = 0
for path in sorted(Path(sys.argv[1] if len(sys.argv) > 1 else ".").rglob("*.sql")):
    text = path.read_text(encoding="utf-8")
    code = re.sub(r"--[^\n]*", "", text)
    code = re.sub(r"/\*.*?\*/", "", code, flags=re.S)
    problems = []
    no_literals = re.sub(r"'(?:[^']|'')*'", lambda m: " " * len(m.group(0)), code)
    for match in re.finditer(r"(?<![\w$])\$(?![\w$])", no_literals):
        line = code.count("\n", 0, match.start()) + 1
        problems.append(f'line {line}: lone "$" (probably meant "$$")')
    delimiter_count = len(re.findall(r"\$\$", code))
    if delimiter_count % 2:
        problems.append(f"unbalanced $$ delimiters ({delimiter_count})")
    if len(re.findall(r"(?im)^\s*begin\s*;", code)) != len(re.findall(r"(?im)^\s*(commit|rollback)\s*;", code)):
        problems.append("begin; without matching commit;/rollback;")
    stripped = re.sub(r"\$\$.*?\$\$", "", code, flags=re.S)
    stripped = re.sub(r"'(?:[^']|'')*'", "''", stripped)
    if stripped.count("(") != stripped.count(")"):
        problems.append(f"unbalanced parentheses ({stripped.count('(')} vs {stripped.count(')')})")
    for problem in problems:
        print(f"SQL LINT FAIL {path}: {problem}")
    bad += len(problems)
print("SQL lint:", "FAILED" if bad else "OK")
sys.exit(1 if bad else 0)
