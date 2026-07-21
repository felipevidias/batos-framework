# BA-TOS Research Tooling Batch

This batch adds the research infrastructure that follows historical pipeline migration:

- versioned workflow presets;
- controlled ablation plans and execution;
- one-factor sensitivity analysis;
- split/merge/complex structural metrics;
- explainable per-instance confidence;
- Macke versus BA-TOS multi-method benchmark;
- paired Wilcoxon tests with Holm correction;
- post-hoc run analysis from `run_manifest.json`;
- wall-time and resident-memory profiling;
- Mac and Windows experiment protocols;
- unit tests and manifest templates.

Install from the `batos-framework` repository root after copying the batch files:

```bash
python install_research_batch.py
```

The confidence score is an explainable diagnostic score. It must not be described as a calibrated probability until calibration is evaluated on annotated data.
