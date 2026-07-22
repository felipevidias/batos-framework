from __future__ import annotations

import argparse
import platform
import subprocess
import sys
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)

    result = subprocess.run(
        [sys.executable, "-m", "pip", "freeze", "--exclude-editable"],
        check=True,
        capture_output=True,
        text=True,
    )

    header = (
        f"# Python: {platform.python_version()}\n"
        f"# Platform: {platform.platform()}\n"
        "# Generated automatically; do not edit by hand.\n\n"
    )

    output.write_text(header + result.stdout, encoding="utf-8")
    print(f"Wrote: {output}")


if __name__ == "__main__":
    main()
