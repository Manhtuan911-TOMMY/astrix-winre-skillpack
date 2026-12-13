# Cheatsheet — `astrix-win-cpu-emulation`

- **Category:** `dynamic-analysis`
- **Upstreams:** `guelfoweb/malware-analysis-static`, `morluto/awesome-reverse-engineering`, `sjkim1127/Reversecore_MCP`

## Ghi chú Kỹ thuật & Mẫu Lệnh Nhanh
- Căn chỉnh Stack x64 Unicorn khi nhảy thẳng vào đầu hàm: ghi địa chỉ `STOP_ADDR` vào `[RSP]` sao cho `RSP = STACK_TOP - 0x28` (đã gồm 32-byte shadow space + 8-byte return address).
