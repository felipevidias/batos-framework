# Windows Workstation Workflow

Use the RTX 5070 workstation for the real benchmark and large-volume work.

## Dataset layout

Keep datasets outside Git:

```text
D:/batos-data/
  images/
  ground_truth/
  predictions/
  manifests/
  runs/
```

## First heavy experiment sequence

1. Reproduce BA-TOS on all annotated crops.
2. Reproduce BA-TOS-LS-AUTO with the frozen paper preset.
3. Generate Macke and Otsu+watershed predictions for the same crops.
4. Run `batos-compare-methods`.
5. Run the controlled ablation.
6. Run sensitivity only around the stable region found on validation data.
7. Execute pilot tiles and record RAM and runtime.

## Rule

Never edit the frozen test preset after inspecting test-set metrics. Create a new versioned preset and repeat the validation procedure instead.
