---
name: astrix-win-technical-reporting
version: "1.2"
category: reporting
description: "Xuất duy nhất 1 file kết quả không sinh báo cáo thừa; chỉ xuất báo cáo gọn 1 file khi được yêu cầu tường minh, kết hợp chống ngốn token."
---

# `astrix-win-technical-reporting`

## 1. Khi nào kích hoạt
- Khi cần xuất tệp kết quả cuối (script giải mã, binary đã unpack/patch, config JSON, mã giả).
- Chỉ kích hoạt xuất file báo cáo đầy đủ khi người dùng **yêu cầu tường minh** (`viết báo cáo` / `xuất report`).

## 2. Quy trình cốt lõi (Single-File Export + Chống Ngốn Token)
1. **Chế độ mặc định (Xuất file duy nhất — Không báo cáo):** Ghi đúng **1 file duy nhất** người dùng cần ra đĩa. Tuyệt đối KHÔNG tự ý tạo thêm `REPORT.md`, `*_notes.md`, `README.md` và KHÔNG in bảng báo cáo vào khung chat.
2. **Kết hợp `astrix-win-token-saviour` & `astrix-win-token-optimization`:** Sau khi ghi xong file duy nhất, chat chỉ trả **đúng 1 dòng xác nhận** `OK: <đường dẫn file>` — không in lại nội dung file, không mở bài/kết luận.
3. **Chỉ khi được yêu cầu viết báo cáo:** Vẫn giữ nguyên tắc **1 file Markdown duy nhất** theo khung `reports/report-template.md` (định danh `SHA-256`, bảng ánh xạ hàm `VA | Tên | Vai trò`, mã giả cốt lõi, script kiểm chứng, `Observed/Inferred/Unknown`, IOC/YARA) — ghi thẳng ra đĩa và chat chỉ trả `OK: <path>`.

## 3. Luật tiết kiệm token & Evidence
- Không xuất kèm file báo cáo phụ khi tác vụ chỉ yêu cầu xuất file kết quả (`single_file_export_only=true`).
- Không để sót trường trống hay địa chỉ chưa kiểm chứng trong file xuất ra.
- Phân tách cứng **Observed** (có `VA`/`RVA`, hex, output script) / **Inferred** / **Unknown**.

## 4. Nguồn upstream liên kết
- Repos: `guelfoweb/malware-analysis-static`, `juank115/reverse-engineerskill`, `morluto/rea`, `JuliusBrussee/caveman`, `DietrichGebert/ponytail`.
- Tham chiếu sâu: `skills/astrix-win-technical-reporting/references/cheatsheet.md` (chỉ đọc khi gặp ca đặc thù).
