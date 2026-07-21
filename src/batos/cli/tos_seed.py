"""Command-line interface for autodual ToS seed extraction."""

import argparse

from batos.markers.tos_seed import SeedCleanupConfig
from batos.trees.autodual import AutodualConfig
from batos.trees.pipeline import extract_tos_seed


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line argument parser."""
    parser = argparse.ArgumentParser(
        description=(
            "Autodual Tree-of-Shapes seed extraction "
            "for BA-TOS segmentation."
        )
    )

    parser.add_argument("image")
    parser.add_argument(
        "--out-dir",
        default="results_tosconop_autodual_seed",
    )

    parser.add_argument(
        "--flatten",
        action="store_true",
    )
    parser.add_argument(
        "--flatten-sigma-xy",
        type=float,
        default=35.0,
    )
    parser.add_argument(
        "--flatten-sigma-z",
        type=float,
        default=0.0,
    )

    parser.add_argument(
        "--height-factor",
        type=float,
        default=0.003,
    )
    parser.add_argument(
        "--area-factor",
        type=float,
        default=80.0,
    )
    parser.add_argument(
        "--area-min",
        type=int,
        default=2,
    )
    parser.add_argument(
        "--area-max",
        type=int,
        default=16_000,
    )
    parser.add_argument(
        "--delta-parent-min",
        type=int,
        default=0,
    )
    parser.add_argument(
        "--dark-percentile-max",
        type=float,
        default=99.0,
    )

    parser.add_argument(
        "--support-area-min",
        type=int,
        default=30,
    )
    parser.add_argument(
        "--support-area-max",
        type=int,
        default=90_000,
    )
    parser.add_argument(
        "--support-max-steps",
        type=int,
        default=28,
    )
    parser.add_argument(
        "--require-max-support",
        action="store_true",
    )
    parser.add_argument(
        "--support-area-ratio-preferred",
        type=float,
        default=18.0,
    )
    parser.add_argument(
        "--support-area-ratio-width",
        type=float,
        default=80.0,
    )
    parser.add_argument(
        "--support-contrast-norm",
        type=float,
        default=80.0,
    )

    parser.add_argument(
        "--delta-norm",
        type=float,
        default=20.0,
    )
    parser.add_argument(
        "--area-preferred-position",
        type=float,
        default=0.42,
    )
    parser.add_argument(
        "--area-preferred-width",
        type=float,
        default=0.55,
    )
    parser.add_argument(
        "--w-height",
        type=float,
        default=0.22,
    )
    parser.add_argument(
        "--w-delta",
        type=float,
        default=0.12,
    )
    parser.add_argument(
        "--w-area",
        type=float,
        default=0.18,
    )
    parser.add_argument(
        "--w-dark",
        type=float,
        default=0.18,
    )
    parser.add_argument(
        "--w-support",
        type=float,
        default=0.30,
    )
    parser.add_argument(
        "--min-score",
        type=float,
        default=0.22,
    )
    parser.add_argument(
        "--max-selected-nodes",
        type=int,
        default=3_500,
    )

    parser.add_argument(
        "--cleanup-open-radius",
        type=int,
        default=0,
    )
    parser.add_argument(
        "--cleanup-close-radius",
        type=int,
        default=0,
    )
    parser.add_argument(
        "--component-min",
        type=int,
        default=2,
    )
    parser.add_argument(
        "--component-max",
        type=int,
        default=12_000,
    )

    return parser


def main() -> None:
    """Run the ToS seed extraction command."""
    args = build_parser().parse_args()

    autodual_config = AutodualConfig(
        height_factor=args.height_factor,
        area_factor=args.area_factor,
        area_min=args.area_min,
        area_max=args.area_max,
        delta_parent_min=args.delta_parent_min,
        dark_percentile_max=args.dark_percentile_max,
        support_area_min=args.support_area_min,
        support_area_max=args.support_area_max,
        support_max_steps=args.support_max_steps,
        require_max_support=args.require_max_support,
        support_area_ratio_preferred=(
            args.support_area_ratio_preferred
        ),
        support_area_ratio_width=(
            args.support_area_ratio_width
        ),
        support_contrast_norm=args.support_contrast_norm,
        delta_norm=args.delta_norm,
        area_preferred_position=args.area_preferred_position,
        area_preferred_width=args.area_preferred_width,
        weight_height=args.w_height,
        weight_delta=args.w_delta,
        weight_area=args.w_area,
        weight_dark=args.w_dark,
        weight_support=args.w_support,
        min_score=args.min_score,
        max_selected_nodes=args.max_selected_nodes,
    )

    cleanup_config = SeedCleanupConfig(
        open_radius=args.cleanup_open_radius,
        close_radius=args.cleanup_close_radius,
        component_min=args.component_min,
        component_max=args.component_max,
    )

    extract_tos_seed(
        input_path=args.image,
        output_dir=args.out_dir,
        autodual_config=autodual_config,
        cleanup_config=cleanup_config,
        flatten=args.flatten,
        flatten_sigma_xy=args.flatten_sigma_xy,
        flatten_sigma_z=args.flatten_sigma_z,
        report_parameters=vars(args),
        verbose=True,
    )


if __name__ == "__main__":
    main()
