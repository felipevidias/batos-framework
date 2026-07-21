"""CLI for comparing Macke, BA-TOS and other methods."""

import argparse

from batos.analysis.method_comparison import run_method_comparison
from batos.analysis.structural_errors import StructuralErrorConfig
from batos.cli.evaluate import parse_thresholds


def build_parser() -> argparse.ArgumentParser:
    """Create the method-comparison parser."""
    parser = argparse.ArgumentParser(
        description="Compare multiple 3D instance segmentation methods."
    )
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--thresholds", type=parse_thresholds, default=(0.25, 0.50, 0.75))
    parser.add_argument("--min-gt-area", type=int, default=1_000)
    parser.add_argument("--keep-gt-border", action="store_true")
    parser.add_argument("--reference-method", default="Macke")
    parser.add_argument("--min-gt-fraction", type=float, default=0.10)
    parser.add_argument("--min-pred-fraction", type=float, default=0.10)
    return parser


def main() -> None:
    """Run multi-method comparison."""
    args = build_parser().parse_args()
    run_method_comparison(
        manifest_path=args.manifest,
        output_dir=args.out_dir,
        thresholds=args.thresholds,
        minimum_gt_area=args.min_gt_area,
        ignore_gt_border=not args.keep_gt_border,
        reference_method=args.reference_method,
        structural_config=StructuralErrorConfig(
            minimum_gt_area=args.min_gt_area,
            ignore_gt_border=not args.keep_gt_border,
            minimum_gt_fraction=args.min_gt_fraction,
            minimum_prediction_fraction=args.min_pred_fraction,
        ),
    )
