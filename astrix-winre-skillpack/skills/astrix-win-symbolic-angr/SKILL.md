---
name: astrix-win-symbolic-angr
version: "1.2"
category: python-re
description: "Thực thi ký hiệu (Symbolic Execution) và giải ràng buộc Z3/angr qua script Python hoặc angr_mcp để giải điều kiện nhánh phức tạp."
---

# `astrix-win-symbolic-angr`

## 1. Khi nào kích hoạt
- Hàm kiểm tra license/serial/flag, hàm băm đảo được, mạng ràng buộc số học/bitwise hoặc nhánh điều kiện ẩn kích hoạt hành vi đặc biệt.
- Biểu thức MBA và đường đi CFG quá rối khiến đọc thủ công bằng LLM tốn nhiều token và dễ sai số học.

## 2. Quy trình cốt lõi
1. Khoanh vùng cực hẹp hàm hoặc đoạn basic block cần giải: xác định rõ `start_addr` (sau prologue), `find_addr` (nhánh thành công) và danh sách `avoid_addrs` (nhánh thất bại).
2. Khởi tạo `angr.Project(target, auto_load_libs=False)` (tắt nạp DLL ngoài để chống bùng nổ trạng thái!), tạo `claripy.BVS('inp', bits)` gắn vào thanh ghi/buffer đầu vào.
3. Bật tùy chọn `LAZY_SOLVES` và `ZERO_FILL_UNCONSTRAINED_MEMORY`/`REGISTERS`, thêm ràng buộc ký tự in được (`0x20 <= b <= 0x7E`) nếu input là chuỗi ASCII.
4. Hoặc gọi qua `angr_mcp` với đúng bộ `(start, find, avoid)`, thu nghiệm cụ thể (`posix.dumps(0)` / `state.solver.eval(sym_buf, cast_to=bytes)`) rồi chạy kiểm chứng lại trên binary.

## 3. Luật tiết kiệm token & Evidence
- Tuyệt đối luôn đặt `auto_load_libs=False` và hook (`SimProcedure` / `callable`) bỏ qua các hàm I/O, sleep, GUI không liên quan trước khi chạy `simgr.explore()`.
- Giới hạn số bước/thời gian chạy solver để không treo tiến trình trên vòng lặp vô hạn.
- Phân tách cứng **Observed** (có `VA`/`RVA`, hex, output script) / **Inferred** / **Unknown**.

## 4. Nguồn upstream liên kết
- Repos: `sandbornm/angr_mcp`, `sjkim1127/Reversecore_MCP`, `zhaoxuya520/reverse-skill`.
- Tham chiếu sâu: `skills/astrix-win-symbolic-angr/references/cheatsheet.md` (chỉ đọc khi gặp ca đặc thù).
