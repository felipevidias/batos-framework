import argparse

from batos.preprocessing import preprocess_volume


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run BA-TOS illumination flattening preprocessing."
    )

    parser.add_argument("input_tif")
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--prefix", default=None)
    parser.add_argument("--lambda-xy", type=float, default=15.0)
    parser.add_argument("--sigma-z", type=float, default=0.0)

    return parser


def main() -> None:
    args = build_parser().parse_args()

    result = preprocess_volume(
        input_path=args.input_tif,
        output_dir=args.out_dir,
        prefix=args.prefix,
        lambda_xy=args.lambda_xy,
        sigma_z=args.sigma_z,
    )

    flattened = result.flattened

    print(f"[batos-preprocess] input       = {result.input_path}")
    print(f"[batos-preprocess] original    = {result.original_path}")
    print(f"[batos-preprocess] flattened   = {result.flattened_path}")
    print(f"[batos-preprocess] lambda_xy   = {args.lambda_xy}")
    print(
        "[batos-preprocess] flat stats  = "
        f"min {flattened.min()}, "
        f"max {flattened.max()}, "
        f"mean {flattened.mean():.3f}, "
        f"std {flattened.std():.3f}"
    )


if __name__ == "__main__":
    main()
