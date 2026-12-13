---
name: astrix-win-binary-diffing
version: "1.2"
category: native-re
description: "So sánh đối chiếu hai phiên bản tệp nhị phân Windows (.exe/.dll/.sys) để tìm bản vá bảo mật, tính năng mới hoặc biến thể mã độc."
---

# `astrix-win-binary-diffing`

## 1. Khi nào kích hoạt
- Patch Tuesday diffing (so sánh `.dll`/`.sys` trước và sau bản vá CVE của Windows/ứng dụng thứ ba).
- So sánh 2 biến thể malware cùng họ hoặc 2 bản build phần mềm để tìm đúng logic thay đổi.

## 2. Quy trình cốt lõi
1. Chạy `pe_triage.py` trên cả 2 file (`old_bin`, `new_bin`) để so sánh nhanh section size, import/export delta và timestamp.
2. Xuất cơ sở dữ liệu so sánh bằng `Diaphora`, `BinDiff`, `ghidra-mcp` hoặc `rea` (`compare_artifacts` / `find_changed_behavior`).
3. Lọc tập hàm có `0.50 <= similarity < 0.99` (Modified Functions) và tập `Unmatched Functions` — bỏ qua 100% hàm `similarity == 1.0`.
4. Decompile song song (`old` vs `new`) chỉ trên top 3–10 hàm thay đổi liên quan bề mặt đầu vào (RPC, IOCTL, parser) để chỉ ra kiểm tra biên/logic mới thêm.

## 3. Luật tiết kiệm token & Evidence
- Chỉ đọc các hàm có thay đổi thực chất ( loại bỏ nhiễu đổi địa chỉ toàn cục hoặc compiler register allocation).
- Báo cáo rõ `VA_Old` vs `VA_New`, tỷ lệ tương đồng và điều kiện kiểm tra mới được chèn/xóa.
- Phân tách cứng **Observed** (có `VA`/`RVA`, hex, output script) / **Inferred** / **Unknown**.

## 4. Nguồn upstream liên kết
- Repos: `bethington/ghidra-mcp`, `trailofbits/skills`, `morluto/rea`.
- Tham chiếu sâu: `skills/astrix-win-binary-diffing/references/cheatsheet.md` (chỉ đọc khi gặp ca đặc thù).
