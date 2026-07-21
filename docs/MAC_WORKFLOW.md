# Mac Development Workflow

The Mac is appropriate for software development and small-volume validation.

## Run before every commit

```bash
source .venv/bin/activate
pytest -q
ruff check .
python -m compileall -q src
```

## Recommended Mac tasks

- unit and regression tests;
- synthetic end-to-end workflow;
- preset generation;
- dry-run ablation and sensitivity plans;
- confidence and structural metrics on small crops;
- documentation and manifest preparation.

## Avoid on the Mac

- full 80 GB dataset replication;
- broad parameter grids;
- full-volume Tree of Shapes;
- large tile reconciliation;
- deep-learning training or fine-tuning.
