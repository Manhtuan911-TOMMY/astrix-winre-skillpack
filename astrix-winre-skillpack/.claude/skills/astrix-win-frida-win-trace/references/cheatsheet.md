# Cheatsheet — `astrix-win-frida-win-trace`

- **Category:** `dynamic-analysis`
- **Upstreams:** `Akhil-Chaturvedi/Frida-MCP`, `juank115/reverse-engineerskill`, `zhaoxuya520/reverse-skill`

## Ghi chú Kỹ thuật & Mẫu Lệnh Nhanh
- Frida RVA Hook chuẩn ASLR Windows: `const base = Process.getModuleByName('app.exe').base; Interceptor.attach(base.add(0x124A0), { onEnter(args) { ... } });`.
- Top API bắt plaintext mạng Windows: `winhttp.dll!WinHttpWriteData`, `winhttp.dll!WinHttpReadData`, `wininet.dll!HttpSendRequestW`, `sspicli.dll!EncryptMessage`/`DecryptMessage`.
