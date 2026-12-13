# Cheatsheet — `astrix-win-python-electron-re`

- **Category:** `runtime-re`
- **Upstreams:** `morluto/rea`, `EncidXVII/claude-reverse-engineering-skill`

## Ghi chú Kỹ thuật & Mẫu Lệnh Nhanh
- ASAR Python Quick Header Parse: 16-byte pickle đầu chứa `json_size`; chuỗi JSON ngay sau đó mô tả offset & size của mọi file trong archive không nén!
- Kiểm tra Electron Fuses (`rea` `inspect_electron_fuses`): `RunAsNode`, `EnableCookieEncryption`, `OnlyLoadAppFromAsar`.
