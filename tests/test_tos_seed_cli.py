from batos.cli import tos_seed


def test_tos_seed_cli_maps_arguments(
    monkeypatch,
    capsys,
) -> None:
    captured: dict[str, object] = {}

    def fake_extract_tos_seed(**kwargs):
        captured.update(kwargs)
        return None

    monkeypatch.setattr(
        tos_seed,
        "extract_tos_seed",
        fake_extract_tos_seed,
    )

    monkeypatch.setattr(
        "sys.argv",
        [
            "batos-tos-seed",
            "volume.tif",
            "--out-dir",
            "output",
            "--height-factor",
            "0.012",
            "--area-factor",
            "22",
            "--area-max",
            "2200",
            "--dark-percentile-max",
            "78",
            "--support-area-min",
            "20",
            "--support-area-max",
            "45000",
            "--support-max-steps",
            "16",
            "--min-score",
            "0.35",
            "--max-selected-nodes",
            "900",
            "--component-max",
            "1500",
        ],
    )

    tos_seed.main()

    assert captured["input_path"] == "volume.tif"
    assert captured["output_dir"] == "output"
    assert captured["verbose"] is True

    autodual_config = captured["autodual_config"]
    cleanup_config = captured["cleanup_config"]

    assert autodual_config.height_factor == 0.012
    assert autodual_config.area_factor == 22.0
    assert autodual_config.area_max == 2_200
    assert autodual_config.dark_percentile_max == 78.0
    assert autodual_config.support_area_min == 20
    assert autodual_config.support_area_max == 45_000
    assert autodual_config.support_max_steps == 16
    assert autodual_config.min_score == 0.35
    assert autodual_config.max_selected_nodes == 900

    assert cleanup_config.component_min == 2
    assert cleanup_config.component_max == 1_500

    assert capsys.readouterr().err == ""
