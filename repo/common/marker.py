import os
import pathlib
import sys
from typing import Optional

SERVICE_NAME = "com.demo.keygen.marker"
MARKER_FILENAME = "offline_keygen.marker"


def _marker_path() -> pathlib.Path:
    home = pathlib.Path.home()
    if sys.platform.startswith("win"):
        base = pathlib.Path(os.environ.get("APPDATA", home))
    elif sys.platform == "darwin":
        base = home / "Library" / "Application Support"
    else:
        base = pathlib.Path(os.environ.get("XDG_DATA_HOME", home / ".local" / "share"))
    return base / "offline_license_demo" / MARKER_FILENAME


def _write_file_marker() -> bool:
    path = _marker_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("marked", encoding="utf-8")
        return True
    except Exception:
        return False


def _read_file_marker() -> bool:
    path = _marker_path()
    try:
        return path.exists()
    except Exception:
        return False


def _dpapi_available() -> bool:
    return sys.platform.startswith("win")


def _dpapi_encrypt(data: bytes) -> Optional[bytes]:
    if not _dpapi_available():
        return None
    try:
        import ctypes
        from ctypes import wintypes
    except Exception:
        return None

    class DATA_BLOB(ctypes.Structure):
        _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_byte))]

    crypt32 = ctypes.windll.crypt32
    kernel32 = ctypes.windll.kernel32

    blob_in = DATA_BLOB(len(data), ctypes.cast(ctypes.create_string_buffer(data), ctypes.POINTER(ctypes.c_byte)))
    blob_out = DATA_BLOB()
    if crypt32.CryptProtectData(ctypes.byref(blob_in), None, None, None, None, 0, ctypes.byref(blob_out)):
        try:
            buffer = ctypes.string_at(blob_out.pbData, blob_out.cbData)
            return buffer
        finally:
            kernel32.LocalFree(blob_out.pbData)
    return None


def _dpapi_decrypt(data: bytes) -> Optional[bytes]:
    if not _dpapi_available():
        return None
    try:
        import ctypes
        from ctypes import wintypes
    except Exception:
        return None

    class DATA_BLOB(ctypes.Structure):
        _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_byte))]

    crypt32 = ctypes.windll.crypt32
    kernel32 = ctypes.windll.kernel32

    blob_in = DATA_BLOB(len(data), ctypes.cast(ctypes.create_string_buffer(data), ctypes.POINTER(ctypes.c_byte)))
    blob_out = DATA_BLOB()
    if crypt32.CryptUnprotectData(ctypes.byref(blob_in), None, None, None, None, 0, ctypes.byref(blob_out)):
        try:
            buffer = ctypes.string_at(blob_out.pbData, blob_out.cbData)
            return buffer
        finally:
            kernel32.LocalFree(blob_out.pbData)
    return None


def _dpapi_write_marker() -> bool:
    payload = b"offline-marker"
    encrypted = _dpapi_encrypt(payload)
    if not encrypted:
        return False
    path = _marker_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(encrypted)
        return True
    except Exception:
        return False


def _dpapi_read_marker() -> bool:
    path = _marker_path()
    try:
        if not path.exists():
            return False
        encrypted = path.read_bytes()
    except Exception:
        return False
    decrypted = _dpapi_decrypt(encrypted)
    return decrypted == b"offline-marker"


def _keychain_write_marker() -> bool:
    if sys.platform != "darwin":
        return False
    try:
        import subprocess
        import getpass

        account = getpass.getuser()
        subprocess.check_call(
            [
                "security",
                "add-generic-password",
                "-a",
                account,
                "-s",
                SERVICE_NAME,
                "-w",
                "marked",
                "-U",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return True
    except Exception:
        return False


def _keychain_read_marker() -> bool:
    if sys.platform != "darwin":
        return False
    try:
        import subprocess

        subprocess.check_output(
            [
                "security",
                "find-generic-password",
                "-s",
                SERVICE_NAME,
                "-w",
            ],
            text=True,
            stderr=subprocess.DEVNULL,
        )
        return True
    except Exception:
        return False


def marker_exists() -> bool:
    if sys.platform.startswith("win"):
        if _dpapi_read_marker():
            return True
    if sys.platform == "darwin":
        if _keychain_read_marker():
            return True
    return _read_file_marker()


def write_marker() -> bool:
    if sys.platform.startswith("win"):
        if _dpapi_write_marker():
            return True
    if sys.platform == "darwin":
        if _keychain_write_marker():
            return True
    return _write_file_marker()
