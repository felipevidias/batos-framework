"""CLI for instance-level BA-TOS evaluation."""

import argparse

from batos.evaluation.instances import (
    InstanceEvaluationConfig,
)
from batos.evaluation.pipeline import (
    run_instance_evaluation,
)


def parse_thresholds(value: str) -> tuple[float, ...]:
    """Parse a comma-separated list of IoU thresholds."""
    try:
        thresholds = tuple(
            float(item.strip())
            for item in value.split(",")
            if item.strip()
        )
    except ValueError as error:
        raise argparse.ArgumentTypeError(
            "Thresholds must be comma-separated numbers"
        ) from error

    if not thresholds:
        raise argparse.ArgumentTypeError(
            "At least one threshold is required"
        )

    if any(
        threshold < 0.0 or threshold > 1.0
        for threshold in thresholds
    ):
        raise argparse.ArgumentTypeError(
            "Thresholds must be between zero and one"
        )

    return thresholds


def build_parser() -> argparse.ArgumentParser:
    """Create the evaluation argument parser."""
    parser = argparse.ArgumentParser(
        description=(
            "Evaluate 3D instance labels using IoU and "
            "Hungarian one-to-one matching."
        )
    )

    parser.add_argument(
        "--gt",
        required=True,
    )

    parser.add_argument(
        "--pred",
        required=True,
    )

    parser.add_argument(
        "--out-dir",
        required=True,
    )

    parser.add_argument(
        "--min-gt-area",
        type=int,
        default=1_000,
    )

    parser.add_argument(
        "--ignore-gt-border",
        action="store_true",
    )

    parser.add_argument(
        "--thresholds",
        type=parse_thresholds,
        default=(0.25, 0.50),
    )

    parser.add_argument(
        "--name",
        default="method",
    )

    return parser


def main() -> None:
    """Run instance-level evaluation."""
    args = build_parser().parse_args()

    config = InstanceEvaluationConfig(
        minimum_gt_area=args.min_gt_area,
        ignore_gt_border=args.ignore_gt_border,
        thresholds=args.thresholds,
    )

    run_instance_evaluation(
        ground_truth_path=args.gt,
        prediction_path=args.pred,
        output_dir=args.out_dir,
        method_name=args.name,
        config=config,
        verbose=True,
    )


if __name__ == "__main__":
    main()
