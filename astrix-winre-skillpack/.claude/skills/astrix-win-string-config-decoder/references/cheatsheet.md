# Cheatsheet — `astrix-win-string-config-decoder`

- **Category:** `decoding`
- **Upstreams:** `guelfoweb/malware-analysis-static`, `JoasASantos/REA-Prompts`, `mrexodia/ida-pro-mcp`

## Ghi chú Kỹ thuật & Mẫu Lệnh Nhanh
- Tra nhanh API hash mẫu: `python skills/astrix-win-string-config-decoder/scripts/api_hash_lookup.py --api VirtualAlloc --dll kernel32.dll`.
- Giải hàng loạt nhiều mã hash: `python skills/astrix-win-string-config-decoder/scripts/api_hash_lookup.py --hash 0x91AFCA54,0x726774C --scan-system`.
