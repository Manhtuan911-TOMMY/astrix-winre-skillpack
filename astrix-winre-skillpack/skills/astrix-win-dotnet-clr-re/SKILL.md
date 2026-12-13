---
name: astrix-win-dotnet-clr-re
version: "1.2"
category: runtime-re
description: "Dịch ngược toàn diện ứng dụng .NET CLR, C#/VB.NET, gỡ làm rối assembly, phân tích P/Invoke và ReadyToRun/NativeAOT."
---

# `astrix-win-dotnet-clr-re`

## 1. Khi nào kích hoạt
- `pe_triage.py` báo `dotnet_clr: true` (Data Directory `[14]` khác 0, import `mscoree.dll!_CorExeMain`/`_CorDllMain`).
- Tệp C#/VB.NET/F#, mixed-mode C++/CLI, `.NET Single-File Bundle` hoặc `.NET 7/8/9 NativeAOT`.

## 2. Quy trình cốt lõi
1. Liệt kê cây Namespace/TypeDef/MethodDef qua `ILSpy-Mcp`, `dnspy-mcp` hoặc `rea` (`inspect_managed_artifact`) — không xuất toàn bộ project cùng lúc.
2. Nếu tên lớp bị làm rối (`ConfuserEx`, `.NET Reactor`, `SmartAssembly`, `Babel`): chạy `de4dot` / `NetReactorSlayer` trên bản sao trước khi đọc C#.
3. Truy vết điểm nóng: `Main`, `.cctor` (static constructors hay giải mã mảng byte/chuỗi), `DllImport` (P/Invoke), `Assembly.Load(byte[])` (reflective stage 2) và `ResourceManager`.
4. Nếu là `.NET Single-File AppHost`: bóc bundle từ marker SHA-256 app-host để lấy các `.dll` IL bên trong; nếu `NativeAOT` thì phân tích như native x64 kèm metadata RTTI/MethodTable.

## 3. Luật tiết kiệm token & Evidence
- Với `.NET`, tuyệt đối dùng trình dịch ngược IL (`ILSpy-Mcp`/`dnspy-mcp`), cấm mở bằng x86/x64 disassembler trừ khi là `Mixed-Mode` hoặc `NativeAOT`.
- Trích mảng `byte[]` resource ra đĩa và giải mã bằng Python thay vì đọc mảng số hàng nghìn phần tử trong C#.
- Phân tách cứng **Observed** (có `VA`/`RVA`, hex, output script) / **Inferred** / **Unknown**.

## 4. Nguồn upstream liên kết
- Repos: `bivex/ILSpy-Mcp`, `soufianetahiri/dnspy-mcp`, `guelfoweb/malware-analysis-static`, `morluto/rea`.
- Tham chiếu sâu: `skills/astrix-win-dotnet-clr-re/references/cheatsheet.md` (chỉ đọc khi gặp ca đặc thù).
