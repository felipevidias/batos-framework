"""Finalize installation of the BA-TOS research tooling batch."""

from pathlib import Path
import subprocess
import sys


SCRIPT_ENTRIES = {
    "batos-preset": "batos.cli.preset:main",
    "batos-ablation": "batos.cli.ablation:main",
    "batos-sensitivity": "batos.cli.sensitivity:main",
    "batos-structural-errors": "batos.cli.structural_errors:main",
    "batos-confidence": "batos.cli.confidence:main",
    "batos-compare-methods": "batos.cli.compare_methods:main",
    "batos-analyze-run": "batos.cli.analyze_run:main",
    "batos-profile-workflow": "batos.cli.profile_workflow:main",
}


def update_pyproject(path: Path) -> None:
    """Add missing console-script entries without removing existing ones."""
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()

    try:
        start = lines.index("[project.scripts]")
    except ValueError:
        lines.extend(["", "[project.scripts]"])
        start = len(lines) - 1

    end = len(lines)
    for index in range(start + 1, len(lines)):
        if lines[index].startswith("["):
            end = index
            break

    existing_names = {
        line.split("=", 1)[0].strip()
        for line in lines[start + 1 : end]
        if "=" in line and not line.lstrip().startswith("#")
    }

    additions = [
        f'{name} = "{target}"'
        for name, target in SCRIPT_ENTRIES.items()
        if name not in existing_names
    ]

    lines[end:end] = additions
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def run(*command: str) -> None:
    """Run one validation command and stop on failure."""
    print("+", " ".join(command))
    subprocess.run(command, check=True)


def main() -> None:
    """Update packaging metadata and run the complete validation suite."""
    root = Path.cwd()
    pyproject = root / "pyproject.toml"

    if not pyproject.is_file():
        raise SystemExit(
            "Run this installer from the batos-framework repository root."
        )

    update_pyproject(pyproject)

    gitignore = root / ".gitignore"
    existing = gitignore.read_text(encoding="utf-8") if gitignore.exists() else ""
    required = ["runs/", ".pytest_cache/", ".ruff_cache/", "__pycache__/", "*.py[cod]"]
    lines = existing.splitlines()
    for pattern in required:
        if pattern not in lines:
            lines.append(pattern)
    gitignore.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")

    run(sys.executable, "-m", "pip", "install", "-e", ".[dev]")
    run("ruff", "check", ".", "--fix")
    run("ruff", "check", ".")
    run(sys.executable, "-m", "compileall", "-q", "src")
    run("pytest", "-q")

    print()
    print("BA-TOS research tooling installed and validated.")
    print("Next: batos-preset list")


if __name__ == "__main__":
    main()
