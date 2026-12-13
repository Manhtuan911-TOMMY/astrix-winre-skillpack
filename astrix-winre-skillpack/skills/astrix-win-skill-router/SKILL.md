---
name: astrix-win-skill-router
version: "1.2"
category: orchestration
description: "Bộ định tuyến trung tâm phân loại tệp nhị phân Windows (.exe/.dll/.sys), xác định runtime/packer và ghép luồng skill tối ưu."
---

# `astrix-win-skill-router`

## 1. Khi nào kích hoạt
- Khởi đầu mọi phiên dịch ngược tệp nhị phân Windows (`.exe`, `.dll`, `.sys`, `.ocx`, `.cpl`, dump).
- Cần chọn nhanh Luồng A (Native/Pack), Luồng B (Đa Runtime), Luồng C (DLL/COM/Driver) hoặc Luồng D (Malware).

## 2. Quy trình cốt lõi
1. Chạy `python skills/astrix-win-pe-triage/scripts/pe_triage.py <file>` + `py_quick_scan.py <file>` lấy JSON ≤ 40 dòng.
2. Phân nhánh theo tín hiệu: `dotnet_clr=true` → `dotnet-clr-re`; `GameAssembly.dll` → `unity-il2cpp-win`; `pclntab`/Rust mangling → `go-rust-re`; `MEI`/`app.asar` → `python-electron-re`.
3. Nếu `format` là `SYS` → `driver-sys-analysis`; `DLL`/COM/RPC → `dll-com-internals`; `high_entropy_>=7.0` hoặc `tiny_iat` → `packer-unpacking` + `cpu-emulation`.
4. Chỉ Lazy-Load tối đa 1–2 `SKILL.md` cho pha hiện tại; ghi kế hoạch chặng vào `AGENTS.md` nếu mẫu > 5MB.

## 3. Luật tiết kiệm token & Evidence
- Cấm nạp đồng loạt > 2 `SKILL.md` vào ngữ cảnh trong cùng một pha.
- Luôn ưu tiên script Python cục bộ / `Reversecore_MCP` (`tiered`, `summary`) trước khi mở IDA/Ghidra.
- Phân tách cứng **Observed** (có `VA`/`RVA`, hex, output script) / **Inferred** / **Unknown**.

## 4. Nguồn upstream liên kết
- Repos: `morluto/rea`, `zhaoxuya520/reverse-skill`, `EncidXVII/claude-reverse-engineering-skill`.
- Tham chiếu sâu: `skills/astrix-win-skill-router/references/cheatsheet.md` (chỉ đọc khi gặp ca đặc thù).
