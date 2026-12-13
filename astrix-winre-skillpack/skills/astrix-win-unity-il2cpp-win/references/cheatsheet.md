# Cheatsheet — `astrix-win-unity-il2cpp-win`

- **Category:** `runtime-re`
- **Upstreams:** `zhaoxuya520/reverse-skill`, `mrexodia/ida-pro-mcp`, `sjkim1127/Reversecore_MCP`, `morluto/rea`

## Ghi chú Kỹ thuật & Mẫu Lệnh Nhanh
- Magic chuẩn `global-metadata.dat`: `0xFAB11BAF` (little-endian bytes `AF 1B B1 FA`), byte 4..8 là `version` (ví dụ `24, 27, 29, 31`).
- Layout `Il2CppString` trên x64: `+0x00 klass`, `+0x08 monitor`, `+0x10 int32_t length`, `+0x14 wchar_t chars[length]` (UTF-16LE).
