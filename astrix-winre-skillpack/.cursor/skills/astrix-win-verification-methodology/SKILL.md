---
name: astrix-win-verification-methodology
version: "1.2"
category: verification-and-quality
description: "Kiểm chứng hằng số bitmask, chữ ký Win32/NTAPI, mã lỗi NTSTATUS, IOCTL và offset struct theo nguồn Tier-1 thay vì trí nhớ LLM."
---

# `astrix-win-verification-methodology`

## 1. Khi nào kích hoạt
- Gặp hằng số bitmask cờ hệ thống (`dwCreationDisposition`, `flProtect`, `DesiredAccess`), `NTSTATUS`, `HRESULT`, `IRP_MJ_*` hoặc undocumented NTAPI.
- Phân tích struct hệ điều hành nhạy cảm với phiên bản Windows 10 / Windows 11 (x86 vs x64).

## 2. Quy trình cốt lõi
1. Áp hệ thống phân cấp nguồn chuẩn: **Tier-1** (Microsoft Win32/WDK Headers, PE/COFF Spec, Intel/AMD SDM, PDB symbols chính thức) → **Tier-2** (`phnt`/SystemInformer headers, Geoff Chappell, Vergilius Project).
2. Dùng script Python nhỏ phân rã bitmask (ví dụ `0x001F0FFF == PROCESS_ALL_ACCESS`, `0x40 == PAGE_EXECUTE_READWRITE`) thay vì tính nhẩm.
3. Kiểm tra thứ tự tham số thực tế tại callsite (`RCX, RDX, R8, R9`) khớp với prototype header trước khi diễn giải ý nghĩa từng đối số.
4. Tránh bẫy phủ định do cắt cụt (`Truncation Fallacy`): không kết luận 'binary không có kết nối mạng' nếu mới chỉ xem bảng IAT mà chưa quét Dynamic API Hashing hoặc COM/WinRT.

## 3. Luật tiết kiệm token & Evidence
- Không bịa tên cờ hằng số Win32 hoặc thứ tự tham số `Nt*`/`Zw*` từ trí nhớ mờ.
- Ghi chú rõ phiên bản kiến trúc (`Win11 x64` vs `WoW64 x86`) khi trích dẫn offset struct kernel/PEB.
- Phân tách cứng **Observed** (có `VA`/`RVA`, hex, output script) / **Inferred** / **Unknown**.

## 4. Nguồn upstream liên kết
- Repos: `trailofbits/skills`, `EncidXVII/claude-reverse-engineering-skill`.
- Tham chiếu sâu: `skills/astrix-win-verification-methodology/references/cheatsheet.md` (chỉ đọc khi gặp ca đặc thù).
