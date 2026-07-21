from pathlib import Path

import numpy as np
import pandas as pd

from batos.analysis.method_comparison import run_method_comparison
from batos.io import write_volume


def test_method_comparison_reports_positive_delta(tmp_path: Path) -> None:
    gt = np.zeros((8, 8, 8), dtype=np.uint16)
    gt[:, :, :4] = 1
    gt[:, :, 4:] = 2

    macke = np.ones_like(gt, dtype=np.uint16)
    batos = gt.copy()

    gt_path = write_volume(tmp_path / "gt.tif", gt)
    macke_path = write_volume(tmp_path / "macke.tif", macke)
    batos_path = write_volume(tmp_path / "batos.tif", batos)

    manifest = tmp_path / "methods.csv"
    pd.DataFrame(
        [
            {
                "scan": "scan",
                "crop_id": "crop",
                "method": "Macke",
                "gt": str(gt_path),
                "pred": str(macke_path),
            },
            {
                "scan": "scan",
                "crop_id": "crop",
                "method": "BA-TOS",
                "gt": str(gt_path),
                "pred": str(batos_path),
            },
        ]
    ).to_csv(manifest, index=False)

    result = run_method_comparison(
        manifest_path=manifest,
        output_dir=tmp_path / "out",
        thresholds=(0.50,),
        minimum_gt_area=1,
        ignore_gt_border=False,
        reference_method="Macke",
        verbose=False,
    )

    pairwise = pd.read_csv(result.pairwise_path)
    assert len(pairwise) == 1
    assert pairwise.loc[0, "method"] == "BA-TOS"
    assert pairwise.loc[0, "delta_f1"] > 0
