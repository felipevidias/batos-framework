from batos.cli import markers


def test_markers_cli_maps_arguments(monkeypatch) -> None:
    captured: dict[str, object] = {}

    def fake_run_marker_refinement(**kwargs):
        captured.update(kwargs)
        return None

    monkeypatch.setattr(
        markers,
        "run_marker_refinement",
        fake_run_marker_refinement,
    )

    monkeypatch.setattr(
        "sys.argv",
        [
            "batos-markers",
            "original.tif",
            "--flattened",
            "flattened.tif",
            "--internal-dark",
            "internal.tif",
            "--out-dir",
            "output",
            "--prefix",
            "sample",
            "--area-max",
            "900",
            "--max-dim",
            "30",
            "--max-elongation",
            "8",
            "--min-fill",
            "0.005",
            "--center-dark-max",
            "205",
            "--min-ring-contrast",
            "-2",
            "--nms-min-dist",
            "7",
            "--max-markers",
            "420",
        ],
    )

    markers.main()

    assert captured["original_path"] == "original.tif"
    assert captured["flattened_path"] == "flattened.tif"
    assert captured["internal_dark_path"] == "internal.tif"
    assert captured["output_dir"] == "output"
    assert captured["prefix"] == "sample"
    assert captured["verbose"] is True

    config = captured["config"]

    assert config.area_max == 900
    assert config.max_dimension == 30
    assert config.max_elongation == 8.0
    assert config.minimum_fill == 0.005
    assert config.center_dark_max == 205.0
    assert config.minimum_ring_contrast == -2.0
    assert config.nms_minimum_distance == 7.0
    assert config.maximum_markers == 420
