import batos


def test_public_api_exposes_only_unified_entrypoint():
    assert callable(batos.segment)
    assert "segment" in batos.__all__
    assert all("ls" not in name.lower() for name in batos.__all__)
