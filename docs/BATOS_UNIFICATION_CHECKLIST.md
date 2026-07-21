# BA-TOS unification checklist

- [ ] Apply on `feat/batos-unification`.
- [ ] Run Ruff and pytest.
- [ ] Run synthetic regression.
- [ ] Confirm historical F1 is unchanged.
- [ ] Verify `batos segment --help`.
- [ ] Set `BATOS_PIPELINE_CALLABLE` if resolver cannot find the current pipeline.
- [ ] Rename public LS/LS-AUTO references to adaptive refinement.
- [ ] Keep old modules temporarily for regression.
- [ ] Validate native backend before Higra.
