"""CLI for BA-TOS marker refinement."""

import argparse

from batos.markers.refinement import MarkerRefinementConfig
from batos.markers.refinement_pipeline import run_marker_refinement


def build_parser() -> argparse.ArgumentParser:
    """Create the marker-refinement argument parser."""
    parser = argparse.ArgumentParser(
        description=(
            "Convert internal-dark components into refined "
            "BA-TOS markers."
        )
    )

    parser.add_argument("original")
    parser.add_argument("--flattened", required=True)
    parser.add_argument("--internal-dark", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--prefix", default="batos")

    parser.add_argument("--connectivity", type=int, default=1)
    parser.add_argument("--area-min", type=int, default=3)
    parser.add_argument("--area-max", type=int, default=900)
    parser.add_argument("--max-dim", type=int, default=30)
    parser.add_argument(
        "--max-elongation",
        type=float,
        default=8.0,
    )
    parser.add_argument(
        "--min-fill",
        type=float,
        default=0.005,
    )

    parser.add_argument("--center-radius", type=int, default=2)
    parser.add_argument("--ring-inner", type=int, default=4)
    parser.add_argument("--ring-outer", type=int, default=10)
    parser.add_argument(
        "--center-dark-max",
        type=float,
        default=205.0,
    )
    parser.add_argument(
        "--min-ring-contrast",
        type=float,
        default=-2.0,
    )

    parser.add_argument(
        "--nms-min-dist",
        type=float,
        default=7.0,
    )
    parser.add_argument(
        "--max-markers",
        type=int,
        default=420,
    )

    return parser


def main() -> None:
    """Run marker refinement."""
    args = build_parser().parse_args()

    config = MarkerRefinementConfig(
        connectivity=args.connectivity,
        area_min=args.area_min,
        area_max=args.area_max,
        max_dimension=args.max_dim,
        max_elongation=args.max_elongation,
        minimum_fill=args.min_fill,
        center_radius=args.center_radius,
        ring_inner=args.ring_inner,
        ring_outer=args.ring_outer,
        center_dark_max=args.center_dark_max,
        minimum_ring_contrast=args.min_ring_contrast,
        nms_minimum_distance=args.nms_min_dist,
        maximum_markers=args.max_markers,
    )

    run_marker_refinement(
        original_path=args.original,
        flattened_path=args.flattened,
        internal_dark_path=args.internal_dark,
        output_dir=args.out_dir,
        prefix=args.prefix,
        config=config,
        verbose=True,
    )


if __name__ == "__main__":
    main()
