# Cheatsheet — `astrix-win-packer-unpacking`

- **Category:** `deobfuscation`
- **Upstreams:** `duty1g/x64dbg-mcp-server`, `guelfoweb/malware-analysis-static`, `zhaoxuya520/reverse-skill`

## Ghi chú Kỹ thuật & Mẫu Lệnh Nhanh
- Dấu hiệu Tail-Jump tới OEP: `popad; jmp eax` (x86), `jmp rax` / `push <OEP>; ret` nhảy sang section vừa đổi quyền `PAGE_EXECUTE_READ`.
- Modified UPX trick: malware thường xóa magic `UPX!` (`55 50 58 21`) trong header — khôi phục 4 byte magic + section names để `upx -d` giải nén tĩnh an toàn.
