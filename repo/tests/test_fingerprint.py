from common.fingerprint.fingerprint import collect_fingerprints


def test_collect_fingerprints():
    fingerprints = collect_fingerprints()
    assert isinstance(fingerprints, list)
    assert len(fingerprints) >= 1
