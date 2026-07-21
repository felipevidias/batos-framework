"""CLI for manifest-based BA-TOS benchmarks."""

import argparse

from batos.benchmark import run_manifest_benchmark
from batos.cli.evaluate import parse_thresholds
from batos.postprocessing.local_split import (
    AutoLocalSplitConfig,
    LocalSplitConfig,
)


def build_parser() -> argparse.ArgumentParser:
    """Create the manifest benchmark parser."""
    parser = argparse.ArgumentParser(
        description=(
            "Run BA-TOS-LS, BA-TOS-LS-AUTO or disconnected-label "
            "postprocessing over a CSV manifest."
        )
    )

    parser.add_argument("--manifest", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument(
        "--mode",
        choices=("manual", "auto", "disconnected"),
        required=True,
    )
    parser.add_argument("--method-filter", default="BA-TOS")
    parser.add_argument(
        "--thresholds",
        type=parse_thresholds,
        default=(0.25, 0.50, 0.75),
    )
    parser.add_argument("--min-gt-area", type=int, default=1_000)
    parser.add_argument("--keep-gt-border", action="store_true")

    parser.add_argument("--preset", choices=("paper", "tile"), default="paper")

    parser.add_argument("--merge-min-volume", type=int, default=20_000)
    parser.add_argument("--min-split-part-size", type=int, default=3_000)
    parser.add_argument("--peak-min-distance", type=int, default=12)
    parser.add_argument("--peak-threshold", type=float, default=6.0)
    parser.add_argument("--max-peaks", type=int, default=4)

    parser.add_argument("--min-component-size", type=int, default=500)
    parser.add_argument("--connectivity", type=int, default=1)

    return parser


def main() -> None:
    """Run a manifest benchmark."""
    args = build_parser().parse_args()

    manual_config = LocalSplitConfig(
        merge_min_volume=args.merge_min_volume,
        min_split_part_size=args.min_split_part_size,
        peak_min_distance=args.peak_min_distance,
        peak_threshold=args.peak_threshold,
        max_peaks=args.max_peaks,
        connectivity=args.connectivity,
    )

    auto_config = (
        AutoLocalSplitConfig.paper()
        if args.preset == "paper"
        else AutoLocalSplitConfig.tile()
    )

    run_manifest_benchmark(
        manifest_path=args.manifest,
        output_dir=args.out_dir,
        mode=args.mode,
        thresholds=args.thresholds,
        minimum_gt_area=args.min_gt_area,
        ignore_gt_border=not args.keep_gt_border,
        method_filter=(
            args.method_filter
            if args.method_filter
            else None
        ),
        manual_config=manual_config,
        auto_config=auto_config,
        disconnected_minimum_size=args.min_component_size,
        disconnected_connectivity=args.connectivity,
        verbose=True,
    )


if __name__ == "__main__":
    main()
