from abc import ABC, abstractmethod
from typing import Any


class TreeBackend(ABC):
    name: str

    @abstractmethod
    def tree_of_shapes(self, image: Any, **kwargs: Any) -> Any:
        raise NotImplementedError


class BackendUnavailableError(RuntimeError):
    pass
