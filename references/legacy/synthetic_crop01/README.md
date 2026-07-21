# Legacy BA-TOS reference — synthetic_crop01

This directory records the reproducible execution of the historical
BA-TOS implementation recovered from the branch:

origin/batos-ls-auto-tile-pilot

Input volume:

- synthetic_crop01_gray_8u.tif
- shape: 96 x 96 x 96
- dtype: uint8

Ground truth:

- synthetic_crop01_label.tif
- instances: 18

Historical result at IoU 0.50:

- predicted instances: 8
- true positives: 7
- false positives: 1
- false negatives: 11
- precision: 0.8750
- recall: 0.3889
- F1: 0.5385

This result is a regression reference, not an expected performance target.
The historical parameters were designed for real micro-CT volumes rather
than this synthetic validation volume.
