"""build_notebook.py: merge the team's .py files into one notebook, ordered by member."""
import json
import re
from pathlib import Path

ORDER = [
    ("Member 1: Normal-form analysis and decision engine",
     ["normal_form.py", "decision.py", "run_member1.py"]),
    ("Member 2: Extensive form, beliefs and learning",
     ["extensive_form.py", "beliefs.py", "learning.py"]),
    ("Member 3: Agents, environment and simulation",
     ["agents.py", "env.py", "run_simulation.py"]),
    ("Member 4: Analysis, evaluation and report",
     ["analysis.py"]),
]
OUT = "Game_Theory_Project.ipynb"

stems = {Path(f).stem for _, files in ORDER for f in files}
mod = "|".join(sorted(stems))
FROM = re.compile(rf"^(\s*)from\s+({mod})\s+import\s+(.*)$")
IMPORT = re.compile(rf"^(\s*)import\s+({mod})(\s+as\s+\w+)?\s*$")


def clean(text, name):
    """Remove imports between our own files (everything is in one notebook now)."""
    out, skipping = [], False
    for line in text.splitlines():
        if skipping:                       # continuation of "from x import (a,\n b)"
            skipping = ")" not in line
            continue
        m = FROM.match(line)
        if m:
            skipping = "(" in m.group(3) and ")" not in m.group(3)
            out.append(f"{m.group(1)}pass  # local import removed (same notebook)")
            continue
        if IMPORT.match(line):
            print(f"WARNING {name}: '{line.strip()}' needs manual fixing")
        if re.match(r'^\s*matplotlib\.use\(', line):
            continue                       # keep inline plots working
        out.append(line)
    return "\n".join(out).rstrip() + "\n"


def code(src):
    return {"cell_type": "code", "metadata": {}, "execution_count": None,
            "outputs": [], "source": src.splitlines(keepends=True)}


def md(src):
    return {"cell_type": "markdown", "metadata": {}, "source": src.splitlines(keepends=True)}


cells = [md("# Smart Traffic Control: Game Theory Applications in Intelligent Systems\n\n"
            "All project code in one notebook, ordered by team member. "
            "Run from the repository root with **Kernel > Restart & Run All**."),
         code("%pip install -q numpy pandas matplotlib nashpy\n%matplotlib inline")]

found = set()
for title, files in ORDER:
    cells.append(md(f"---\n# {title}"))
    for name in files:
        path = Path(name)
        if not path.exists():
            print(f"MISSING  {name} (skipped)")
            continue
        found.add(name)
        text = path.read_text(encoding="utf-8-sig")
        cells.append(md(f"## `{name}`"))
        cells.append(code(clean(text, name)))
        for png in dict.fromkeys(re.findall(r"[\"']([^\"']+\.png)[\"']", text)):
            cells.append(code("import os\nfrom IPython.display import Image, display\n"
                              f"if os.path.exists('{png}'):\n    display(Image('{png}'))\n"))

extra = sorted(p.name for p in Path(".").glob("*.py") if p.name not in found
               and p.name != Path(__file__).name)
for name in extra:
    print(f"NOT INCLUDED  {name} (not in ORDER; add it to the list if needed)")

nb = {"cells": cells, "nbformat": 4, "nbformat_minor": 4,
      "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python",
                                  "name": "python3"},
                   "language_info": {"name": "python"}}}
Path(OUT).write_text(json.dumps(nb, indent=1), encoding="utf-8")
print(f"Wrote {OUT}: {len(cells)} cells, {len(found)} files merged")
