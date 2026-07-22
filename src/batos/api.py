from __future__ import annotations

import importlib
import inspect
import os
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np


@dataclass(slots=True)
class SegmentOptions:
    preset: str = "paper"
    backend: str = "auto"
    output: str | Path | None = None
    keep_intermediates: bool = False
    overrides: Mapping[str, Any] = field(default_factory=dict)


def _resolve_callable() -> Any:
    env_target = os.environ.get("BATOS_PIPELINE_CALLABLE")
    candidates: list[tuple[str, str]] = []
    if env_target and ":" in env_target:
        candidates.append(tuple(env_target.split(":", 1)))
    candidates += [
        ("batos.pipeline", "segment"),
        ("batos.pipeline.workflow", "segment"),
        ("batos.workflow", "segment"),
        ("batos.workflows", "segment"),
        ("batos.segmentation.pipeline", "segment"),
        ("batos.segmentation", "segment"),
        ("batos.full_pipeline", "segment"),
        ("batos.cli.workflow", "run_workflow"),
        ("batos.cli.segment", "run_segment"),
    ]
    failures = []
    for module_name, attr_name in candidates:
        try:
            fn = getattr(importlib.import_module(module_name), attr_name)
            if callable(fn):
                return fn
        except Exception as exc:
            failures.append(f"{module_name}:{attr_name} -> {exc}")
    raise RuntimeError(
        "Could not locate the existing complete BA-TOS pipeline.\n"
        "Set BATOS_PIPELINE_CALLABLE='module:function'.\n\nTried:\n" + "\n".join(failures)
    )


def _call_compatible(function: Any, image: np.ndarray | str | Path, options: SegmentOptions) -> Any:
    params = set(inspect.signature(function).parameters)
    kwargs = dict(options.overrides)
    aliases = {
        "preset": options.preset,
        "backend": options.backend,
        "output": options.output,
        "out": options.output,
        "output_path": options.output,
        "keep_intermediates": options.keep_intermediates,
    }
    for key, value in aliases.items():
        if key in params and value is not None:
            kwargs.setdefault(key, value)
    for name in ("image", "input_path", "input"):
        if name in params:
            kwargs[name] = image
            return function(**kwargs)
    return function(image, **kwargs)


def segment(
    image: np.ndarray | str | Path,
    *,
    preset: str = "paper",
    backend: str = "auto",
    output: str | Path | None = None,
    keep_intermediates: bool = False,
    **overrides: Any,
) -> Any:
    """Run the single public BA-TOS pipeline."""
    options = SegmentOptions(preset, backend, output, keep_intermediates, overrides)
    return _call_compatible(_resolve_callable(), image, options)
