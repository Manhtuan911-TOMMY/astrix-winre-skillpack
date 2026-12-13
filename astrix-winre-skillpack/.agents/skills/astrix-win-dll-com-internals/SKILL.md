---
name: astrix-win-dll-com-internals
version: "1.2"
category: windows-internals
description: "Dịch ngược chuyên sâu thư viện .dll, DllMain, DLL Proxying/Forwarding, C++ RTTI/vtable, đối tượng COM và giao diện RPC."
---

# `astrix-win-dll-com-internals`

## 1. Khi nào kích hoạt
- Mục tiêu là `.dll`, `.ocx`, `.cpl`, plugin COM/Shell Extension, DLL Side-Loading/Proxying hoặc binary C++ nặng OOP.
- Xuất hiện `CoCreateInstance`, `DllGetClassObject`, `QueryInterface`, `RpcServerRegisterIf*` hoặc bảng vtable lớn.

## 2. Quy trình cốt lõi
1. Triage `DllMain(hinstDLL, fdwReason, lpvReserved)` theo nhánh `DLL_PROCESS_ATTACH (1)` và toàn bộ hàm trong Export Directory (kể cả ordinal-only & forwarders).
2. Nếu DLL có forwarder strings (`orig_dll.FuncName`), lập bản đồ hàm bị chặn giữa (DLL Proxying / Side-Loading) so với hàm chuyển tiếp nguyên bản.
3. Khôi phục C++ OOP từ MSVC RTTI (`CompleteObjectLocator` → `TypeDescriptor` `.?AVClassName@@` → `ClassHierarchyDescriptor`) và dựng struct vtable.
4. Với COM/RPC: trích `CLSID`/`IID` (16-byte GUID) tại `CoCreateInstance`/`QueryInterface` hoặc `RPC_SERVER_INTERFACE` để định danh interface method slot.

## 3. Luật tiết kiệm token & Evidence
- Dùng `py_eval` quét tự động toàn bộ bảng vtable/GUID thay vì bấm đọc thủ công từng con trỏ hàm.
- Ghi rõ slot offset (`vtable+0x00 QueryInterface`, `+0x08 AddRef`, `+0x10 Release`, `+0x18 Method3...` trên x64).
- Phân tách cứng **Observed** (có `VA`/`RVA`, hex, output script) / **Inferred** / **Unknown**.

## 4. Nguồn upstream liên kết
- Repos: `guelfoweb/malware-analysis-static`, `JoasASantos/REA-Prompts`, `mrexodia/ida-pro-mcp`.
- Tham chiếu sâu: `skills/astrix-win-dll-com-internals/references/cheatsheet.md` (chỉ đọc khi gặp ca đặc thù).
