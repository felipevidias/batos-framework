from batos.cli import background


def test_background_cli_maps_arguments(monkeypatch) -> None:
    captured: dict[str, object] = {}

    def fake_run_background_rejection(**kwargs):
        captured.update(kwargs)
        return None

    monkeypatch.setattr(
        background,
        "run_background_rejection",
        fake_run_background_rejection,
    )

    monkeypatch.setattr(
        "sys.argv",
        [
            "batos-background",
            "original.tif",
            "--flattened",
            "flattened.tif",
            "--seed",
            "seed.tif",
            "--out-dir",
            "output",
            "--prefix",
            "sample",
            "--dark-percentile",
            "40",
            "--otsu-offset",
            "-10",
            "--seed-area-max",
            "3000",
            "--max-external-overlap",
            "0.10",
            "--min-internal-overlap",
            "0.00",
            "--internal-search-radius",
            "6",
            "--center-dark-max",
            "210",
            "--min-ring-contrast",
            "-5",
            "--max-ring-external-coverage",
            "0.70",
            "--nms-min-dist",
            "5",
        ],
    )

    background.main()

    assert captured["original_path"] == "original.tif"
    assert captured["flattened_path"] == "flattened.tif"
    assert captured["seed_path"] == "seed.tif"
    assert captured["output_dir"] == "output"
    assert captured["prefix"] == "sample"
    assert captured["verbose"] is True

    config = captured["config"]

    assert config.dark_percentile == 40.0
    assert config.otsu_offset == -10
    assert config.seed_area_max == 3_000
    assert config.max_external_overlap == 0.10
    assert config.min_internal_overlap == 0.00
    assert config.internal_search_radius == 6
    assert config.center_dark_max == 210.0
    assert config.min_ring_contrast == -5.0
    assert config.max_ring_external_coverage == 0.70
    assert config.nms_min_distance == 5.0
