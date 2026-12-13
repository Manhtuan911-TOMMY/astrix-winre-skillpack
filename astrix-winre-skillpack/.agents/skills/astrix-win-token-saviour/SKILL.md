---
name: astrix-win-token-saviour
version: "1.2"
category: context-efficiency
description: "Điều phối 4 tầng tiết kiệm token cho tác vụ RE Windows kết hợp context-mode, serena, rtk, caveman, ponytail, agy-fast và Python offloading."
---

# `astrix-win-token-saviour`

## 1. Khi nào kích hoạt
- Trước mọi thao tác sinh output lớn (> 5KB): `strings`, `FLOSS`, `CAPA`, disassembly dài, trace log.
- Khi phối hợp nhiều MCP/CLI trong một lượt và cần ép chi phí ngữ cảnh xuống tối thiểu.

## 2. Quy trình cốt lõi
1. Tầng 1 (Dump > 5KB): Ghi ra đĩa hoặc đẩy vào `context-mode` (SQLite FTS5), dùng Python lọc top hits ≤ 40 dòng.
2. Tầng 2 (CLI/Shell): Bọc lệnh qua `rtk` hoặc cờ `--json`/`--quiet` để cắt 60–90% dòng nhiễu.
3. Tầng 3 (Code/Binary): Truy vấn symbol/Xrefs/prototype (`serena`, `ida-mcp`, `ILSpy-Mcp`) trước khi kéo body hàm.
4. Tầng 4 (Single-File Export & Script): Khi xuất file chỉ ghi đúng **1 file duy nhất** (không tạo báo cáo phụ), trả chat đúng 1 dòng `OK: <path>` kiểu `caveman`/`ponytail`, gom tool song song (`agy-fast`).

## 3. Luật tiết kiệm token & Evidence
- Tuyệt đối cấm `cat`/`Get-Content` toàn bộ file `.asm`, `.c` decompile hay JSON CAPA hàng nghìn dòng vào chat.
- Khi xuất file kết quả: cấm viết thêm file báo cáo đi kèm hoặc in lặp nội dung/báo cáo vào chat (`single_file_export_only=true`).
- Mọi lượt đọc binary ưu tiên lát cắt theo VA/RVA và độ dài cụ thể.
- Phân tách cứng **Observed** (có `VA`/`RVA`, hex, output script) / **Inferred** / **Unknown**.

## 4. Nguồn upstream liên kết
- Repos: `vagkaratzas/token-saviour`, `mksglu/context-mode`, `rtk-ai/rtk`, `oraios/serena`, `INK-Q/agy-fast`.
- Tham chiếu sâu: `skills/astrix-win-token-saviour/references/cheatsheet.md` (chỉ đọc khi gặp ca đặc thù).
