import base64
import hashlib
import hmac
import os
from typing import Any

from common.canonical import canonical_json

DEFAULT_KEY = "demo-offline-key"


def _hmac_key() -> bytes:
    return os.environ.get("OFFLINE_HMAC_KEY", DEFAULT_KEY).encode("utf-8")


def generate_proof(payload: Any) -> str:
    message = canonical_json(payload).encode("utf-8")
    digest = hmac.new(_hmac_key(), message, hashlib.sha256).digest()
    return base64.urlsafe_b64encode(digest).decode("utf-8")


def verify_proof(payload: Any, value_b64: str) -> bool:
    expected = generate_proof(payload)
    try:
        return hmac.compare_digest(expected, value_b64)
    except Exception:
        return False
