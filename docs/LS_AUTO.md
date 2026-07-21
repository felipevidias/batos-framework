# BA-TOS-LS and BA-TOS-LS-AUTO

This batch migrates the historical local-split variants into reusable modules.

## Variants

### BA-TOS-LS

The conservative paper baseline uses fixed parameters:

- `MERGE_MIN_VOLUME = 20000`
- `MIN_SPLIT_PART_SIZE = 3000`
- `PEAK_MIN_DISTANCE = 12`
- `PEAK_THRESHOLD = 6.0`
- `MAX_PEAKS = 4`
- labels with too many peaks are kept unsplit.

### BA-TOS-LS-AUTO — paper preset

The automatic parameters are inferred from the robust label-volume distribution:

- remove values outside the 10th–90th percentiles;
- fall back to all labels when fewer than five remain;
- estimate median volume and equivalent radius;
- `MERGE_MIN_VOLUME = round(1.8 × median volume)`;
- `MIN_SPLIT_PART_SIZE = round(0.25 × median volume)`;
- `PEAK_MIN_DISTANCE = max(3, round(0.45 × equivalent radius))`;
- `PEAK_THRESHOLD = max(2.0, 0.25 × equivalent radius)`;
- global peak cap: 6.

This reproduces the historical `run_batos_local_split_auto.py` policy.

### BA-TOS-LS-AUTO — tile preset

The pilot-tile variant is more permissive:

- merge factor: 1.5;
- minimum part factor: 0.18;
- peak-distance factor: 0.35;
- peak-threshold factor: 0.18;
- minimum peak distance: 5;
- global peak cap: 12;
- excess peaks are reduced to the strongest top-k instead of skipping the split.

## Commands

```bash
batos-local-split prediction.tif \
  --out-dir runs/ls \
  --prefix crop

batos-local-split-auto prediction.tif \
  --out-dir runs/ls-auto \
  --prefix crop \
  --preset paper

batos-split-disconnected prediction.tif \
  --out-dir runs/disconnected \
  --prefix crop \
  --min-component-size 500

batos-segment --config configs/synthetic_legacy.yaml
```

## Batch benchmark

The manifest must contain `gt` and `pred`, and may contain `scan`, `crop_id`,
`method`, `variant`, `gt_found`, and `pred_found`.

```bash
batos-benchmark-manifest \
  --manifest path/to/manifest.csv \
  --out-dir runs/benchmark-ls-auto \
  --mode auto \
  --preset paper \
  --thresholds 0.25,0.50,0.75 \
  --min-gt-area 1000
```

## Historical paper references

The recovered summaries reported:

- BA-TOS-LS: `F1@0.50 ≈ 0.9833`;
- BA-TOS-LS-AUTO: `F1@0.50 ≈ 0.9870`;
- BA-TOS-LS-AUTO: `F1@0.25 ≈ 0.9981`;
- BA-TOS-LS-AUTO: `F1@0.75 ≈ 0.7707`.

These values are reference targets for reproduction on the 12 real crops, not
claims produced by the synthetic test.
