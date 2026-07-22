from typing import Any

from .base import BackendUnavailableError, TreeBackend


class HigraBackend(TreeBackend):
    name = "higra"

    def __init__(self) -> None:
        try:
            import higra as hg
        except ImportError as exc:
            raise BackendUnavailableError(
                "Install Higra with: python -m pip install higra"
            ) from exc
        self.hg = hg

    def tree_of_shapes(self, image: Any, **kwargs: Any) -> Any:
        for name in (
            "component_tree_tree_of_shapes_image3d",
            "component_tree_tree_of_shapes_image",
        ):
            fn = getattr(self.hg, name, None)
            if fn is not None:
                return fn(image, **kwargs)
        raise BackendUnavailableError(
            "Installed Higra exposes no supported Tree of Shapes constructor."
        )
