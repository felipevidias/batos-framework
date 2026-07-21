# Experimental Protocol

## Dataset separation

Use three logical partitions:

1. development: algorithm construction and debugging;
2. validation: preset selection and sensitivity analysis;
3. frozen test: final comparison only.

When the number of scans is limited, use leave-one-scan-out analysis and report results by scan as well as by crop.

## Required metrics

### Instance matching

- Precision, recall and F1 at IoU 0.25, 0.50 and 0.75.
- Accepted one-to-one matches and their IoU distribution.
- Macro averages across crops.
- Micro totals from accumulated TP, FP and FN.

### Structural errors

- split events;
- merge events;
- complex overlap components;
- missed ground-truth grains;
- spurious predicted grains.

### Efficiency

- wall-clock time;
- peak RAM;
- number of voxels;
- voxels per second;
- output instance count.

## Statistical comparison

Compare methods using paired crop-level scores. Use the same crops for every method. Report mean and median deltas, wins/ties/losses, Wilcoxon signed-rank p-values and Holm-adjusted p-values. Statistical significance does not replace effect-size reporting.

## Parameter policy

- Freeze presets before the test stage.
- Store generated YAML files with each experiment.
- Do not hand-tune individual test crops.
- Record failed runs rather than silently removing them.
