from pathlib import Path

from batos.experiments.ablation import build_ablation_plan
from batos.experiments.sensitivity import build_sensitivity_plan


def test_ablation_and_sensitivity_plan_generation(tmp_path: Path) -> None:
    base = tmp_path / "base.yaml"
    base.write_text(
        """
input:
  image: image.tif
output_dir: runs/base
local_split:
  enabled: true
  merge_volume_factor: 1.8
evaluation:
  enabled: false
""".strip(),
        encoding="utf-8",
    )

    spec = tmp_path / "ablation.yaml"
    spec.write_text(
        f"""
name: example
base_config: {base.name}
variants:
  - name: full
    overrides: {{}}
  - name: no_ls
    overrides:
      local_split.enabled: false
""".strip(),
        encoding="utf-8",
    )

    ablation = build_ablation_plan(spec, tmp_path / "ablation-out")
    assert len(ablation.variants) == 2
    assert all(variant.config_path.is_file() for variant in ablation.variants)

    sensitivity = build_sensitivity_plan(
        base,
        "local_split.merge_volume_factor",
        (1.5, 1.8, 2.1),
        tmp_path / "sensitivity-out",
    )
    assert len(sensitivity.points) == 3
    assert all(point.config_path.is_file() for point in sensitivity.points)
