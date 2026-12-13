---
name: astrix-win-packer-unpacking
version: "1.2"
category: deobfuscation
description: "Bóc tách lớp đóng gói/crypter (UPX, ASPack, NSIS/Inno/SFX, custom stub), xác định OEP, dump memory image sạch và tái tạo IAT."
---

# `astrix-win-packer-unpacking`

## 1. Khi nào kích hoạt
- `pe_triage.py` báo `high_entropy_>=7.0`, `tiny_iat`, `rwx_section`, section tên lạ (`UPX0`, `.aspack`, `.vmp0`) hoặc installer SFX.
- Disassembler chỉ thấy stub nhỏ cấp phát vùng nhớ và nhảy đi nơi khác.

## 2. Quy trình cốt lõi
1. Phân loại packer tĩnh bằng `pe_triage.py` + `diec`: nếu chuẩn UPX chưa sửa header → `upx -d`; nếu NSIS/7z/SFX → trích archive tĩnh trước.
2. Với custom stub/crypter: ưu tiên giả lập stub bằng `astrix-win-cpu-emulation` (`Unicorn`/`Speakeasy`/`unipacker`) để dump payload mà không chạy thật.
3. Nếu phải unpack động trong VM cô lập: dùng `x64dbg-mcp` đặt BP tại `VirtualAlloc`/`VirtualProtect`/`NtAllocateVirtualMemory` + `DetectOEP` (tail jump `jmp reg` / section hop).
4. Tại OEP: gọi `DumpModule` / `PE-sieve` / `HollowsHunter` và xây lại IAT sạch bằng `Scylla`, sau đó chạy lại `pe_triage.py` trên file unpacked.

## 3. Luật tiết kiệm token & Evidence
- Không phí token decompile hàng chục hàm bên trong stub nén chuẩn — mục tiêu duy nhất là lấy payload unpacked sạch và SHA-256 của nó.
- Ghi lại `Original SHA-256 -> Unpacked SHA-256 + OEP RVA` vào `AGENTS.md`.
- Phân tách cứng **Observed** (có `VA`/`RVA`, hex, output script) / **Inferred** / **Unknown**.

## 4. Nguồn upstream liên kết
- Repos: `duty1g/x64dbg-mcp-server`, `guelfoweb/malware-analysis-static`, `zhaoxuya520/reverse-skill`.
- Tham chiếu sâu: `skills/astrix-win-packer-unpacking/references/cheatsheet.md` (chỉ đọc khi gặp ca đặc thù).
