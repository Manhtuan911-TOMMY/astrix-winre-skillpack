---
name: astrix-win-ida-pro-mcp
version: "1.2"
category: native-re
description: "Vận hành IDA Pro, Hex-Rays Decompiler và ida-pro-mcp với kỷ luật py_eval IDAPython batching để tiết kiệm 80-90% token."
---

# `astrix-win-ida-pro-mcp`

## 1. Khi nào kích hoạt
- Phân tích sâu binary native x86/x64 Windows trong phiên IDA Pro đang mở (`ida-pro-mcp` / `ida-mcp`) hoặc `idalib-mcp`.
- Cần truy vết Xrefs, dựng struct Windows SDK, đổi tên hàng loạt và đọc pseudocode Hex-Rays.

## 2. Quy trình cốt lõi
1. Khoanh vùng từ điểm neo tín hiệu cao: Xrefs tới WinAPI nhạy cảm, offset từ `py_quick_scan.py`, `TLS Callbacks`, `DllMain` hoặc `Exports`.
2. Bắt buộc ưu tiên **`py_eval` (IDAPython batching)**: viết 1 script lọc danh sách caller, đọc tham số hằng tại `call`, giải mã chuỗi, `ida_name.set_name` và `print()` bảng tóm tắt ≤ 35 dòng.
3. Chỉ gọi `decompile` trên đúng các hàm trọng tâm sau khi đã lọc bằng Xrefs/callgraph.
4. Nạp type library (`mssdk64_win10`/`ntapi`), áp prototype chuẩn và struct pointer trước khi xuất mã giả sạch cuối cùng.

## 3. Luật tiết kiệm token & Evidence
- Cấm gọi vòng lặp `decompile(fn)` tuần tự qua hàng chục hàm `sub_*` chưa phân loại.
- Mọi hàm đổi tên phải ghi ánh xạ `VA | Tên gốc | Tên mới | Bằng chứng` vào `AGENTS.md`.
- Phân tách cứng **Observed** (có `VA`/`RVA`, hex, output script) / **Inferred** / **Unknown**.

## 4. Nguồn upstream liên kết
- Repos: `HexRaysSA/ida-mcp`, `mrexodia/ida-pro-mcp`, `fosdickio/binary_ninja_mcp`.
- Tham chiếu sâu: `skills/astrix-win-ida-pro-mcp/references/cheatsheet.md` (chỉ đọc khi gặp ca đặc thù).
