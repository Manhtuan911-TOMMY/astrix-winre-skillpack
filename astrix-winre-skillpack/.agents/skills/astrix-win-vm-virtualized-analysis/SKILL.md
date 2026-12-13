---
name: astrix-win-vm-virtualized-analysis
version: "1.2"
category: deobfuscation
description: "Chiến lược phân tích binary có vùng mã ảo hóa (custom bytecode VM hoặc commercial protector như VMProtect/Themida)."
---

# `astrix-win-vm-virtualized-analysis`

## 1. Khi nào kích hoạt
- Section `.vmp0`/`.themida` hoặc hàm đẩy context lên stack rồi nhảy vào vòng lặp `fetch-decode-execute` đọc bytecode riêng.
- Cần hiểu hành vi hàm bị ảo hóa hoặc viết disassembler cho custom bytecode VM.

## 2. Quy trình cốt lõi
1. Phân loại mức độ VM: nếu là **Commercial Protector** (VMProtect/Themida) che toàn bộ binary → ưu tiên **API Boundary Tracing** (hook/log tại ranh giới WinAPI/NTAPI ra vào VM).
2. Nếu là **Custom Bytecode VM** (crackme, game anti-tamper nhỏ, malware VM): định vị `VM_Entry`, struct `VM_Context` (`VIP`, `VSP`, mảng `VRegs`, `VFlags`).
3. Trích xuất bảng `Handler_Table` bằng Python/IDAPython: phân loại từng opcode (`VPUSH`, `VPOP`, `VADD`, `VXOR`, `VJMP`, `VCALL_NATIVE`).
4. Viết trình dịch ngược bytecode (`vm_disasm.py`) bằng Python để in IR đọc được rồi mới phân tích thuật toán bên trong.

## 3. Luật tiết kiệm token & Evidence
- Tuyệt đối cấm đưa hàng nghìn lệnh hợp ngữ của VMProtect handler đã mutate vào cửa sổ chat để LLM đọc chay.
- Luôn kết hợp quan sát biên giới API (`Frida-MCP`/`x64dbg-mcp`) để lấy input/output thực trước khi mổ VM.
- Phân tách cứng **Observed** (có `VA`/`RVA`, hex, output script) / **Inferred** / **Unknown**.

## 4. Nguồn upstream liên kết
- Repos: `zhaoxuya520/reverse-skill`, `mrexodia/ida-pro-mcp`, `Akhil-Chaturvedi/Frida-MCP`.
- Tham chiếu sâu: `skills/astrix-win-vm-virtualized-analysis/references/cheatsheet.md` (chỉ đọc khi gặp ca đặc thù).
