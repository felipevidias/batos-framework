#!/usr/bin/env python3
"""Install the BA-TOS-LS/AUTO batch into an existing batos-framework checkout."""

from pathlib import Path
import shutil
import subprocess
import sys


ROOT = Path.cwd()


def require(path: str) -> Path:
    candidate = ROOT / path

    if not candidate.exists():
        raise SystemExit(
            f"Expected project file not found: {candidate}\n"
            "Run this installer from ~/Developer/batos-framework."
        )

    return candidate


def run(*command: str) -> None:
    print()
    print("RUN:", " ".join(command))
    subprocess.run(command, cwd=ROOT, check=True)


def patch_project_scripts() -> None:
    path = require("pyproject.toml")
    lines = path.read_text(encoding="utf-8").splitlines()

    entries = {
        "batos-local-split": "batos.cli.local_split:main",
        "batos-local-split-auto": "batos.cli.local_split_auto:main",
        "batos-split-disconnected": "batos.cli.split_disconnected:main",
        "batos-segment": "batos.cli.segment:main",
        "batos-benchmark-manifest": "batos.cli.benchmark_manifest:main",
    }

    existing_text = "\n".join(lines)
    missing = {
        name: target
        for name, target in entries.items()
        if f'{name} = "{target}"' not in existing_text
    }

    if missing:
        try:
            start = lines.index("[project.scripts]") + 1
        except ValueError as error:
            raise SystemExit(
                "pyproject.toml does not contain [project.scripts]."
            ) from error

        end = len(lines)

        for index in range(start, len(lines)):
            if lines[index].startswith("["):
                end = index
                break

        insertion = [
            f'{name} = "{target}"'
            for name, target in missing.items()
        ]

        lines[end:end] = insertion

    text = "\n".join(lines) + "\n"

    if "[tool.ruff]" in text and "extend-exclude" not in text:
        text = text.replace(
            "[tool.ruff]\n",
            '[tool.ruff]\nextend-exclude = ["legacy", "references/legacy"]\n',
            1,
        )

    path.write_text(text, encoding="utf-8")


def patch_postprocessing_exports() -> None:
    path = require("src/batos/postprocessing/__init__.py")

    path.write_text(
        '''from batos.postprocessing.disconnected import (
    DisconnectedSplitResult,
    DisconnectedSplitStatistics,
    split_disconnected_labels,
)
from batos.postprocessing.local_split import (
    AutoLocalSplitConfig,
    AutoLocalSplitResult,
    AutoSplitParameters,
    LocalSplitConfig,
    LocalSplitResult,
    LocalSplitStatistics,
    estimate_auto_split_parameters,
    split_large_labels,
    split_large_labels_auto,
)
from batos.postprocessing.size_filter import (
    SizeFilterResult,
    filter_labels_by_size,
    relabel_sequential,
)

__all__ = [
    "AutoLocalSplitConfig",
    "AutoLocalSplitResult",
    "AutoSplitParameters",
    "DisconnectedSplitResult",
    "DisconnectedSplitStatistics",
    "LocalSplitConfig",
    "LocalSplitResult",
    "LocalSplitStatistics",
    "SizeFilterResult",
    "estimate_auto_split_parameters",
    "filter_labels_by_size",
    "relabel_sequential",
    "split_disconnected_labels",
    "split_large_labels",
    "split_large_labels_auto",
]
''',
        encoding="utf-8",
    )


def preserve_legacy_material() -> None:
    recovery = (
        Path.home()
        / "Developer"
        / "batos-recovery"
        / "CodeReport_LysandreMacke"
    )

    if not recovery.exists():
        print()
        print("Legacy recovery checkout not found; skipping archival copy.")
        return

    source_scripts = (
        recovery
        / "code"
        / "segmentation"
        / "batos"
        / "paper_scripts"
    )

    destination_scripts = ROOT / "legacy" / "paper_scripts"

    if source_scripts.exists():
        destination_scripts.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(
            source_scripts,
            destination_scripts,
            dirs_exist_ok=True,
        )

    summaries = {
        (
            "results_batos/paper_tables/"
            "batos_local_split_large_labels/"
            "local_split_multi_iou_summary.csv"
        ): "batos_ls_summary.csv",
        (
            "results_batos/paper_tables/"
            "batos_local_split_auto/"
            "local_split_auto_summary.csv"
        ): "batos_ls_auto_summary.csv",
        (
            "results_batos/paper_tables/"
            "batos_local_split_auto/"
            "local_split_auto_by_threshold.csv"
        ): "batos_ls_auto_by_threshold.csv",
    }

    destination_summaries = ROOT / "references" / "legacy" / "paper"
    destination_summaries.mkdir(parents=True, exist_ok=True)

    for relative_source, destination_name in summaries.items():
        source = recovery / relative_source

        if source.exists():
            shutil.copy2(
                source,
                destination_summaries / destination_name,
            )

    readme = ROOT / "legacy" / "README.md"
    readme.parent.mkdir(parents=True, exist_ok=True)
    readme.write_text(
        """# Historical BA-TOS scripts

This directory preserves the recovered paper scripts for provenance only.
Production code lives under `src/batos`. The historical scripts contain
machine-specific paths and must not be imported by the framework.
""",
        encoding="utf-8",
    )


def update_gitignore() -> None:
    path = ROOT / ".gitignore"
    existing = (
        path.read_text(encoding="utf-8").splitlines()
        if path.exists()
        else []
    )

    for entry in ("runs/", ".DS_Store"):
        if entry not in existing:
            existing.append(entry)

    path.write_text("\n".join(existing) + "\n", encoding="utf-8")


def main() -> None:
    require("src/batos/evaluation/instances.py")
    require("src/batos/segmentation/distance_watershed.py")
    require("src/batos/markers/refinement.py")

    patch_project_scripts()
    patch_postprocessing_exports()
    preserve_legacy_material()
    update_gitignore()

    run(sys.executable, "-m", "pip", "install", "-e", ".[dev]")
    run("ruff", "check", ".", "--fix")
    run("ruff", "check", ".")
    run("pytest", "-q")

    print()
    print("BA-TOS-LS/AUTO batch installed successfully.")
    print()
    print("Next checks:")
    print("  batos-local-split-auto --help")
    print("  batos-segment --config configs/synthetic_legacy.yaml")
    print()
    print("After the synthetic workflow succeeds:")
    print("  git add .")
    print('  git commit -m "Add BA-TOS-LS, LS-AUTO and full workflow"')
    print("  git push -u origin feat/ls-auto-full-pipeline")


if __name__ == "__main__":
    main()
