from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

REQUIRED_FILES = (
    "README.md",
    "CHANGELOG.md",
    "pyproject.toml",
    ".github/workflows/ci.yml",
    "docs/architecture.md",
    "docs/data_layout.md",
    "docs/reproducibility.md",
    "docs/windows_setup.md",
    "docs/experiment_checklist.md",
    "manifests/crops_12.template.csv",
)


def run(command: list[str]) -> None:
    print("+", " ".join(command))
    subprocess.run(command, check=True)


def main() -> None:
    missing = [path for path in REQUIRED_FILES if not Path(path).is_file()]
    if missing:
        raise SystemExit("Missing required files: " + ", ".join(missing))

    pyproject = Path("pyproject.toml").read_text(encoding="utf-8")
    match = re.search(r'(?m)^version\s*=\s*"([^"]+)"', pyproject)
    if not match:
        raise SystemExit("Project version not found in pyproject.toml")

    version = match.group(1)
    if version != "0.1.0":
        raise SystemExit(f"Expected version 0.1.0, found {version}")

    run([sys.executable, "-m", "compileall", "-q", "src"])
    run(["ruff", "check", "."])
    run(["pytest", "-q"])
    run(
        [
            sys.executable,
            "scripts/check_manifest.py",
            "manifests/crops_12.template.csv",
            "--expected-rows",
            "12",
        ]
    )

    print("Release validation passed for v0.1.0")


if __name__ == "__main__":
    main()
