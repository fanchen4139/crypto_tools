from dataclasses import dataclass
from typing import List, TypedDict


@dataclass(frozen=True)
class LicensePayload:
    license_id: str
    issued_at: str
    expires_at: str
    fingerprints: List[str]
    product: str
    issuer: str


class ProofDict(TypedDict):
    type: str
    value_b64: str


class LicenseFile(TypedDict):
    payload: dict
    proof: ProofDict
