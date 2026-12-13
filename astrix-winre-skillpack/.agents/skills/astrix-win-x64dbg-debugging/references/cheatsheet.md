# Cheatsheet — `astrix-win-x64dbg-debugging`

- **Category:** `dynamic-analysis`
- **Upstreams:** `duty1g/x64dbg-mcp-server`, `Wasdubya/x64dbgMCP`, `memoryforensics1/windbg-mcp`

## Ghi chú Kỹ thuật & Mẫu Lệnh Nhanh
- Các cờ Anti-Debug phổ biến trong PEB x64 (`gs:[0x60]`): `PEB+0x02 BeingDebugged == 0`, `PEB+0xBC NtGlobalFlag` (xóa `0x70`), Heap `Flags`/`ForceFlags`.
- `NtQueryInformationProcess` classes hay bị check: `0x07 (ProcessDebugPort)`, `0x1E (ProcessDebugObjectHandle)`, `0x1F (ProcessDebugFlags)`.
