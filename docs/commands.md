# Comandos do framework

## Qualidade

```bash
make lint
make test
make compile
make ci
```

## Execução sintética

```bash
batos-segment --config configs/synthetic_legacy.yaml
batos-segment --config configs/synthetic_ls_auto.yaml
```

## Análise

```bash
batos-analyze-run \
  --manifest runs/full-synthetic-ls-auto/run_manifest.json \
  --min-gt-area 50 \
  --keep-gt-border
```

## Ablação

```bash
batos-ablation \
  --spec configs/experiments/synthetic_ablation.yaml
```

## Sensibilidade

```bash
batos-sensitivity \
  --config configs/synthetic_ls_auto.yaml \
  --parameter local_split.merge_volume_factor \
  --values 1.4,1.6,1.8,2.0,2.2 \
  --out-dir runs/sensitivity-merge-factor
```

## Comparação entre métodos

```bash
batos-compare-methods \
  --manifest manifests/method_comparison.csv \
  --out-dir runs/method-comparison \
  --reference-method Macke \
  --thresholds 0.25,0.50,0.75 \
  --min-gt-area 1000
```
