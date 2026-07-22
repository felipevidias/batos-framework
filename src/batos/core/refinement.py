from __future__ import annotations

import importlib
from dataclasses import dataclass
from typing import Any


@dataclass(slots=True)
class AdaptiveRefinementConfig:
    enabled: bool = True
    automatic: bool = True
    conservative: bool = True


def refine_instances(
    labels: Any, image: Any, *, config: AdaptiveRefinementConfig | None = None, **kwargs: Any
) -> Any:
    config = config or AdaptiveRefinementConfig()
    if not config.enabled:
        return labels
    candidates = [
        ("batos.postprocessing.local_split_auto", "local_split_auto"),
        ("batos.postprocessing.local_split_auto", "split_large_labels_auto"),
        ("batos.postprocessing.local_split", "local_split"),
        ("batos.local_split_auto", "local_split_auto"),
        ("batos.local_split", "local_split"),
    ]
    failures = []
    for module_name, function_name in candidates:
        try:
            fn = getattr(importlib.import_module(module_name), function_name)
            return fn(labels, image, **kwargs)
        except Exception as exc:
            failures.append(f"{module_name}:{function_name} -> {exc}")
    if config.conservative:
        return labels
    raise RuntimeError("Adaptive refinement implementation not found.\n" + "\n".join(failures))
