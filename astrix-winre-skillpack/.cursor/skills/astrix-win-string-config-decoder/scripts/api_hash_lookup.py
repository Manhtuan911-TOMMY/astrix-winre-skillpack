#!/usr/bin/env python3
# skills/astrix-win-string-config-decoder/scripts/api_hash_lookup.py
"""Compute and resolve WinAPI dynamic hashes (ROR13, CRC32, DJB2, FNV-1a)."""

from __future__ import annotations

import argparse
import json
import struct
import sys
import zlib
from pathlib import Path

COMMON_WINAPIS: dict[str, list[str]] = {
    "kernel32.dll": [
        "LoadLibraryA", "LoadLibraryW", "LoadLibraryExA", "LoadLibraryExW", "GetProcAddress",
        "GetModuleHandleA", "GetModuleHandleW", "VirtualAlloc", "VirtualAllocEx", "VirtualProtect",
        "VirtualProtectEx", "VirtualFree", "WriteProcessMemory", "ReadProcessMemory",
        "CreateThread", "CreateRemoteThread", "CreateRemoteThreadEx", "OpenProcess", "OpenThread",
        "ResumeThread", "SuspendThread", "GetThreadContext", "SetThreadContext", "QueueUserAPC",
        "CreateProcessA", "CreateProcessW", "WinExec", "CreateToolhelp32Snapshot",
        "Process32FirstW", "Process32NextW", "Module32FirstW", "Module32NextW",
        "IsDebuggerPresent", "CheckRemoteDebuggerPresent", "OutputDebugStringA",
        "CreateFileA", "CreateFileW", "ReadFile", "WriteFile", "DeleteFileW", "CloseHandle",
        "CreateMutexA", "CreateMutexW", "OpenMutexW", "CreateNamedPipeW", "ConnectNamedPipe",
        "Sleep", "GetTickCount", "QueryPerformanceCounter", "GetSystemInfo", "GetTempPathW",
    ],
    "ntdll.dll": [
        "LdrLoadDll", "LdrGetProcedureAddress", "NtAllocateVirtualMemory", "NtProtectVirtualMemory",
        "NtWriteVirtualMemory", "NtReadVirtualMemory", "NtCreateThreadEx", "NtMapViewOfSection",
        "NtCreateSection", "NtUnmapViewOfSection", "NtOpenProcess", "NtQueryInformationProcess",
        "NtQuerySystemInformation", "NtSetInformationThread", "NtDelayExecution", "NtClose",
        "NtResumeThread", "NtQueueApcThread", "RtlDecompressBuffer", "RtlCompressBuffer",
        "RtlMoveMemory", "RtlZeroMemory", "RtlAddVectoredExceptionHandler", "EtwEventWrite",
        "AmsiScanBuffer",
    ],
    "advapi32.dll": [
        "OpenProcessToken", "AdjustTokenPrivileges", "LookupPrivilegeValueW",
        "RegOpenKeyExA", "RegOpenKeyExW", "RegSetValueExA", "RegSetValueExW", "RegQueryValueExW",
        "RegCreateKeyExW", "CreateServiceW", "OpenSCManagerW", "StartServiceW",
        "CryptAcquireContextA", "CryptAcquireContextW", "CryptCreateHash", "CryptHashData",
        "CryptDeriveKey", "CryptDecrypt", "CryptEncrypt", "CryptReleaseContext",
    ],
    "bcrypt.dll": [
        "BCryptOpenAlgorithmProvider", "BCryptGenerateSymmetricKey", "BCryptDecrypt",
        "BCryptEncrypt", "BCryptCreateHash", "BCryptHashData", "BCryptFinishHash", "BCryptGenRandom",
    ],
    "winhttp.dll": [
        "WinHttpOpen", "WinHttpConnect", "WinHttpOpenRequest", "WinHttpSendRequest",
        "WinHttpReceiveResponse", "WinHttpReadData", "WinHttpQueryDataAvailable", "WinHttpSetOption",
    ],
    "wininet.dll": [
        "InternetOpenA", "InternetOpenW", "InternetConnectA", "InternetConnectW",
        "HttpOpenRequestA", "HttpOpenRequestW", "HttpSendRequestA", "HttpSendRequestW",
        "InternetOpenUrlA", "InternetOpenUrlW", "InternetReadFile", "InternetCloseHandle",
    ],
    "ws2_32.dll": [
        "WSAStartup", "WSASocketA", "WSASocketW", "socket", "connect", "bind", "listen",
        "accept", "send", "recv", "closesocket", "getaddrinfo",
    ],
    "user32.dll": [
        "MessageBoxA", "MessageBoxW", "SetWindowsHookExA", "SetWindowsHookExW",
        "GetAsyncKeyState", "FindWindowA", "FindWindowW", "GetForegroundWindow",
    ],
}


def ror32(val: int, bits: int) -> int:
    return ((val >> bits) | (val << (32 - bits))) & 0xFFFFFFFF


def hash_ror13(text: str) -> int:
    h = 0
    for ch in text.encode("ascii", errors="ignore"):
        h = (ror32(h, 13) + ch) & 0xFFFFFFFF
    return h


def hash_msf_ror13(dll_name: str, api_name: str) -> int:
    mod_u16 = (dll_name.upper() + "\x00").encode("utf-16le")
    mh = 0
    for b in mod_u16:
        mh = (ror32(mh, 13) + b) & 0xFFFFFFFF
    fh = 0
    for b in api_name.encode("ascii", errors="ignore") + b"\x00":
        fh = (ror32(fh, 13) + b) & 0xFFFFFFFF
    return (mh + fh) & 0xFFFFFFFF


