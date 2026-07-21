# BA-TOS-LS/AUTO development batch

This package is meant to be extracted into the root of the current
`batos-framework` repository.

It adds:

- BA-TOS-LS with fixed parameters;
- BA-TOS-LS-AUTO paper preset;
- BA-TOS-LS-AUTO pilot-tile preset;
- disconnected-label splitting;
- end-to-end YAML workflow;
- manifest-based batch benchmark;
- regression and synthetic local-split tests;
- archival copy of recovered paper scripts when `batos-recovery` is present.

Run:

```bash
cd ~/Developer/batos-framework
python install_batch.py
```

The installer patches `pyproject.toml`, refreshes editable installation, runs
Ruff, and executes the full test suite.
