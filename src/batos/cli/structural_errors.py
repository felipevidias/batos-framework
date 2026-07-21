"""CLI for split, merge and complex-error analysis."""

import argparse

from batos.analysis.structural_errors import (
    StructuralErrorConfig,
    run_structural_error_analysis,
)


def build_parser() -> argparse.ArgumentParser:
    """Create the structural-error parser."""
    parser = argparse.ArgumentParser(
        description="Analyze split and merge errors in 3D instance labels."
    )
    parser.add_argument("--gt", required=True)
    parser.add_argument("--pred", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--prefix", default="structural")
    parser.add_argument("--min-gt-area", type=int, default=1)
    parser.add_argument("--ignore-gt-border", action="store_true")
    parser.add_argument("--min-intersection", type=int, default=1)
    parser.add_argument("--min-gt-fraction", type=float, default=0.10)
    parser.add_argument("--min-pred-fraction", type=float, default=0.10)
    return parser


def main() -> None:
    """Run structural-error analysis."""
    args = build_parser().parse_args()
    run_structural_error_analysis(
        ground_truth_path=args.gt,
        prediction_path=args.pred,
        output_dir=args.out_dir,
        prefix=args.prefix,
        config=StructuralErrorConfig(
            minimum_gt_area=args.min_gt_area,
            ignore_gt_border=args.ignore_gt_border,
            minimum_intersection_voxels=args.min_intersection,
            minimum_gt_fraction=args.min_gt_fraction,
            minimum_prediction_fraction=args.min_pred_fraction,
        ),
    )
