# Cheatsheet — `astrix-win-dll-com-internals`

- **Category:** `windows-internals`
- **Upstreams:** `guelfoweb/malware-analysis-static`, `JoasASantos/REA-Prompts`, `mrexodia/ida-pro-mcp`

## Ghi chú Kỹ thuật & Mẫu Lệnh Nhanh
- MSVC x64 RTTI: Trước `vtable[0]` tại `[vtable - 8]` trỏ tới `RTTICompleteObjectLocator` (`signature == 1`, `+0x0C pTypeDescriptor RVA`, `+0x10 pClassDescriptor RVA`).
- GUID binary layout (`_GUID`): `Data1 (uint32 LE) - Data2 (uint16 LE) - Data3 (uint16 LE) - Data4 (8 bytes raw)`.
- COM In-Proc Server exports chuẩn: `DllGetClassObject`, `DllCanUnloadNow`, `DllRegisterServer`, `DllUnregisterServer`.
