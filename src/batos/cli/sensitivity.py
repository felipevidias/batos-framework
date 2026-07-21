"""CLI for BA-TOS one-factor sensitivity analysis."""

import argparse

from batos.experiments.sensitivity import parse_values, run_sensitivity


def build_parser() -> argparse.ArgumentParser:
    """Create the sensitivity argument parser."""
    parser = argparse.ArgumentParser(
        description="Run one-factor-at-a-time BA-TOS sensitivity analysis."
    )
    parser.add_argument("--config", required=True)
    parser.add_argument("--parameter", required=True)
    parser.add_argument("--values", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--continue-on-error", action="store_true")
    parser.add_argument("--quiet", action="store_true")
    return parser


def main() -> None:
    """Run the sensitivity CLI."""
    args = build_parser().parse_args()
    result = run_sensitivity(
        base_config_path=args.config,
        parameter=args.parameter,
        values=parse_values(args.values),
        output_dir=args.out_dir,
        dry_run=args.dry_run,
        continue_on_error=args.continue_on_error,
        verbose=not args.quiet,
    )
    print(f"configs: {result.configs_dir}")
    if result.results_path is not None:
        print(f"results: {result.results_path}")
