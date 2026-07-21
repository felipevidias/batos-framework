# BA-TOS Research Roadmap

## Current baseline

The framework reproduces the historical BA-TOS pipeline, BA-TOS-LS and BA-TOS-LS-AUTO with regression tests. The next research phase must separate software reconstruction from new scientific claims.

## Work packages

### WP1 — Reproducible baseline

- Freeze versioned presets.
- Record software versions, input hashes, workflow configuration and output paths.
- Reproduce every historical crop before changing the algorithm.

### WP2 — Controlled ablation

Compare the complete method against variants that weaken or remove:

- boundary-aware background rejection;
- marker non-maximum suppression;
- size filtering;
- local split;
- automatic parameter estimation.

The same crops, ground truth, evaluation thresholds and border policy must be used for every variant.

### WP3 — Parameter robustness

Run one-factor-at-a-time sensitivity around the frozen preset, then a smaller joint grid around the stable region. Do not tune parameters on the final test set.

### WP4 — Structural error analysis

Report split, merge, complex, missed and spurious-instance errors in addition to precision, recall and F1.

### WP5 — Explainable confidence

Produce one confidence value per instance from robust volume consistency, shape, boundary contact, shell contrast and distance-transform peak ambiguity. Treat this as an explainable diagnostic score, not a calibrated probability, until calibration is validated on annotated data.

### WP6 — Comparative benchmark

Use one long-form manifest with the same cases for:

- Macke;
- Otsu + watershed;
- BA-TOS;
- BA-TOS-LS;
- BA-TOS-LS-AUTO;
- future BA-TOS++ variants;
- selected learning-based baselines.

Report macro and micro metrics, paired per-crop deltas, Wilcoxon tests and Holm correction.

### WP7 — Large-volume execution

Move to the Windows workstation for:

- 12 annotated crops;
- parameter grids;
- full tiles and slabs;
- label reconciliation;
- memory and runtime profiling;
- learning-based comparisons.
