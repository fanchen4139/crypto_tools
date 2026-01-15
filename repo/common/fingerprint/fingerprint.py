import hashlib
from typing import List

from common.canonical import canonical_json
from common.fingerprint.mac import get_macs
from common.fingerprint.machine_id import get_machine_id


def _fingerprint(machine_id: str, mac: str) -> str:
    payload = {"machine_id": machine_id, "mac": mac}
    digest = hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()
    return digest


def collect_fingerprints() -> List[str]:
    machine_id = get_machine_id()
    macs = get_macs()
    if not macs:
        macs = [""]
    fingerprints = {_fingerprint(machine_id, mac) for mac in macs}
    return sorted(fingerprints)
