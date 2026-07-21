"""CLI for profiling a BA-TOS workflow."""

import argparse

from batos.experiments.profile import profile_workflow


def build_parser() -> argparse.ArgumentParser:
    """Create the profiling parser."""
    parser = argparse.ArgumentParser(
        description="Measure wall time and resident memory for a BA-TOS workflow."
    )
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", default=None)
    parser.add_argument("--sample-interval", type=float, default=0.10)
    parser.add_argument("--quiet", action="store_true")
    return parser


def main() -> None:
    """Run workflow profiling."""
    args = build_parser().parse_args()
    profile_workflow(
        config_path=args.config,
        output_path=args.output,
        sample_interval=args.sample_interval,
        verbose=not args.quiet,
    )
