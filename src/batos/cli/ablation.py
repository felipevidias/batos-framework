"""CLI for BA-TOS ablation experiments."""

import argparse

from batos.experiments.ablation import run_ablation


def build_parser() -> argparse.ArgumentParser:
    """Create the ablation argument parser."""
    parser = argparse.ArgumentParser(
        description="Generate and run versioned BA-TOS ablation workflows."
    )
    parser.add_argument("--spec", required=True)
    parser.add_argument("--out-dir", default=None)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--continue-on-error", action="store_true")
    parser.add_argument("--quiet", action="store_true")
    return parser


def main() -> None:
    """Run the ablation CLI."""
    args = build_parser().parse_args()
    result = run_ablation(
        spec_path=args.spec,
        output_dir=args.out_dir,
        dry_run=args.dry_run,
        continue_on_error=args.continue_on_error,
        verbose=not args.quiet,
    )
    print(f"plan: {result.plan_path}")
    if result.results_path is not None:
        print(f"results: {result.results_path}")
