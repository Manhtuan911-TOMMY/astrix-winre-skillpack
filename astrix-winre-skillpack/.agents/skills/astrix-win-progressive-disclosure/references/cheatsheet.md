# Cheatsheet — `astrix-win-progressive-disclosure`

- **Category:** `context-efficiency`
- **Upstreams:** `EncidXVII/claude-reverse-engineering-skill`, `guelfoweb/malware-analysis-static`, `anthropics/skills`

## Ghi chú Kỹ thuật & Mẫu Lệnh Nhanh
- 5 bảng cốt lõi trong `AGENTS.md`: Artifacts SHA-256, Renamed Functions (`VA -> Name`), Decoded Secrets/Configs, Struct/Vtable Layouts, Open Unknowns.
- Khi chuyển stage (dropper -> payload DLL), tạo mục Stage mới liên kết offset/VA trích xuất từ stage trước.
