# Cheatsheet — `astrix-win-vm-virtualized-analysis`

- **Category:** `deobfuscation`
- **Upstreams:** `zhaoxuya520/reverse-skill`, `mrexodia/ida-pro-mcp`, `Akhil-Chaturvedi/Frida-MCP`

## Ghi chú Kỹ thuật & Mẫu Lệnh Nhanh
- Kiến trúc Stack-VM vs Register-VM: Stack-VM thao tác đỉnh `VSP` (`[rbp+0]`, `[rbp+8]`); Register-VM dùng byte operand chọn slot trong `vm_ctx->regs[idx]`.
- Điểm thoát VM (`VM_Exit`): khôi phục thanh ghi thật (`pop r15..rax; popfq; ret`) — đặt breakpoint tại đây để bắt giá trị trả về của hàm ảo hóa.
