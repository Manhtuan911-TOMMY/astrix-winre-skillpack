---
name: astrix-win-yara-sigma-rules
version: "1.2"
category: malware-forensics
description: "Thiết kế luật phát hiện phòng thủ chất lượng cao cho Windows: luật YARA bền vững theo opcode/cấu trúc và luật Sigma/Sysmon."
---

# `astrix-win-yara-sigma-rules`

## 1. Khi nào kích hoạt
- Sau khi hoàn tất dịch ngược mẫu mã độc/công cụ và cần bàn giao luật phát hiện tĩnh (YARA) hoặc phát hiện hành vi (Sigma/Sysmon).
- Rà soát và nâng cấp luật YARA yếu (chỉ bắt chuỗi dễ đổi) sang luật bắt chuỗi lệnh opcode & hằng số thuật toán.

## 2. Quy trình cốt lõi
1. Chọn đặc trưng phân biệt cao và khó thay đổi của mẫu: chuỗi byte hàm giải mã (wildcard hóa thanh ghi/offset biến động bằng `?` hoặc `[2-6]`), custom S-Box/magic, cấu trúc config.
2. Thiết kế `condition` YARA chặt và nhanh: luôn mở đầu bằng `uint16(0) == 0x5A4D and filesize < ...`, kết hợp ít nhất 2 nhóm tín hiệu (`$code_*` và `$cfg_*`).
3. Loại bỏ hoàn toàn chuỗi CRT của MSVC/Go/Rust chuẩn, tên WinAPI thông dụng hoặc đường dẫn thư viện mã nguồn mở dễ gây False Positive.
4. Viết luật **Sigma** (ánh xạ Sysmon Event ID `1 ProcessCreate`, `3 NetworkConnect`, `7 ImageLoaded`, `8 CreateRemoteThread`, `11 FileCreate`, `13 RegistryEvent`) khớp hành vi đã xác minh.

## 3. Luật tiết kiệm token & Evidence
- Kiểm chứng cú pháp và quét thử luật YARA trên mẫu đích (và tệp sạch trong `System32` nếu dùng Python/yara-cli) trước khi bàn giao.
- Ghi đầy đủ metadata luật: `author`, `date`, `description`, `sha256` mẫu tham chiếu.
- Phân tách cứng **Observed** (có `VA`/`RVA`, hex, output script) / **Inferred** / **Unknown**.

## 4. Nguồn upstream liên kết
- Repos: `trailofbits/skills`, `guelfoweb/malware-analysis-static`, `mandiant/capa`.
- Tham chiếu sâu: `skills/astrix-win-yara-sigma-rules/references/cheatsheet.md` (chỉ đọc khi gặp ca đặc thù).
