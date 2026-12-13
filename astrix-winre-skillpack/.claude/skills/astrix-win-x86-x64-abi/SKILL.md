---
name: astrix-win-x86-x64-abi
version: "1.2"
category: windows-internals
description: "Chuẩn hóa đọc hợp ngữ x86/x64 Windows ABI, shadow space, UNWIND_INFO, cấu trúc TEB/PEB, SEH/VEH và syscall NTAPI."
---

# `astrix-win-x86-x64-abi`

## 1. Khi nào kích hoạt
- Đọc hợp ngữ x86/x64 thô, sửa chữ ký hàm bị decompiler đoán sai tham số hoặc phân tích shellcode/manual-map.
- Truy vết truy cập `gs:[0x60]` / `fs:[0x30]` (PEB), SEH/VEH, `.pdata` unwinding hoặc direct/indirect syscalls.

## 2. Quy trình cốt lõi
1. Áp đúng Microsoft x64 ABI: 4 tham số đầu qua `RCX, RDX, R8, R9` (`XMM0–XMM3` cho float), tham số thứ 5 tại `[RSP+0x28]` sau 32-byte shadow space.
2. Trên x86 (32-bit), phân biệt `cdecl` (caller dọn stack), `stdcall` (`ret N` Win32 API), `fastcall` (`ECX, EDX`) và MSVC `thiscall` (`ECX = this`).
3. Giải mã truy cập TEB/PEB: x64 `gs:[0x60]` → `PEB` (`+0x18 Ldr`, `+0x02 BeingDebugged`, `+0xBC NtGlobalFlag`); x86 `fs:[0x30]` → `PEB`.
4. Kiểm tra `.pdata` (`RUNTIME_FUNCTION` + `UNWIND_INFO`) để tìm ranh giới hàm chính xác và exception handler (`__C_specific_handler`, `__CxxFrameHandler4`).

## 3. Luật tiết kiệm token & Evidence
- Không đoán mò offset struct `PEB`/`TEB`/`LDR_DATA_TABLE_ENTRY` giữa x86 và x64 — đối chiếu đúng bitness.
- Khi sửa prototype trong IDA/Ghidra, kiểm chứng lại callsite để đảm bảo không mất tham số thanh ghi.
- Phân tách cứng **Observed** (có `VA`/`RVA`, hex, output script) / **Inferred** / **Unknown**.

## 4. Nguồn upstream liên kết
- Repos: `EncidXVII/claude-reverse-engineering-skill`, `JoasASantos/REA-Prompts`, `HexRaysSA/ida-mcp`.
- Tham chiếu sâu: `skills/astrix-win-x86-x64-abi/references/cheatsheet.md` (chỉ đọc khi gặp ca đặc thù).
