"""CLI for separating disconnected components of prediction IDs."""

import argparse

from batos.postprocessing.local_split_pipeline import run_disconnected_split


def build_parser() -> argparse.ArgumentParser:
    """Create the disconnected-component parser."""
    parser = argparse.ArgumentParser(
        description=(
            "Assign a distinct label ID to each disconnected component "
            "inside each predicted instance."
        )
    )

    parser.add_argument("labels")
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--prefix", default="batos")
    parser.add_argument("--min-component-size", type=int, default=500)
    parser.add_argument("--connectivity", type=int, default=1)

    return parser


def main() -> None:
    """Run disconnected-component splitting."""
    args = build_parser().parse_args()

    run_disconnected_split(
        labels_path=args.labels,
        output_dir=args.out_dir,
        prefix=args.prefix,
        minimum_component_size=args.min_component_size,
        connectivity=args.connectivity,
        verbose=True,
    )


if __name__ == "__main__":
    main()
