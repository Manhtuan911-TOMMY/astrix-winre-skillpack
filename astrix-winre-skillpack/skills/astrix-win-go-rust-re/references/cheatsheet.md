# Cheatsheet — `astrix-win-go-rust-re`

- **Category:** `runtime-re`
- **Upstreams:** `EncidXVII/claude-reverse-engineering-skill`, `morluto/rea`, `sjkim1127/Reversecore_MCP`

## Ghi chú Kỹ thuật & Mẫu Lệnh Nhanh
- Go `pclntab` little-endian magics: Go 1.2=`0xFFFFFFFB`, Go 1.16=`0xFFFFFFFA`, Go 1.18=`0xFFFFFFF0`, Go 1.20+=`0xFFFFFFF1`.
- Go `main.main` là điểm vào code người dùng thực sự (khác `EntryPoint` PE của `rt0_windows_amd64`).
- Rust `main` thực nằm tại `<crate_name>::main` được gọi bởi `std::rt::lang_start_internal`.
