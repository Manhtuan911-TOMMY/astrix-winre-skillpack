# Cheatsheet — `astrix-win-x86-x64-abi`

- **Category:** `windows-internals`
- **Upstreams:** `EncidXVII/claude-reverse-engineering-skill`, `JoasASantos/REA-Prompts`, `HexRaysSA/ida-mcp`

## Ghi chú Kỹ thuật & Mẫu Lệnh Nhanh
- x64 Non-volatile registers (callee-saved): `RBX, RBP, RDI, RSI, RSP, R12-R15, XMM6-XMM15`.
- x64 `PEB_LDR_DATA`: `PEB+0x18` -> `+0x10 InLoadOrderModuleList`, `+0x20 InMemoryOrderModuleList`, `+0x30 InInitializationOrderModuleList`.
- Direct syscall stub chuẩn `ntdll` x64: `4C 8B D1 (mov r10, rcx); B8 <SSN_32> (mov eax, SSN); 0F 05 (syscall); C3`.
