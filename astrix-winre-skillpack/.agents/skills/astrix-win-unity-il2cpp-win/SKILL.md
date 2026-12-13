---
name: astrix-win-unity-il2cpp-win
version: "1.2"
category: runtime-re
description: "Dịch ngược ứng dụng và game Unity trên Windows (Mono & IL2CPP): kết hợp GameAssembly.dll với global-metadata.dat."
---

# `astrix-win-unity-il2cpp-win`

## 1. Khi nào kích hoạt
- Thư mục ứng dụng Windows có `UnityPlayer.dll` kèm `MonoBleedingEdge` (`Assembly-CSharp.dll`) hoặc `GameAssembly.dll` + `*_Data/il2cpp_data/Metadata/global-metadata.dat`.
- Cần khôi phục tên class/method C#, mạng/giao thức game hoặc giải mã `global-metadata.dat` bị làm rối.

## 2. Quy trình cốt lõi
1. Nếu là **Unity Mono**: chuyển thẳng `Managed/Assembly-CSharp.dll` sang `astrix-win-dotnet-clr-re` (`ILSpy-Mcp`).
2. Nếu là **Unity IL2CPP**: kiểm tra 4 byte đầu của `global-metadata.dat` (`AF 1B B1 FA`); sử dụng `rea` (`inspect_il2cpp_metadata`), trình đọc IL2CPP thuần Python của `Reversecore_MCP` hoặc `Il2CppDumper`.
3. Nếu `global-metadata.dat` bị mã hóa: mở `UnityPlayer.dll` / `GameAssembly.dll` tìm `il2cpp::vm::MetadataLoader::LoadMetadataFile` để trích thuật toán giải mã hoặc dump metadata từ RAM trong VM.
4. Nạp chỉ đúng tập RVA/symbol của namespace mục tiêu vào IDA/Ghidra (tránh nạp mù quáng 200,000+ hàm Unity Engine chuẩn gây treo phiên).

## 3. Luật tiết kiệm token & Evidence
- Lọc `dump.cs` / `script.json` trên đĩa bằng Python theo tên Class/Method cần tìm — cấm đọc nguyên file `dump.cs` hàng chục MB.
- Chú ý tham số ẩn cuối cùng `const MethodInfo* method` trong mọi hàm C++ sinh ra bởi IL2CPP.
- Phân tách cứng **Observed** (có `VA`/`RVA`, hex, output script) / **Inferred** / **Unknown**.

## 4. Nguồn upstream liên kết
- Repos: `zhaoxuya520/reverse-skill`, `mrexodia/ida-pro-mcp`, `sjkim1127/Reversecore_MCP`, `morluto/rea`.
- Tham chiếu sâu: `skills/astrix-win-unity-il2cpp-win/references/cheatsheet.md` (chỉ đọc khi gặp ca đặc thù).
