# Cheatsheet — `astrix-win-skill-router`

- **Category:** `orchestration`
- **Upstreams:** `morluto/rea`, `zhaoxuya520/reverse-skill`, `EncidXVII/claude-reverse-engineering-skill`

## Ghi chú Kỹ thuật & Mẫu Lệnh Nhanh
- PE Decision Matrix: `COM Descriptor (Dir[14]) != 0` -> `.NET`; `Subsystem == 1 (NATIVE)` -> Kernel `.sys`; `Overlay > 1MB + _MEI/PYZ` -> `PyInstaller`.
- Go markers: `.gopclntab` / magic `0xFFFFFFFB` / `0xFFFFFFF0` / `runtime.main`; Rust markers: `_ZN` / `R` v0 mangling + `core::panicking`.
- Electron markers: `resources/app.asar` hoặc `.jsc` V8 snapshot (`bytenode`).
