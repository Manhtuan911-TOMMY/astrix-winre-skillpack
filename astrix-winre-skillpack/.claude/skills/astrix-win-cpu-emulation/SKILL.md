---
name: astrix-win-cpu-emulation
version: "1.2"
category: dynamic-analysis
description: "Giả lập cục bộ và an toàn từng hàm giải mã, shellcode hoặc unpacker stub Windows bằng Unicorn Engine, Qiling hoặc Speakeasy."
---

# `astrix-win-cpu-emulation`

## 1. Khi nào kích hoạt
- Có hàm giải mã chuỗi/config, custom hash hoặc shellcode x86/x64 tự chứa (ít gọi OS API) mà viết lại thuật toán sang Python tốn thời gian.
- Muốn thực thi an toàn shellcode/dropper trên máy phân tích mà **tuyệt đối không chạy tiến trình thật**.

## 2. Quy trình cốt lõi
1. Nếu là **hàm thuần tính toán** (string decryptor, custom cipher, MBA): dùng `Unicorn` ánh xạ PE sections + vùng stack giả, nạp `RCX/RDX/R8/R9`, đặt điểm dừng tại địa chỉ `RET` và đọc thẳng buffer kết quả.
2. Nếu là **Windows Shellcode / Loader cần PEB & WinAPI**: dùng `Speakeasy` hoặc `Qiling` để giả lập sẵn `kernel32`/`ntdll`/`wininet` và thu JSON báo cáo API calls + memory dumps.
3. Luôn cài đặt `insn_count_limit` / `timeout` trong script Unicorn để chống treo vô hạn khi gặp anti-emulation loop.
4. Lưu output giải mã ra JSON/file rồi đối chiếu lại với callsite tĩnh trong IDA/Ghidra.

## 3. Luật tiết kiệm token & Evidence
- Cấm trace in từng dòng instruction (`UC_HOOK_CODE` print mọi lệnh) ra stdout — chỉ in trạng thái đầu, lỗi unmapped memory và kết quả cuối.
- Cấp phát stack căn chỉnh 16-byte chuẩn x64 Windows ABI (`RSP % 16 == 8` ngay tại đầu hàm sau lệnh `CALL`).
- Phân tách cứng **Observed** (có `VA`/`RVA`, hex, output script) / **Inferred** / **Unknown**.

## 4. Nguồn upstream liên kết
- Repos: `guelfoweb/malware-analysis-static`, `morluto/awesome-reverse-engineering`, `sjkim1127/Reversecore_MCP`.
- Tham chiếu sâu: `skills/astrix-win-cpu-emulation/references/cheatsheet.md` (chỉ đọc khi gặp ca đặc thù).
