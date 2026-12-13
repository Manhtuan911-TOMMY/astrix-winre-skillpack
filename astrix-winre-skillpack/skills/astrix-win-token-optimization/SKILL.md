---
name: astrix-win-token-optimization
version: "1.2"
category: context-efficiency
description: "Nén ghi chú phiên dịch ngược, JSON tool output và báo cáo kỹ thuật theo phong cách mật độ cao caveman/headroom."
---

# `astrix-win-token-optimization`

## 1. Khi nào kích hoạt
- Khi tổng hợp kết quả qua nhiều hàm, nén JSON trả về từ MCP hoặc cập nhật sổ tay điều tra.
- Khi ngữ cảnh phiên dài và cần cô đọng phát hiện mà không rơi mất địa chỉ hay hằng số.

## 2. Quy trình cốt lõi
1. Loại bỏ 100% lời mở đầu/kết luận xã giao; dùng bảng Markdown hoặc bullet `VA -> Hành vi -> Bằng chứng`.
2. Nén mảng JSON lặp bằng thống kê nhóm kiểu `headroom` (count + top mẫu đại diện + outlier).
3. Giữ nguyên tuyệt đối 100% `SHA-256`, `VA`/`RVA`, offset file, byte hex, struct field, tên WinAPI và lệnh CLI.
4. Viết script giải mã ngắn gọn theo chuẩn `ponytail`; khi xuất file chỉ ghi **1 file duy nhất**, không tạo báo cáo phụ, chat chỉ trả `OK: <path>`.

## 3. Luật tiết kiệm token & Evidence
- Không tóm tắt mơ hồ kiểu 'hàm thực hiện giải mã' — phải ghi rõ thuật toán, key offset, RVA hàm và kích thước buffer.
- Khi xuất file kết quả: không chèn báo cáo dài vào chat và không sinh file báo cáo thừa kèm theo.
- Tách rõ `Observed` / `Inferred` / `Unknown` ngay trên từng dòng bảng nén.
- Phân tách cứng **Observed** (có `VA`/`RVA`, hex, output script) / **Inferred** / **Unknown**.

## 4. Nguồn upstream liên kết
- Repos: `JuliusBrussee/caveman`, `headroomlabs-ai/headroom`, `DietrichGebert/ponytail`.
- Tham chiếu sâu: `skills/astrix-win-token-optimization/references/cheatsheet.md` (chỉ đọc khi gặp ca đặc thù).
