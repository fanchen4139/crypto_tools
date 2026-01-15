import uuid

from client_verifier.verify import STATUS_OK, verify_license
from common.fingerprint.fingerprint import collect_fingerprints
from common.license_codec import save_license
from common.proof import generate_proof
from common.timeutil import plus_days, to_iso, utc_now


def test_license_flow(tmp_path):
    issued = utc_now()
    payload = {
        "license_id": str(uuid.uuid4()),
        "issued_at": to_iso(issued),
        "expires_at": to_iso(plus_days(issued, 365)),
        "fingerprints": collect_fingerprints(),
        "product": "demo",
        "issuer": "offline-keygen",
    }
    license_file = {
        "payload": payload,
        "proof": {"type": "HMAC-SHA256", "value_b64": generate_proof(payload)},
    }
    path = tmp_path / "license.lic"
    save_license(str(path), license_file)

    result = verify_license(str(path))
    assert result["status"] == STATUS_OK
