"""Post-hoc analysis of a completed BA-TOS run manifest."""

import json
from pathlib import Path
from typing import Any

from batos.analysis.confidence import run_confidence_analysis
from batos.analysis.structural_errors import (
    StructuralErrorConfig,
    run_structural_error_analysis,
)


def analyze_run_manifest(
    manifest_path: str | Path,
    output_dir: str | Path | None = None,
    minimum_gt_area: int = 1_000,
    ignore_gt_border: bool = True,
    verbose: bool = True,
) -> Path:
    """Run confidence and structural diagnostics from a workflow manifest."""
    manifest_path = Path(manifest_path)

    if not manifest_path.is_file():
        raise FileNotFoundError(f"Run manifest not found: {manifest_path}")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    if not isinstance(manifest, dict):
        raise ValueError("Run manifest must contain a JSON object")

    final_labels = manifest.get("final_labels_path")
    input_section = manifest.get("input", {})

    if not final_labels:
        raise ValueError("Run manifest does not contain final_labels_path")

    if not isinstance(input_section, dict):
        input_section = {}

    image = input_section.get("image")
    ground_truth = input_section.get("ground_truth")
    root = Path(output_dir or manifest_path.parent / "09_analysis")
    root.mkdir(parents=True, exist_ok=True)

    confidence_dir = root / "confidence"
    confidence_result = run_confidence_analysis(
        labels_path=str(final_labels),
        image_path=str(image) if image else None,
        output_dir=confidence_dir,
        prefix="instance_confidence",
        verbose=verbose,
    )

    structural_summary: dict[str, Any] | None = None

    if ground_truth:
        structural_result = run_structural_error_analysis(
            ground_truth_path=str(ground_truth),
            prediction_path=str(final_labels),
            output_dir=root / "structural",
            prefix="structural",
            config=StructuralErrorConfig(
                minimum_gt_area=minimum_gt_area,
                ignore_gt_border=ignore_gt_border,
            ),
            verbose=verbose,
        )
        structural_summary = structural_result.summary

    analysis_manifest = root / "analysis_manifest.json"
    analysis_manifest.write_text(
        json.dumps(
            {
                "source_manifest": str(manifest_path),
                "final_labels": str(final_labels),
                "image": str(image) if image else None,
                "ground_truth": str(ground_truth) if ground_truth else None,
                "confidence_summary": confidence_result.summary,
                "structural_summary": structural_summary,
            },
            indent=2,
            sort_keys=True,
        ),
        encoding="utf-8",
    )

    if verbose:
        print(f"[analyze-run] manifest = {analysis_manifest}")

    return analysis_manifest
