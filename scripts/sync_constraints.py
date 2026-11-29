# /// script
# dependencies = [
#   "tomlkit",
# ]
# ///
#!/usr/bin/env python3
"""Usage: sync_constraints.py CENTRAL_DIR PYPROJECT [--check]"""
import re
import sys
from pathlib import Path

central, pyproject = Path(sys.argv[1]), Path(sys.argv[2])
check = "--check" in sys.argv[3:]

# constraints block in pyproject.toml
lines = (l.split("#", 1)[0].strip() for l in (central / "constraints.txt").read_text().splitlines())
block = "constraint-dependencies = [\n" + "".join(f'    "{c}",\n' for c in lines if c) + "]\n"
text = pyproject.read_text()
pattern = re.compile(r"(# BEGIN constraints[^\n]*\n).*?(# END constraints)", re.S)
if not pattern.search(text):
    sys.exit("BEGIN/END constraints markers not found in pyproject.toml")
new_text = pattern.sub(lambda m: m.group(1) + block + m.group(2), text)

# .python-version next to pyproject.toml
py_file = pyproject.parent / ".python-version"
new_py = (central / "python-version").read_text().strip() + "\n"
old_py = py_file.read_text() if py_file.exists() else None

if check:
    sys.exit(0 if (new_text == text and new_py == old_py) else "constraints or python version out of date")

pyproject.write_text(new_text)
py_file.write_text(new_py)
