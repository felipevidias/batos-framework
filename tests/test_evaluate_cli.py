from batos.cli import evaluate


def test_evaluate_cli_maps_arguments(
    monkeypatch,
) -> None:
    captured: dict[str, object] = {}

    def fake_run_instance_evaluation(**kwargs):
        captured.update(kwargs)
        return None

    monkeypatch.setattr(
        evaluate,
        "run_instance_evaluation",
        fake_run_instance_evaluation,
    )

    monkeypatch.setattr(
        "sys.argv",
        [
            "batos-evaluate",
            "--gt",
            "gt.tif",
            "--pred",
            "pred.tif",
            "--out-dir",
            "output",
            "--min-gt-area",
            "50",
            "--thresholds",
            "0.50,0.75",
            "--name",
            "batos",
        ],
    )

    evaluate.main()

    assert captured["ground_truth_path"] == "gt.tif"
    assert captured["prediction_path"] == "pred.tif"
    assert captured["output_dir"] == "output"
    assert captured["method_name"] == "batos"
    assert captured["verbose"] is True

    config = captured["config"]

    assert config.minimum_gt_area == 50
    assert config.ignore_gt_border is False
    assert config.thresholds == (0.50, 0.75)
