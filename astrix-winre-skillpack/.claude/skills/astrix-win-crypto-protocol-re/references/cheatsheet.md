# Cheatsheet — `astrix-win-crypto-protocol-re`

- **Category:** `decoding`
- **Upstreams:** `JoasASantos/REA-Prompts`, `trailofbits/skills`, `sjkim1127/Reversecore_MCP`

## Ghi chú Kỹ thuật & Mẫu Lệnh Nhanh
- `SystemFunction032(DATA_STRING *data, DATA_STRING *key)`: struct `USTRING { DWORD Length; DWORD MaximumLength; PVOID Buffer; }` — thực thi RC4 chuẩn trong `advapi32.dll`/`cryptsp.dll`.
- Windows CNG `BCryptGenerateSymmetricKey`: theo dõi `BCRYPT_CHAIN_MODE_GCM` + struct `BCRYPT_AUTHENTICATED_CIPHER_MODE_INFO` (chứa Nonce, AuthData, Tag).
