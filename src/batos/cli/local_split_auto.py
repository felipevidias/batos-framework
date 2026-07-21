"""CLI for BA-TOS-LS-AUTO."""

import argparse
from dataclasses import replace

from batos.postprocessing.local_split import AutoLocalSplitConfig
from batos.postprocessing.local_split_pipeline import run_auto_local_split


def build_parser() -> argparse.ArgumentParser:
    """Create the automatic local-split parser."""
    parser = argparse.ArgumentParser(
        description=(
            "Estimate grain scale from a prediction and apply "
            "BA-TOS-LS-AUTO."
        )
    )

    parser.add_argument("labels")
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--prefix", default="batos")
    parser.add_argument(
        "--preset",
        choices=("paper", "tile"),
        default="paper",
    )

    parser.add_argument("--merge-factor", type=float, default=None)
    parser.add_argument("--minimum-part-factor", type=float, default=None)
    parser.add_argument("--peak-distance-factor", type=float, default=None)
    parser.add_argument("--peak-threshold-factor", type=float, default=None)
    parser.add_argument("--minimum-peak-distance", type=int, default=None)
    parser.add_argument("--minimum-peak-threshold", type=float, default=None)
    parser.add_argument("--max-peaks-cap", type=int, default=None)
    parser.add_argument("--expected-parts-extra", type=int, default=None)
    parser.add_argument(
        "--overflow-policy",
        choices=("skip", "topk"),
        default=None,
    )

    return parser


def _configuration_from_args(
    args: argparse.Namespace,
) -> AutoLocalSplitConfig:
    config = (
        AutoLocalSplitConfig.paper()
        if args.preset == "paper"
        else AutoLocalSplitConfig.tile()
    )

    overrides = {
        "merge_volume_factor": args.merge_factor,
        "minimum_part_factor": args.minimum_part_factor,
        "peak_distance_factor": args.peak_distance_factor,
        "peak_threshold_factor": args.peak_threshold_factor,
        "minimum_peak_distance": args.minimum_peak_distance,
        "minimum_peak_threshold": args.minimum_peak_threshold,
        "max_peaks_global_cap": args.max_peaks_cap,
        "expected_parts_extra": args.expected_parts_extra,
        "overflow_policy": args.overflow_policy,
    }

    return replace(
        config,
        **{
            key: value
            for key, value in overrides.items()
            if value is not None
        },
    )


def main() -> None:
    """Run BA-TOS-LS-AUTO."""
    args = build_parser().parse_args()
    config = _configuration_from_args(args)

    run_auto_local_split(
        labels_path=args.labels,
        output_dir=args.out_dir,
        prefix=args.prefix,
        config=config,
        verbose=True,
    )


if __name__ == "__main__":
    main()
