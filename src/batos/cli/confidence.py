"""CLI for explainable per-instance confidence estimation."""

import argparse

from batos.analysis.confidence import ConfidenceConfig, run_confidence_analysis


def build_parser() -> argparse.ArgumentParser:
    """Create the confidence parser."""
    parser = argparse.ArgumentParser(
        description="Estimate explainable confidence for 3D instances."
    )
    parser.add_argument("--labels", required=True)
    parser.add_argument("--image", default=None)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--prefix", default="confidence")
    parser.add_argument("--shell-radius", type=int, default=2)
    parser.add_argument("--high-threshold", type=float, default=0.75)
    parser.add_argument("--medium-threshold", type=float, default=0.50)
    return parser


def main() -> None:
    """Run confidence estimation."""
    args = build_parser().parse_args()
    run_confidence_analysis(
        labels_path=args.labels,
        image_path=args.image,
        output_dir=args.out_dir,
        prefix=args.prefix,
        config=ConfidenceConfig(
            shell_radius=args.shell_radius,
            high_threshold=args.high_threshold,
            medium_threshold=args.medium_threshold,
        ),
    )
