"""CLI for boundary-aware rejection of external dark regions."""

import argparse

from batos.markers.background import BackgroundRejectionConfig
from batos.markers.background_pipeline import run_background_rejection


def build_parser() -> argparse.ArgumentParser:
    """Create the command-line parser."""
    parser = argparse.ArgumentParser(
        description=(
            "Reject Tree-of-Shapes seeds associated with external "
            "dark regions connected to the volume boundary."
        )
    )

    parser.add_argument("original")
    parser.add_argument("--flattened", required=True)
    parser.add_argument("--seed", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--prefix", required=True)

    parser.add_argument("--dark-threshold", type=int, default=None)
    parser.add_argument("--dark-percentile", type=float, default=38.0)
    parser.add_argument("--otsu-offset", type=int, default=-12)
    parser.add_argument("--dark-threshold-max", type=int, default=135)
    parser.add_argument("--dark-connectivity", type=int, default=1)

    parser.add_argument("--seed-area-min", type=int, default=1)
    parser.add_argument("--seed-area-max", type=int, default=2_200)
    parser.add_argument(
        "--max-external-overlap",
        type=float,
        default=0.01,
    )
    parser.add_argument(
        "--min-internal-overlap",
        type=float,
        default=0.02,
    )
    parser.add_argument(
        "--internal-search-radius",
        type=int,
        default=3,
    )

    parser.add_argument("--center-radius", type=int, default=2)
    parser.add_argument("--ring-inner", type=int, default=4)
    parser.add_argument("--ring-outer", type=int, default=10)
    parser.add_argument("--center-dark-max", type=float, default=178.0)
    parser.add_argument("--min-ring-contrast", type=float, default=2.0)
    parser.add_argument(
        "--max-ring-external-coverage",
        type=float,
        default=0.40,
    )
    parser.add_argument("--nms-min-dist", type=float, default=4.0)

    return parser


def main() -> None:
    """Run the background-rejection CLI."""
    args = build_parser().parse_args()

    config = BackgroundRejectionConfig(
        dark_threshold=args.dark_threshold,
        dark_percentile=args.dark_percentile,
        otsu_offset=args.otsu_offset,
        dark_threshold_max=args.dark_threshold_max,
        dark_connectivity=args.dark_connectivity,
        seed_area_min=args.seed_area_min,
        seed_area_max=args.seed_area_max,
        max_external_overlap=args.max_external_overlap,
        min_internal_overlap=args.min_internal_overlap,
        internal_search_radius=args.internal_search_radius,
        center_radius=args.center_radius,
        ring_inner=args.ring_inner,
        ring_outer=args.ring_outer,
        center_dark_max=args.center_dark_max,
        min_ring_contrast=args.min_ring_contrast,
        max_ring_external_coverage=(
            args.max_ring_external_coverage
        ),
        nms_min_distance=args.nms_min_dist,
    )

    run_background_rejection(
        original_path=args.original,
        flattened_path=args.flattened,
        seed_path=args.seed,
        output_dir=args.out_dir,
        prefix=args.prefix,
        config=config,
        verbose=True,
    )


if __name__ == "__main__":
    main()
