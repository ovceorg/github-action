# /// script
# dependencies = [
#   "tomlkit",
# ]
# ///
import shutil
import sys
from pathlib import Path
import tomlkit


def main() -> None:
    if len(sys.argv) != 3:
        print("Usage: python sync_toml.py <central_repo_dir> <target_repo_dir>")
        sys.exit(1)

    central_dir = Path(sys.argv[1])
    target_dir = Path(sys.argv[2])

    central_toml_path = central_dir / "constraints.toml"
    central_py_ver_path = central_dir / ".python-version"
    target_toml_path = target_dir / "pyproject.toml"
    target_py_ver_path = target_dir / ".python-version"

    if not target_toml_path.exists():
        print(f"Skipping: {target_toml_path} not found.")
        sys.exit(0)

    # 1. Sync .python-version
    if central_py_ver_path.exists():
        shutil.copyfile(central_py_ver_path, target_py_ver_path)

    # 2. Load central constraints
    central_doc = tomlkit.parse(central_toml_path.read_text(encoding="utf-8"))
    constraints = (
        central_doc.get("tool", {})
        .get("uv", {})
        .get("constraint-dependencies", [])
    )

    # 3. Parse target pyproject.toml while preserving comments & formatting
    target_doc = tomlkit.parse(target_toml_path.read_text(encoding="utf-8"))

    if "tool" not in target_doc:
        target_doc.add("tool", tomlkit.table())
    if "uv" not in target_doc["tool"]:
        target_doc["tool"].add("uv", tomlkit.table())

    # Format as a clean multi-line array
    toml_array = tomlkit.array()
    toml_array.multiline(True)
    for item in constraints:
        toml_array.append(item)

    target_doc["tool"]["uv"]["constraint-dependencies"] = toml_array

    target_toml_path.write_text(tomlkit.dumps(target_doc), encoding="utf-8")
    print(f"Updated {target_toml_path} and {target_py_ver_path}")


if __name__ == "__main__":
    main()
