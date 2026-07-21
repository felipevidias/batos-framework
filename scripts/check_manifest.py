from __future__ import annotations

import argparse
import csv
from pathlib import Path
import sys


REQUIRED_COLUMNS = {
    "include",
    "scan_id",
    "crop_id",
    "image",
    "ground_truth",
    "split",
}


def as_bool(value: str) -> bool:
    return value.strip().lower() in {"1", "true", "yes", "y"}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest")
    parser.add_argument("--require-paths", action="store_true")
    parser.add_argument("--expected-rows", type=int, default=12)
    args = parser.parse_args()

    manifest = Path(args.manifest)
    if not manifest.is_file():
        raise SystemExit(f"Manifest not found: {manifest}")

    with manifest.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        columns = set(reader.fieldnames or [])
        missing = REQUIRED_COLUMNS - columns
        if missing:
            raise SystemExit(
                "Missing columns: " + ", ".join(sorted(missing))
            )
        rows = list(reader)

    errors: list[str] = []

    if len(rows) != args.expected_rows:
        errors.append(
            f"Expected {args.expected_rows} rows, found {len(rows)}"
        )

    seen: set[tuple[str, str]] = set()

    for index, row in enumerate(rows, start=2):
        key = (row["scan_id"].strip(), row["crop_id"].strip())
        if key in seen:
            errors.append(f"Line {index}: duplicate scan/crop {key}")
        seen.add(key)

        if as_bool(row["include"]):
            for column in ("scan_id", "crop_id", "image", "ground_truth", "split"):
                if not row[column].strip() or row[column].strip() == "TODO":
                    errors.append(f"Line {index}: incomplete {column}")

            if args.require_paths:
                for column in ("image", "ground_truth"):
                    path = Path(row[column])
                    if not path.is_file():
                        errors.append(
                            f"Line {index}: missing {column}: {path}"
                        )

    if errors:
        print("Manifest validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        raise SystemExit(1)

    print(f"Manifest valid: {manifest}")
    print(f"Rows: {len(rows)}")


if __name__ == "__main__":
    main()
