#!/usr/bin/env python3
# skills/astrix-win-pe-triage/scripts/pe_triage.py
"""Pure-stdlib Windows PE32/PE32+ static triage emitting compact JSON (<= 40 lines)."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import struct
import sys
from pathlib import Path

MACHINE_MAP = {0x014C: "x86", 0x8664: "x64", 0xAA64: "ARM64", 0x01C4: "ARMv7"}
SUBSYSTEM_MAP = {
    1: "NATIVE_SYS",
    2: "WINDOWS_GUI",
    3: "WINDOWS_CUI",
    9: "WINCE_GUI",
    10: "EFI_APP",
}


def shannon_entropy(data: bytes) -> float:
    if not data:
        return 0.0
    length = len(data)
    counts = [0] * 256
    for b in data:
        counts[b] += 1
    ent = 0.0
    for c in counts:
        if c:
            p = c / length
            ent -= p * math.log2(p)
    return round(ent, 3)


def rva_to_offset(rva: int, sections: list[tuple]) -> int | None:
    for _, vaddr, vsize, raw_ptr, raw_size, _ in sections:
        span = max(vsize, raw_size)
        if vaddr <= rva < vaddr + span:
            off = raw_ptr + (rva - vaddr)
            if 0 <= off:
                return off
    return None


def read_cstr(buf: bytes, off: int | None, limit: int = 96) -> str:
    if off is None or off < 0 or off >= len(buf):
        return ""
    end = buf.find(b"\x00", off, off + limit)
    raw = buf[off : (end if end != -1 else off + limit)]
    return raw.decode("ascii", errors="replace")


def parse_rich_header(buf: bytes, lfanew: int) -> dict:
    region = buf[0x80 : min(lfanew, len(buf))]
    idx = region.find(b"Rich")
    if idx == -1 or idx + 8 > len(region):
        return {"present": False}
    xor_key = struct.unpack_from("<I", region, idx + 4)[0]
    dans_tag = struct.pack("<I", 0x536E6144 ^ xor_key)
    start = region.find(dans_tag)
    entries = max(0, (idx - (start + 16)) // 8) if start != -1 else 0
    return {"present": True, "xor_key": f"0x{xor_key:08X}", "entries": entries}


def triage_pe(path: Path) -> dict:
    buf = path.read_bytes()
    sha256 = hashlib.sha256(buf).hexdigest()
    size = len(buf)
    if size < 0x40 or buf[:2] != b"MZ":
        return {"file": path.name, "size": size, "sha256": sha256, "valid_pe": False}

    lfanew = struct.unpack_from("<I", buf, 0x3C)[0]
    if lfanew + 24 > size or buf[lfanew : lfanew + 4] != b"PE\x00\x00":
        return {"file": path.name, "size": size, "sha256": sha256, "valid_pe": False}

    machine, num_sec, ts, _, _, opt_size, chars = struct.unpack_from("<HHIIIHH", buf, lfanew + 4)
    opt_off = lfanew + 24
    magic = struct.unpack_from("<H", buf, opt_off)[0]
    is_64 = magic == 0x20B
    pe_format = "PE32+" if is_64 else ("PE32" if magic == 0x10B else f"0x{magic:X}")

    ep_rva = struct.unpack_from("<I", buf, opt_off + 16)[0]
    image_base = (
        struct.unpack_from("<Q", buf, opt_off + 24)[0]
        if is_64
        else struct.unpack_from("<I", buf, opt_off + 28)[0]
    )
    subsystem = struct.unpack_from("<H", buf, opt_off + 68)[0]
    dd_off = opt_off + (112 if is_64 else 96)
    num_rva = struct.unpack_from("<I", buf, dd_off - 4)[0]
    num_rva = min(num_rva, 16)

    dirs: list[tuple[int, int]] = []
    for i in range(16):
        if i < num_rva and dd_off + i * 8 + 8 <= size:
            dirs.append(struct.unpack_from("<II", buf, dd_off + i * 8))
        else:
            dirs.append((0, 0))

    sec_off = opt_off + opt_size
    raw_sections: list[tuple] = []
    sec_summaries: list[str] = []
    max_raw_end = 0
    flags: list[str] = []

    for i in range(num_sec):
        off = sec_off + i * 40
        if off + 40 > size:
            break
        name_raw, vsize, vaddr, rsize, rptr, _, _, _, _, schars = struct.unpack_from(
            "<8sIIIIIIHHI", buf, off
        )
        sname = name_raw.rstrip(b"\x00").decode("ascii", errors="replace") or f"sec{i}"
        chunk = buf[rptr : min(rptr + rsize, size)] if rptr < size and rsize > 0 else b""
        ent = shannon_entropy(chunk)
        rwx = "".join(
            [
                "R" if schars & 0x40000000 else "-",
                "W" if schars & 0x80000000 else "-",
                "X" if schars & 0x20000000 else "-",
            ]
        )
        if "W" in rwx and "X" in rwx and "rwx_section" not in flags:
            flags.append("rwx_section")
        if ent >= 7.0 and "high_entropy_>=7.0" not in flags:
            flags.append("high_entropy_>=7.0")
        raw_sections.append((sname, vaddr, vsize, rptr, rsize, schars))
        sec_summaries.append(f"{sname}@0x{vaddr:X}(sz=0x{rsize:X},ent={ent},{rwx})")
        max_raw_end = max(max_raw_end, rptr + rsize)

    # Imports summary
    imp_rva, _ = dirs[1]
    dlls: list[str] = []
    imp_funcs: list[str] = []
    imp_total = 0
    if imp_rva:
        imp_off = rva_to_offset(imp_rva, raw_sections)
        while imp_off is not None and imp_off + 20 <= size:
            ilt, _, _, name_rva, ft = struct.unpack_from("<IIIII", buf, imp_off)
            if not ilt and not name_rva and not ft:
                break
            dname = read_cstr(buf, rva_to_offset(name_rva, raw_sections))
            if dname:
                dlls.append(dname)
            thunk_rva = ilt or ft
            toff = rva_to_offset(thunk_rva, raw_sections)
            step = 8 if is_64 else 4
            ord_mask = 1 << (63 if is_64 else 31)
            guard = 0
            while toff is not None and toff + step <= size and guard < 2048:
                val = struct.unpack_from("<Q" if is_64 else "<I", buf, toff)[0]
                if val == 0:
                    break
                imp_total += 1
                if not (val & ord_mask) and len(imp_funcs) < 8:
                    fn = read_cstr(buf, (rva_to_offset(val & 0x7FFFFFFF, raw_sections) or -1) + 2)
                    if fn:
                        imp_funcs.append(f"{dname}!{fn}")
                toff += step
                guard += 1
            imp_off += 20

    if imp_total < 8 and dirs[14][0] == 0:
        flags.append("tiny_iat")

    # Exports summary
    exp_rva, _ = dirs[0]
    exp_count = 0
    exp_sample: list[str] = []
    if exp_rva:
        eoff = rva_to_offset(exp_rva, raw_sections)
        if eoff is not None and eoff + 40 <= size:
            _, _, _, _, _, num_funcs, num_names, _, names_rva, _ = struct.unpack_from(
                "<IIIIIIIIII", buf, eoff
            )
            exp_count = num_funcs
            noff = rva_to_offset(names_rva, raw_sections)
            for i in range(min(num_names, 6)):
                if noff is not None and noff + (i + 1) * 4 <= size:
                    nrva = struct.unpack_from("<I", buf, noff + i * 4)[0]
                    en = read_cstr(buf, rva_to_offset(nrva, raw_sections))
                    if en:
                        exp_sample.append(en)

    # TLS callbacks
    tls_rva, _ = dirs[9]
    tls_cbs: list[str] = []
    if tls_rva:
        toff = rva_to_offset(tls_rva, raw_sections)
        if toff is not None and toff + (40 if is_64 else 24) <= size:
            cb_va = struct.unpack_from("<Q" if is_64 else "<I", buf, toff + (24 if is_64 else 12))[0]
            if cb_va > image_base:
                cb_off = rva_to_offset(cb_va - image_base, raw_sections)
                step = 8 if is_64 else 4
                for i in range(4):
                    if cb_off is not None and cb_off + (i + 1) * step <= size:
                        fn_va = struct.unpack_from("<Q" if is_64 else "<I", buf, cb_off + i * step)[0]
                        if fn_va == 0:
                            break
                        tls_cbs.append(f"0x{fn_va:X}")
        flags.append("has_tls")

    has_clr = dirs[14][0] != 0
    if has_clr:
        flags.append("dotnet_clr")
    has_sig = dirs[4][0] != 0
    overlay_sz = max(0, size - max_raw_end) if max_raw_end else 0
    if overlay_sz > 0:
        flags.append("has_overlay")

    kind = "SYS" if subsystem == 1 else ("DLL" if (chars & 0x2000) else "EXE")
    rich = parse_rich_header(buf, lfanew)

    return {
        "file": path.name,
        "size": size,
        "sha256": sha256,
        "format": f"{pe_format} {MACHINE_MAP.get(machine, hex(machine))} {kind}",
        "subsystem": SUBSYSTEM_MAP.get(subsystem, str(subsystem)),
        "image_base": f"0x{image_base:X}",
        "entrypoint_rva": f"0x{ep_rva:X}",
        "timestamp_utc": ts,
        "rich_header": rich,
        "authenticode_present": has_sig,
        "dotnet_clr": has_clr,
        "tls_callbacks": tls_cbs,
        "overlay_bytes": overlay_sz,
        "sections_count": len(sec_summaries),
        "sections": sec_summaries[:10],
        "imports": {"dll_count": len(dlls), "func_count": imp_total, "dlls": dlls[:8], "sample": imp_funcs},
        "exports": {"count": exp_count, "sample": exp_sample},
        "flags": flags,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Compact Windows PE32/PE32+ static triage (JSON <= 40 lines)")
    ap.add_argument("binary", type=Path, help="Path to .exe / .dll / .sys")
    args = ap.parse_args()
    if not args.binary.is_file():
        print(json.dumps({"error": f"File not found: {args.binary}"}))
        return 1
    report = triage_pe(args.binary)
    # Emit compact structured JSON strictly <= 40 lines
    lines = ["{"]
    items = list(report.items())
    for idx, (k, v) in enumerate(items):
        comma = "," if idx + 1 < len(items) else ""
        lines.append(f'  "{k}": {json.dumps(v, ensure_ascii=False)}{comma}')
    lines.append("}")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
