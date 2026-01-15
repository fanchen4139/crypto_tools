from __future__ import annotations

from datetime import datetime, timezone
from typing import Dict, List

from common.fingerprint.fingerprint import collect_fingerprints
from common.license_codec import load_license
from common.proof import verify_proof


STATUS_OK = "OK"
STATUS_INVALID_PROOF = "INVALID_PROOF"
STATUS_EXPIRED = "EXPIRED"
STATUS_NOT_THIS_MACHINE = "NOT_THIS_MACHINE"


def _parse_time(value: str) -> datetime:
    return datetime.fromisoformat(value).astimezone(timezone.utc)


def verify_license(path: str) -> Dict[str, object]:
    license_data = load_license(path)
    payload = license_data.get("payload", {})
    proof = license_data.get("proof", {})

    if not verify_proof(payload, proof.get("value_b64", "")):
        return {"status": STATUS_INVALID_PROOF}

    expires_at = _parse_time(payload.get("expires_at", "1970-01-01T00:00:00+00:00"))
    now = datetime.now(timezone.utc)
    if expires_at < now:
        return {"status": STATUS_EXPIRED}

    current_fingerprints: List[str] = collect_fingerprints()
    payload_fps = set(payload.get("fingerprints", []))
    if not payload_fps.intersection(current_fingerprints):
        return {
            "status": STATUS_NOT_THIS_MACHINE,
            "current_fingerprints": current_fingerprints,
        }

    return {"status": STATUS_OK}
