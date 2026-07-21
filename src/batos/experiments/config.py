"""Configuration helpers for reproducible BA-TOS experiments."""

from copy import deepcopy
from pathlib import Path
from typing import Any, Mapping

import yaml


def load_yaml_mapping(path: str | Path) -> dict[str, Any]:
    """Load a YAML file and require a mapping at the root."""
    file_path = Path(path)

    if not file_path.is_file():
        raise FileNotFoundError(f"YAML file not found: {file_path}")

    payload = yaml.safe_load(file_path.read_text(encoding="utf-8"))

    if not isinstance(payload, dict):
        raise ValueError(f"Expected a YAML mapping in {file_path}")

    return dict(payload)


def write_yaml_mapping(path: str | Path, payload: Mapping[str, Any]) -> Path:
    """Write a mapping as stable, readable YAML."""
    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(
        yaml.safe_dump(
            dict(payload),
            sort_keys=False,
            allow_unicode=True,
        ),
        encoding="utf-8",
    )
    return file_path


def deep_merge(
    base: Mapping[str, Any],
    override: Mapping[str, Any],
) -> dict[str, Any]:
    """Recursively merge two mappings without mutating either input."""
    output = deepcopy(dict(base))

    for key, value in override.items():
        if (
            key in output
            and isinstance(output[key], dict)
            and isinstance(value, Mapping)
        ):
            output[key] = deep_merge(output[key], value)
        else:
            output[key] = deepcopy(value)

    return output


def set_dotted_value(
    payload: Mapping[str, Any],
    dotted_key: str,
    value: Any,
) -> dict[str, Any]:
    """Return a copy with one dotted configuration path replaced."""
    if not dotted_key or dotted_key.startswith(".") or dotted_key.endswith("."):
        raise ValueError(f"Invalid dotted key: {dotted_key!r}")

    output = deepcopy(dict(payload))
    parts = dotted_key.split(".")
    current: dict[str, Any] = output

    for part in parts[:-1]:
        child = current.get(part)

        if child is None:
            child = {}
            current[part] = child

        if not isinstance(child, dict):
            raise ValueError(
                f"Cannot set {dotted_key!r}: {part!r} is not a mapping"
            )

        current = child

    current[parts[-1]] = deepcopy(value)
    return output


def get_dotted_value(payload: Mapping[str, Any], dotted_key: str) -> Any:
    """Read one dotted configuration path."""
    current: Any = payload

    for part in dotted_key.split("."):
        if not isinstance(current, Mapping) or part not in current:
            raise KeyError(dotted_key)
        current = current[part]

    return current


def apply_dotted_overrides(
    payload: Mapping[str, Any],
    overrides: Mapping[str, Any],
) -> dict[str, Any]:
    """Apply a set of dotted-path overrides to a configuration."""
    output = deepcopy(dict(payload))

    for dotted_key, value in overrides.items():
        output = set_dotted_value(output, str(dotted_key), value)

    return output


def safe_slug(value: object) -> str:
    """Convert a value into a filesystem-safe experiment token."""
    text = str(value).strip().lower()
    characters: list[str] = []

    for character in text:
        if character.isalnum():
            characters.append(character)
        elif character in ("-", "_", "."):
            characters.append(character)
        else:
            characters.append("-")

    slug = "".join(characters).strip("-_.")
    return slug or "value"
