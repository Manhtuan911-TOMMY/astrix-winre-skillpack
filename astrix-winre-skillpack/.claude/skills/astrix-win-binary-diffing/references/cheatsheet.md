# Cheatsheet — `astrix-win-binary-diffing`

- **Category:** `native-re`
- **Upstreams:** `bethington/ghidra-mcp`, `trailofbits/skills`, `morluto/rea`

## Ghi chú Kỹ thuật & Mẫu Lệnh Nhanh
- Dấu hiệu vá lỗi kinh điển trên Windows: thêm `ULongAdd`/`SizeTMult` (chống Integer Overflow), thêm `ProbeForRead`/`ProbeForWrite` trong driver, kiểm tra kích thước buffer trước `memcpy`.
