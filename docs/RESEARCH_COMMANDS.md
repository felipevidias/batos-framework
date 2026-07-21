# Research Commands

## Presets

```bash
batos-preset list
batos-preset show batos-ls-auto-paper@1.0.0
batos-preset materialize batos-ls-auto-paper@1.0.0 --output configs/my_crop.yaml
```

## Ablation

```bash
batos-ablation --spec configs/experiments/synthetic_ablation.yaml --dry-run
batos-ablation --spec configs/experiments/synthetic_ablation.yaml
```

## Sensitivity

```bash
batos-sensitivity \
  --config configs/synthetic_ls_auto.yaml \
  --parameter local_split.merge_volume_factor \
  --values 1.4,1.6,1.8,2.0,2.2 \
  --out-dir runs/sensitivity-merge-factor
```

## Structural errors

```bash
batos-structural-errors \
  --gt ground_truth.tif \
  --pred prediction.tif \
  --out-dir runs/structural
```

## Confidence

```bash
batos-confidence \
  --labels prediction.tif \
  --image image_gray_8u.tif \
  --out-dir runs/confidence
```

Confidence values are explainable diagnostic scores and are not calibrated probabilities.

## Macke versus BA-TOS

```bash
batos-compare-methods \
  --manifest manifests/method_comparison.csv \
  --out-dir runs/method-comparison \
  --reference-method Macke \
  --thresholds 0.25,0.50,0.75
```

## Analyze a completed run

```bash
batos-analyze-run \
  --manifest runs/full-synthetic-ls-auto/run_manifest.json \
  --min-gt-area 50 \
  --keep-gt-border
```

## Profile a workflow

```bash
batos-profile-workflow \
  --config configs/synthetic_ls_auto.yaml
```
