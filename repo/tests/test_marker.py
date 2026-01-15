import pytest

from common.marker import marker_exists, write_marker


def test_marker_roundtrip():
    if marker_exists():
        pytest.skip("marker already exists on this machine")
    assert write_marker() is True
    assert marker_exists() is True
