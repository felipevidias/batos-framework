import pytest

from batos.backends import NativeBackend, get_backend


def test_native_backend():
    assert isinstance(get_backend("native"), NativeBackend)


def test_unknown_backend():
    with pytest.raises(ValueError):
        get_backend("unknown")
