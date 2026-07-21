from pathlib import Path

from batos.experiments.presets import (
    list_presets,
    materialize_preset,
    resolve_preset,
)


def test_preset_registry_and_materialization(tmp_path: Path) -> None:
    root = tmp_path / "presets"
    root.mkdir()
    (root / "example.yaml").write_text(
        """
preset:
  name: example
  version: '1.0.0'
  description: Example preset
workflow:
  output_dir: runs/example
  local_split:
    enabled: true
""".strip(),
        encoding="utf-8",
    )

    presets = list_presets(root)
    assert len(presets) == 1
    assert presets[0].identifier == "example@1.0.0"

    resolved = resolve_preset("example@1.0.0", root)
    output = materialize_preset(resolved, tmp_path / "workflow.yaml")
    assert output.is_file()
    assert "output_dir: runs/example" in output.read_text(encoding="utf-8")
