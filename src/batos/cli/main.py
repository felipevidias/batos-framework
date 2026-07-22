import argparse
import sys
from pathlib import Path

from batos import segment


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="batos", description="Unified BA-TOS 3D segmentation.")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("segment", help="Run the complete BA-TOS pipeline.")
    p.add_argument("input", type=Path)
    p.add_argument("-o", "--output", type=Path)
    p.add_argument("--preset", default="paper")
    p.add_argument("--backend", choices=("auto", "native", "higra"), default="auto")
    p.add_argument("--keep-intermediates", action="store_true")
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "segment":
        segment(
            args.input,
            output=args.output,
            preset=args.preset,
            backend=args.backend,
            keep_intermediates=args.keep_intermediates,
        )
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
