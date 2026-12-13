#!/usr/bin/env python3
# skills/astrix-win-python-re-offload/scripts/py_quick_scan.py
"""Fast Python-First static scanner for crypto constants, RC4/S-Box, embedded payloads, and high-signal strings (JSON <= 40 lines)."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import sys
from pathlib import Path

CRYPTO_SIGNATURES: list[tuple[str, bytes]] = [
    ("AES_Forward_SBox", bytes.fromhex("637c777bf26b6fc53001672bfed7ab76")),
    ("AES_Inverse_SBox", bytes.fromhex("52096ad53036a538bf40a39e81f3d7fb")),
    ("RC4_Identity_SBox", bytes(range(32))),
    ("ChaCha20_Sigma", b"expand 32-byte k"),
    ("Salsa20_Tau", b"expand 16-byte k"),
    ("SHA256_Init_LE", bytes.fromhex("67e6096a85ae67bb72f36e3c3af54fa5")),
    ("MD5_SHA1_Init_LE", bytes.fromhex("0123456789abcdeffedcba9876543210")),
    ("TEA_XTEA_Delta_LE", bytes.fromhex("b979379e")),
    ("CRC32_Poly_EDB88320", bytes.fromhex("2083b8ed")),
    ("Zstd_Frame_Magic", bytes.fromhex("28b52ffd")),
    ("Zlib_Header_789C", bytes.fromhex("789cda")),
]

RC4_API_MARKERS: list[tuple[str, bytes]] = [
    ("Advapi_RC4_SysFunc032", b"SystemFunction032"),
    ("Advapi_RC4_SysFunc033", b"SystemFunction033"),
]

URL_RE = re.compile(rb"https?://[A-Za-z0-9._~:/?#\[\]@!$&'()*+,;=%-]{6,120}")
IPV4_RE = re.compile(rb"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b")
PDB_RE = re.compile(rb"[A-Za-z]:\\[ -~]{3,140}\.pdb", re.IGNORECASE)
REG_RE = re.compile(
    rb"(?:HKLM|HKCU|HKEY_LOCAL_MACHINE|HKEY_CURRENT_USER|SOFTWARE\\Microsoft\\Windows\\CurrentVersion)[\\A-Za-z0-9_ .-]{4,110}",
    re.IGNORECASE,
)
PIPE_RE = re.compile(rb"\\\\\.\\pipe\\[A-Za-z0-9_.-]{2,64}", re.IGNORECASE)
SENSITIVE_APIS = (
    b"VirtualAllocEx",
    b"WriteProcessMemory",
    b"CreateRemoteThread",
    b"NtAllocateVirtualMemory",
    b"NtCreateThreadEx",
    b"LdrLoadDll",
    b"BCryptDecrypt",
    b"CryptDecrypt",
    b"SystemFunction032",
    b"WinHttpOpen",
    b"InternetOpenUrl",
    b"IsDebuggerPresent",
    b"NtQueryInformationProcess",
    b"RtlDecompressBuffer",
)


def find_embedded_pes(buf: bytes) -> list[str]:
    hits: list[str] = []
    pos = 2
    while len(hits) < 5:
        idx = buf.find(b"MZ", pos)
        if idx == -1 or idx + 0x44 > len(buf):
            break
        lfanew = struct.unpack_from("<I", buf, idx + 0x3C)[0]
        if 0x40 <= lfanew <= 0x400 and idx + lfanew + 4 <= len(buf):
            if buf[idx + lfanew : idx + lfanew + 4] == b"PE\x00\x00":
                hits.append(f"0x{idx:X}")
        pos = idx + 2
    return hits


def detect_rc4_ksa_loop(buf: bytes) -> int:
    # Common x86/x64 RC4 KSA counter init pattern: cmp reg, 100h (81 F? 00 01 00 00 or 3D 00 01 00 00)
    m = re.search(rb"(?:\x81[\xf8-\xff]|\x3d)\x00\x01\x00\x00", buf)
    return m.start() if m else -1


def extract_utf16_ascii_projection(buf: bytes, max_bytes: int = 4_000_000) -> bytes:
    sample = buf[:max_bytes]
    runs = re.findall(rb"(?:[ -~]\x00){5,140}", sample)
    return b"\n".join(r[::2] for r in runs[:4000])


def quick_scan(path: Path) -> dict:
    buf = path.read_bytes()
    sha256 = hashlib.sha256(buf).hexdigest()
    u16_proj = extract_utf16_ascii_projection(buf)
    combined = buf + b"\n" + u16_proj

    crypto_hits: list[str] = []
    for label, pat in CRYPTO_SIGNATURES + RC4_API_MARKERS:
        off = buf.find(pat)
        if off != -1:
            crypto_hits.append(f"{label}@0x{off:X}")
    rc4_off = detect_rc4_ksa_loop(buf)
    if rc4_off != -1:
        crypto_hits.append(f"RC4_KSA_Cmp256_Heuristic@0x{rc4_off:X}")

    def uniq(matches: list[bytes], cap: int = 6) -> list[str]:
        seen: list[str] = []
        for m in matches:
            s = m.decode("ascii", errors="ignore").strip()
            if s and s not in seen:
                seen.append(s)
            if len(seen) >= cap:
                break
        return seen

    urls = uniq(URL_RE.findall(combined), 6)
    ips = [
        ip
        for ip in uniq(IPV4_RE.findall(combined), 8)
        if not ip.startswith(("0.", "127.0.0.", "6.0.0.", "1.0.0."))
    ][:5]
    pdbs = uniq(PDB_RE.findall(combined), 3)
    regs = uniq(REG_RE.findall(combined), 5)
    pipes = uniq(PIPE_RE.findall(combined), 4)
    apis = [a.decode("ascii") for a in SENSITIVE_APIS if a in combined][:10]
    embedded_pes = find_embedded_pes(buf)

    return {
        "file": path.name,
        "size": len(buf),
        "sha256": sha256,
        "crypto_and_magic_hits": crypto_hits[:10],
        "embedded_pe_offsets": embedded_pes,
        "pdb_paths": pdbs,
        "urls": urls,
        "ipv4_candidates": ips,
        "registry_keys": regs,
        "named_pipes": pipes,
        "sensitive_apis": apis,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Python-First binary quick scanner (JSON <= 40 lines)")
    ap.add_argument("binary", type=Path, help="Target binary file to scan")
    args = ap.parse_args()
    if not args.binary.is_file():
        print(json.dumps({"error": f"File not found: {args.binary}"}))
        return 1
    res = quick_scan(args.binary)
    lines = ["{"]
    items = list(res.items())
    for idx, (k, v) in enumerate(items):
        comma = "," if idx + 1 < len(items) else ""
        lines.append(f'  "{k}": {json.dumps(v, ensure_ascii=False)}{comma}')
    lines.append("}")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
