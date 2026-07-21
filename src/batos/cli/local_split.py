"""CLI for manually configured BA-TOS local splitting."""

import argparse

from batos.postprocessing.local_split import LocalSplitConfig
from batos.postprocessing.local_split_pipeline import run_local_split


def build_parser() -> argparse.ArgumentParser:
    """Create the local-split parser."""
    parser = argparse.ArgumentParser(
        description=(
            "Split suspiciously large 3D instance labels using a "
            "local distance-transform watershed."
        )
    )

    parser.add_argument("labels")
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--prefix", default="batos")

    parser.add_argument("--merge-min-volume", type=int, default=20_000)
    parser.add_argument("--min-split-part-size", type=int, default=3_000)
    parser.add_argument("--peak-min-distance", type=int, default=12)
    parser.add_argument("--peak-threshold", type=float, default=6.0)
    parser.add_argument("--max-peaks", type=int, default=4)
    parser.add_argument("--bbox-margin", type=int, default=2)
    parser.add_argument("--connectivity", type=int, default=1)
    parser.add_argument(
        "--overflow-policy",
        choices=("skip", "topk"),
        default="skip",
    )

    return parser


def main() -> None:
    """Run manually configured BA-TOS-LS."""
    args = build_parser().parse_args()

    config = LocalSplitConfig(
        merge_min_volume=args.merge_min_volume,
        min_split_part_size=args.min_split_part_size,
        peak_min_distance=args.peak_min_distance,
        peak_threshold=args.peak_threshold,
        max_peaks=args.max_peaks,
        bbox_margin=args.bbox_margin,
        connectivity=args.connectivity,
        overflow_policy=args.overflow_policy,
    )

    run_local_split(
        labels_path=args.labels,
        output_dir=args.out_dir,
        prefix=args.prefix,
        config=config,
        verbose=True,
    )


if __name__ == "__main__":
    main()
