# Cheatsheet — `astrix-win-ghidra-headless`

- **Category:** `native-re`
- **Upstreams:** `ByteLandTechnology/headless-ghidra`, `LaurieWired/GhidraMCP`, `bethington/ghidra-mcp`, `trailofbits/skills-curated`

## Ghi chú Kỹ thuật & Mẫu Lệnh Nhanh
- Lệnh CLI chuẩn Windows: `analyzeHeadless.bat C:\temp\gh_proj Case01 -import target.exe -scriptPath scripts -postScript DumpTargets.py`.
- Lọc bỏ hàm thư viện MSVC CRT (`__scrt_*`, `_CRT_INIT`, `__security_init_cookie`) ngay từ bước P1 Index.
