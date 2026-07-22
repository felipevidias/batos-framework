from .base import BackendUnavailableError, TreeBackend
from .native import NativeBackend


def get_backend(name: str = "auto") -> TreeBackend:
    normalized = name.strip().lower()
    if normalized == "native":
        return NativeBackend()
    if normalized == "higra":
        from .higra import HigraBackend

        return HigraBackend()
    if normalized == "auto":
        try:
            from .higra import HigraBackend

            return HigraBackend()
        except BackendUnavailableError:
            return NativeBackend()
    raise ValueError(f"Unknown backend: {name!r}")


__all__ = ["BackendUnavailableError", "TreeBackend", "NativeBackend", "get_backend"]
