# Cheatsheet — `astrix-win-verification-methodology`

- **Category:** `verification-and-quality`
- **Upstreams:** `trailofbits/skills`, `EncidXVII/claude-reverse-engineering-skill`

## Ghi chú Kỹ thuật & Mẫu Lệnh Nhanh
- Memory Protection flags chuẩn WinNT: `0x02=PAGE_READONLY`, `0x04=PAGE_READWRITE`, `0x10=PAGE_EXECUTE`, `0x20=PAGE_EXECUTE_READ`, `0x40=PAGE_EXECUTE_READWRITE`.
- Allocation types: `0x1000=MEM_COMMIT`, `0x2000=MEM_RESERVE`, `0x3000=MEM_COMMIT|MEM_RESERVE`.
