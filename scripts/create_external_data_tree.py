from __future__ import annotations

import argparse
from pathlib import Path


DATA_DIRS = (
    "raw/EFRGP01_00",
    "raw/EFRGP01_01",
    "ground_truth/crops",
    "ground_truth/full_volumes",
    "baselines/macke",
    "baselines/otsu_watershed",
    "baselines/h_extrema",
    "baselines/particleseg3d",
    "derived/normalized",
    "derived/tiles",
    "derived/pseudo_labels",
    "manifests",
)

RUN_DIRS = (
    "crops",
    "ablations",
    "sensitivity",
    "benchmarks",
    "tiles",
    "full_volume",
)

CACHE_DIRS = (
    "trees",
    "distance_transforms",
    "temporary_tiles",
)


def create_tree(root: Path, relative_dirs: tuple[str, ...]) -> None:
    root.mkdir(parents=True, exist_ok=True)
    for relative in relative_dirs:
        (root / relative).mkdir(parents=True, exist_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-root", required=True)
    parser.add_argument("--runs-root", required=True)
    parser.add_argument("--cache-root", required=True)
    args = parser.parse_args()

    data_root = Path(args.data_root)
    runs_root = Path(args.runs_root)
    cache_root = Path(args.cache_root)

    create_tree(data_root, DATA_DIRS)
    create_tree(runs_root, RUN_DIRS)
    create_tree(cache_root, CACHE_DIRS)

    print(f"Data root : {data_root.resolve()}")
    print(f"Runs root : {runs_root.resolve()}")
    print(f"Cache root: {cache_root.resolve()}")


if __name__ == "__main__":
    main()
