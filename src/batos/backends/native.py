import importlib
from typing import Any

from .base import BackendUnavailableError, TreeBackend


class NativeBackend(TreeBackend):
    name = "native"

    def tree_of_shapes(self, image: Any, **kwargs: Any) -> Any:
        candidates = [
            ("batos.trees", "tree_of_shapes"),
            ("batos.trees.tos", "tree_of_shapes"),
            ("batos.trees.tos", "compute_tree_of_shapes"),
            ("batos.tos", "tree_of_shapes"),
        ]
        failures = []
        for module_name, function_name in candidates:
            try:
                return getattr(importlib.import_module(module_name), function_name)(image, **kwargs)
            except Exception as exc:
                failures.append(f"{module_name}:{function_name} -> {exc}")
        raise BackendUnavailableError(
            "Native Tree of Shapes implementation not found.\n" + "\n".join(failures)
        )
