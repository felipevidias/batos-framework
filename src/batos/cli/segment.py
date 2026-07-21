"""CLI for the end-to-end BA-TOS workflow."""

import argparse

from batos.workflows import load_workflow_config, run_full_pipeline


def build_parser() -> argparse.ArgumentParser:
    """Create the full-workflow parser."""
    parser = argparse.ArgumentParser(
        description=(
            "Run preprocessing, BA-TOS markers, watershed, "
            "postprocessing and optional evaluation from YAML."
        )
    )

    parser.add_argument("--config", required=True)
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Suppress stage progress messages.",
    )

    return parser


def main() -> None:
    """Run an end-to-end BA-TOS workflow."""
    args = build_parser().parse_args()
    config = load_workflow_config(args.config)
    run_full_pipeline(config, verbose=not args.quiet)


if __name__ == "__main__":
    main()
