import base64
import json
from typing import Any, Dict


def encode_json_b64(data: Any) -> str:
    raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
    return base64.urlsafe_b64encode(raw).decode("utf-8")


def decode_json_b64(value: str) -> Any:
    raw = base64.urlsafe_b64decode(value.encode("utf-8"))
    return json.loads(raw.decode("utf-8"))


def load_license(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def save_license(path: str, data: Dict[str, Any]) -> None:
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2)