def hash_crc32(text: str) -> int:
    return zlib.crc32(text.encode("ascii", errors="ignore")) & 0xFFFFFFFF


def hash_djb2(text: str) -> int:
    h = 5381
    for ch in text.encode("ascii", errors="ignore"):
        h = (((h << 5) + h) + ch) & 0xFFFFFFFF
    return h


def hash_fnv1a32(text: str) -> int:
    h = 0x811C9DC5
    for ch in text.encode("ascii", errors="ignore"):
        h = ((h ^ ch) * 0x01000193) & 0xFFFFFFFF
    return h


def compute_all(dll: str, api: str) -> dict[str, str]:
    return {
        "ror13": f"0x{hash_ror13(api):08X}",
        "msf_ror13": f"0x{hash_msf_ror13(dll, api):08X}",
        "crc32": f"0x{hash_crc32(api):08X}",
        "djb2": f"0x{hash_djb2(api):08X}",
        "djb2_lower": f"0x{hash_djb2(api.lower()):08X}",
        "fnv1a32": f"0x{hash_fnv1a32(api):08X}",
        "fnv1a32_lower": f"0x{hash_fnv1a32(api.lower()):08X}",
    }


def extract_dll_exports(dll_path: Path) -> list[str]:
    try:
        buf = dll_path.read_bytes()
        if len(buf) < 0x100 or buf[:2] != b"MZ":
            return []
        lf = struct.unpack_from("<I", buf, 0x3C)[0]
        if buf[lf : lf + 4] != b"PE\x00\x00":
            return []
        nsec = struct.unpack_from("<H", buf, lf + 6)[0]
        osz = struct.unpack_from("<H", buf, lf + 20)[0]
        opt = lf + 24
        magic = struct.unpack_from("<H", buf, opt)[0]
        dd = opt + (112 if magic == 0x20B else 96)
        exp_rva = struct.unpack_from("<I", buf, dd)[0]
        if not exp_rva:
            return []
        secs = []
        for i in range(nsec):
            so = opt + osz + i * 40
            _, vs, va, rs, rp = struct.unpack_from("<8sIIII", buf, so)
            secs.append((va, max(vs, rs), rp))

        def r2o(rva: int) -> int | None:
            for va, sp, rp in secs:
                if va <= rva < va + sp:
                    return rp + (rva - va)
            return None

        eo = r2o(exp_rva)
        if eo is None or eo + 40 > len(buf):
            return []
        nnames, names_rva = struct.unpack_from("<II", buf, eo + 24)[0:2]
        # names_rva is at eo + 32
        nnames = struct.unpack_from("<I", buf, eo + 24)[0]
        names_rva = struct.unpack_from("<I", buf, eo + 32)[0]
        no = r2o(names_rva)
        if no is None:
            return []
        out: list[str] = []
        for i in range(min(nnames, 4096)):
            nrva = struct.unpack_from("<I", buf, no + i * 4)[0]
            so = r2o(nrva)
            if so is not None and so < len(buf):
                end = buf.find(b"\x00", so, so + 96)
                if end != -1:
                    out.append(buf[so:end].decode("ascii", errors="ignore"))
        return out
    except OSError:
        return []


def main() -> int:
    ap = argparse.ArgumentParser(description="Compute & resolve WinAPI dynamic hashes")
    ap.add_argument("--api", type=str, help="Compute hashes for a specific API (e.g., VirtualAlloc)")
    ap.add_argument("--dll", type=str, default="kernel32.dll", help="DLL name or path for MSF ROR13 / export scan")
    ap.add_argument("--hash", dest="hashes", action="append", default=[], help="Target 32-bit hex hash(es) to resolve")
    ap.add_argument("--scan-system", action="store_true", help="Also scan System32 kernel32/ntdll/wininet/ws2_32")
    args = ap.parse_args()

    if args.api:
        res = {"api": f"{Path(args.dll).name}!{args.api}", "hashes": compute_all(Path(args.dll).name, args.api)}
        print(json.dumps(res, indent=2))
        return 0

    targets = {int(x, 16) & 0xFFFFFFFF for h in args.hashes for x in h.split(",") if x.strip()}
    if not targets:
        ap.print_help()
        return 0

    catalog = {k: list(v) for k, v in COMMON_WINAPIS.items()}
    dll_path = Path(args.dll)
    if dll_path.is_file():
        catalog[dll_path.name.lower()] = extract_dll_exports(dll_path)
    if args.scan_system:
        sys32 = Path(r"C:\Windows\System32")
        for d in ("kernel32.dll", "ntdll.dll", "wininet.dll", "winhttp.dll", "ws2_32.dll", "bcrypt.dll"):
            p = sys32 / d
            if p.is_file():
                catalog[d] = extract_dll_exports(p)

    matches: list[dict[str, str]] = []
    for dll_name, apis in catalog.items():
        for api in apis:
            for algo, hhex in compute_all(dll_name, api).items():
                val = int(hhex, 16)
                if val in targets:
                    matches.append({"hash": hhex, "algorithm": algo, "symbol": f"{dll_name}!{api}"})

    out = {
        "queried": [f"0x{t:08X}" for t in sorted(targets)],
        "match_count": len(matches),
        "matches": matches[:20],
    }
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
