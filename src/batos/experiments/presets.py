"""Versioned BA-TOS workflow preset registry."""

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from batos.experiments.config import load_yaml_mapping, write_yaml_mapping


@dataclass(frozen=True)
class WorkflowPreset:
    """One versioned workflow preset."""

    name: str
    version: str
    description: str
    source_path: Path
    workflow: dict[str, Any]

    @property
    def identifier(self) -> str:
        """Return a stable human-readable preset identifier."""
        return f"{self.name}@{self.version}"


def load_preset(path: str | Path) -> WorkflowPreset:
    """Load and validate a versioned preset document."""
    source_path = Path(path)
    payload = load_yaml_mapping(source_path)
    metadata = payload.get("preset")
    workflow = payload.get("workflow")

    if not isinstance(metadata, dict):
        raise ValueError(f"Preset metadata is missing in {source_path}")

    if not isinstance(workflow, dict):
        raise ValueError(f"Preset workflow is missing in {source_path}")

    name = str(metadata.get("name", "")).strip()
    version = str(metadata.get("version", "")).strip()
    description = str(metadata.get("description", "")).strip()

    if not name or not version:
        raise ValueError(
            f"Preset name and version are required in {source_path}"
        )

    return WorkflowPreset(
        name=name,
        version=version,
        description=description,
        source_path=source_path,
        workflow=dict(workflow),
    )


def list_presets(root: str | Path) -> tuple[WorkflowPreset, ...]:
    """List all valid YAML presets under a directory."""
    root_path = Path(root)

    if not root_path.is_dir():
        raise FileNotFoundError(f"Preset directory not found: {root_path}")

    presets = [
        load_preset(path)
        for path in sorted(root_path.glob("*.yaml"))
    ]

    return tuple(presets)


def resolve_preset(
    reference: str,
    root: str | Path,
) -> WorkflowPreset:
    """Resolve a preset by file path, name, or name@version."""
    candidate = Path(reference)

    if candidate.is_file():
        return load_preset(candidate)

    presets = list_presets(root)

    if "@" in reference:
        name, version = reference.split("@", 1)
        matches = [
            preset
            for preset in presets
            if preset.name == name and preset.version == version
        ]
    else:
        matches = [preset for preset in presets if preset.name == reference]

    if not matches:
        raise KeyError(f"Preset not found: {reference}")

    if len(matches) > 1:
        identifiers = ", ".join(preset.identifier for preset in matches)
        raise ValueError(
            f"Preset reference is ambiguous: {reference}. Use one of: "
            f"{identifiers}"
        )

    return matches[0]


def materialize_preset(
    preset: WorkflowPreset,
    output_path: str | Path,
) -> Path:
    """Write only the workflow section as a runnable YAML config."""
    return write_yaml_mapping(output_path, preset.workflow)
