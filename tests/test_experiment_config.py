from pathlib import Path

from batos.experiments.config import (
    apply_dotted_overrides,
    deep_merge,
    get_dotted_value,
    load_yaml_mapping,
    set_dotted_value,
    write_yaml_mapping,
)


def test_dotted_configuration_helpers(tmp_path: Path) -> None:
    base = {"local_split": {"enabled": True, "factor": 1.8}}
    changed = set_dotted_value(base, "local_split.factor", 2.0)

    assert changed["local_split"]["factor"] == 2.0
    assert base["local_split"]["factor"] == 1.8
    assert get_dotted_value(changed, "local_split.factor") == 2.0

    overridden = apply_dotted_overrides(
        base,
        {
            "local_split.enabled": False,
            "evaluation.thresholds": [0.5, 0.75],
        },
    )
    assert overridden["local_split"]["enabled"] is False
    assert overridden["evaluation"]["thresholds"] == [0.5, 0.75]

    merged = deep_merge(
        {"a": {"b": 1, "c": 2}},
        {"a": {"b": 3}},
    )
    assert merged == {"a": {"b": 3, "c": 2}}

    path = write_yaml_mapping(tmp_path / "config.yaml", overridden)
    assert load_yaml_mapping(path) == overridden
