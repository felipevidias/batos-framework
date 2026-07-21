"""CLI for post-hoc analysis of a completed BA-TOS run."""

import argparse

from batos.analysis.run_analysis import analyze_run_manifest


def build_parser() -> argparse.ArgumentParser:
    """Create the run-analysis parser."""
    parser = argparse.ArgumentParser(
        description="Analyze confidence and structural errors from a run manifest."
    )
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--out-dir", default=None)
    parser.add_argument("--min-gt-area", type=int, default=1_000)
    parser.add_argument("--keep-gt-border", action="store_true")
    return parser


def main() -> None:
    """Run post-hoc analysis."""
    args = build_parser().parse_args()
    analyze_run_manifest(
        manifest_path=args.manifest,
        output_dir=args.out_dir,
        minimum_gt_area=args.min_gt_area,
        ignore_gt_border=not args.keep_gt_border,
    )
