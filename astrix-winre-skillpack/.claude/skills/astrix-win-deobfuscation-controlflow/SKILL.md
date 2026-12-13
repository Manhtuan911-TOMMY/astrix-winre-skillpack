---
name: astrix-win-deobfuscation-controlflow
version: "1.2"
category: deobfuscation
description: "Gỡ rối Control Flow Flattening (CFF), Opaque Predicates, Dead Code, Indirect Jumps và biểu thức MBA trong binary Windows."
---

# `astrix-win-deobfuscation-controlflow`

## 1. Khi nào kích hoạt
- Hàm decompile bị biến thành vòng lặp `while(1) { switch(state_var) }` khổng lồ (OLLVM / Control Flow Flattening).
- Xuất hiện điều kiện luôn đúng/sai (Opaque Predicates), nhảy gián tiếp qua bảng tính toán hoặc biểu thức MBA rối.

## 2. Quy trình cốt lõi
1. Xác định biến trạng thái (`state_var`), khối `dispatcher`, khối `prologue` và danh sách các `real basic blocks` có tác vụ thực.
2. Không đọc tay từng nhánh `case` bằng LLM — chuyển sang `astrix-win-symbolic-angr` hoặc script IDAPython/Microcode để tìm chuyển tiếp thật `Block_A -> Block_B`.
3. Với Opaque Predicates & MBA (`(x ^ y) + 2*(x & y)` == `x + y`): dùng Z3/`angr` rút gọn biểu thức hoặc kiểm tra tính bất biến rồi NOP nhánh chết.
4. Vá trực tiếp CFG (patch jump trực tiếp trên bản copy binary) và decompile lại hàm đã phẳng hóa để thu mã giả sạch.

## 3. Luật tiết kiệm token & Evidence
- Luôn tạo bản sao `.patched.exe` trước khi patch byte khử rối; giữ nguyên bản gốc để đối chiếu SHA-256.
- Cấm dán pseudocode CFF dài hàng trăm dòng chưa rút gọn vào khung chat.
- Phân tách cứng **Observed** (có `VA`/`RVA`, hex, output script) / **Inferred** / **Unknown**.

## 4. Nguồn upstream liên kết
- Repos: `mrexodia/ida-pro-mcp`, `zhaoxuya520/reverse-skill`, `sandbornm/angr_mcp`.
- Tham chiếu sâu: `skills/astrix-win-deobfuscation-controlflow/references/cheatsheet.md` (chỉ đọc khi gặp ca đặc thù).
