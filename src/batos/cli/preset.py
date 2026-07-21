"""CLI for listing and materializing versioned BA-TOS presets."""

import argparse
from pathlib import Path

import yaml

from batos.experiments.presets import (
    list_presets,
    materialize_preset,
    resolve_preset,
)


def build_parser() -> argparse.ArgumentParser:
    """Create the preset CLI parser."""
    parser = argparse.ArgumentParser(
        description="Manage versioned BA-TOS workflow presets."
    )
    parser.add_argument(
        "--root",
        default="configs/presets",
        help="Directory containing preset YAML files.",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("list", help="List available presets.")

    show_parser = subparsers.add_parser("show", help="Show one preset.")
    show_parser.add_argument("preset")

    materialize_parser = subparsers.add_parser(
        "materialize",
        help="Create a runnable workflow YAML from a preset.",
    )
    materialize_parser.add_argument("preset")
    materialize_parser.add_argument("--output", required=True)

    return parser


def main() -> None:
    """Run the preset CLI."""
    args = build_parser().parse_args()
    root = Path(args.root)

    if args.command == "list":
        for preset in list_presets(root):
            print(f"{preset.identifier}\t{preset.description}")
        return

    preset = resolve_preset(args.preset, root)

    if args.command == "show":
        print(
            yaml.safe_dump(
                {
                    "preset": {
                        "name": preset.name,
                        "version": preset.version,
                        "description": preset.description,
                    },
                    "workflow": preset.workflow,
                },
                sort_keys=False,
                allow_unicode=True,
            ),
            end="",
        )
        return

    output_path = materialize_preset(preset, args.output)
    print(f"wrote: {output_path}")
