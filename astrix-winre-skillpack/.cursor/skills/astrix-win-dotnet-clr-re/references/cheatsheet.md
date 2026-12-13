# Cheatsheet — `astrix-win-dotnet-clr-re`

- **Category:** `runtime-re`
- **Upstreams:** `bivex/ILSpy-Mcp`, `soufianetahiri/dnspy-mcp`, `guelfoweb/malware-analysis-static`, `morluto/rea`

## Ghi chú Kỹ thuật & Mẫu Lệnh Nhanh
- Metadata Token prefixes: `0x02xxxxxx = TypeDef`, `0x04xxxxxx = FieldDef`, `0x06xxxxxx = MethodDef`, `0x70xxxxxx = UserString (#US)`.
- Khi gặp `Assembly.Load(rawBytes)` động: trích hoặc dump `rawBytes` trước khi chạy, tính SHA-256 và đệ quy phân tích Stage 2 `.dll`.
