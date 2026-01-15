import re
import subprocess
import sys
import uuid
from typing import Iterable, List, Set

_MAC_RE = re.compile(r"([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})")


def _normalize(mac: str) -> str:
    mac = mac.strip().lower().replace("-", ":")
    parts = mac.split(":")
    if len(parts) != 6:
        return ""
    try:
        return ":".join(f"{int(p, 16):02x}" for p in parts)
    except ValueError:
        return ""


def _from_uuid_getnode() -> Iterable[str]:
    node = uuid.getnode()
    if node is None:
        return []
    mac = ":".join(f"{(node >> ele) & 0xff:02x}" for ele in range(40, -1, -8))
    return [mac]


def _from_psutil() -> Iterable[str]:
    try:
        import psutil  # type: ignore
    except Exception:
        return []
    macs: List[str] = []
    for addrs in psutil.net_if_addrs().values():
        for addr in addrs:
            if getattr(addr, "family", None) is None:
                continue
            if str(addr.family).endswith("AF_LINK") or str(addr.family).endswith("AF_PACKET"):
                if addr.address:
                    macs.append(addr.address)
    return macs


def _from_netifaces() -> Iterable[str]:
    try:
        import netifaces  # type: ignore
    except Exception:
        return []
    macs: List[str] = []
    for iface in netifaces.interfaces():
        addrs = netifaces.ifaddresses(iface).get(netifaces.AF_LINK, [])
        for addr in addrs:
            mac = addr.get("addr")
            if mac:
                macs.append(mac)
    return macs


def _from_subprocess() -> Iterable[str]:
    cmds = []
    if sys.platform.startswith("win"):
        cmds.append(["getmac", "/v", "/fo", "list"])
    elif sys.platform == "darwin":
        cmds.append(["ifconfig"])
    else:
        cmds.append(["ip", "link"])
        cmds.append(["ifconfig"])
    macs: List[str] = []
    for cmd in cmds:
        try:
            output = subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL)
        except Exception:
            continue
        for match in _MAC_RE.finditer(output):
            macs.append(match.group(0))
    return macs


def get_macs() -> List[str]:
    candidates: Set[str] = set()
    for source in (
        _from_uuid_getnode,
        _from_psutil,
        _from_netifaces,
        _from_subprocess,
    ):
        try:
            for mac in source():
                normalized = _normalize(mac)
                if normalized and normalized != "00:00:00:00:00:00":
                    candidates.add(normalized)
        except Exception:
            continue
    return sorted(candidates)
