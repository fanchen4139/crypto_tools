import platform
import subprocess
import sys
from typing import Optional


def _windows_machine_guid() -> Optional[str]:
    if not sys.platform.startswith("win"):
        return None
    try:
        import winreg
    except Exception:
        return None
    try:
        with winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            r"SOFTWARE\Microsoft\Cryptography",
        ) as key:
            value, _ = winreg.QueryValueEx(key, "MachineGuid")
            return str(value)
    except Exception:
        return None


def _macos_platform_uuid() -> Optional[str]:
    if sys.platform != "darwin":
        return None
    try:
        output = subprocess.check_output(
            ["ioreg", "-rd1", "-c", "IOPlatformExpertDevice"],
            text=True,
            stderr=subprocess.DEVNULL,
        )
    except Exception:
        return None
    for line in output.splitlines():
        if "IOPlatformUUID" in line:
            parts = line.split("=")
            if len(parts) >= 2:
                return parts[1].strip().strip('"')
    return None


def get_machine_id() -> str:
    for getter in (_windows_machine_guid, _macos_platform_uuid):
        try:
            value = getter()
            if value:
                return value
        except Exception:
            continue
    return platform.node() or "unknown-machine"
