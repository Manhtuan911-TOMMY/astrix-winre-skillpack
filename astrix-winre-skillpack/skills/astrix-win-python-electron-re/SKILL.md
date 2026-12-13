---
name: astrix-win-python-electron-re
version: "1.2"
category: runtime-re
description: "Bóc tách từ gốc ứng dụng đóng gói Windows: PyInstaller, cx_Freeze, Nuitka, Electron (app.asar) và V8 bytecode (bytenode)."
---

# `astrix-win-python-electron-re`

## 1. Khi nào kích hoạt
- PE có overlay lớn chứa magic `MEI\x0c\x0b\x0a\x0b\x0e` (`PyInstaller`), import `python3*.dll`, hoặc thư mục đi kèm chứa `resources/app.asar` (`Electron`).
- Ứng dụng Python biên dịch sang C/PE bằng `Nuitka`/`Cython` hoặc Electron biên dịch V8 snapshot `.jsc` (`bytenode`).

## 2. Quy trình cốt lõi
1. Với **PyInstaller**: chạy `pyinstxtractor` bóc CArchive/PYZ, kiểm tra version magic `.pyc` (`rea` `inspect_python_pyc`), khôi phục header `.pyc` nếu thiếu rồi dịch ngược bằng `pycdc`/`decompyle++` hoặc `dis.dis`.
2. Nếu kho PYZ bị mã hóa (`pyimod00_crypto_key`): trích AES/TINY key ngay từ `.pyc` bootstrap rồi giải mã hàng loạt `.pyc` trong `PYZ-00.pyz_extracted`.
3. Với **Electron**: giải nén `resources/app.asar` (`npx @electron/asar extract` hoặc parser header JSON 4-byte pickle bằng Python), đọc `package.json -> main` và dùng `serena`/`context-mode` tìm kiếm trên bundle JS.
4. Với **Nuitka / Bytenode (`.jsc`)**: với Nuitka truy vết hằng số `const_str_*` & C-API `PyObject_Call*`; với `.jsc` khớp đúng phiên bản Electron/V8 (`inspect_v8_code_cache`) để disassemble V8 bytecode.

## 3. Luật tiết kiệm token & Evidence
- Tuyệt đối không mở IDA decompile hàng megabyte stub C của `bootloader` PyInstaller hay `electron.exe` gốc khi logic nằm ở `.pyc` / `app.asar`.
- Với bundle Webpack/Vite minified dài 1 dòng, luôn beautify/slice ra file trên đĩa rồi tìm theo keyword.
- Phân tách cứng **Observed** (có `VA`/`RVA`, hex, output script) / **Inferred** / **Unknown**.

## 4. Nguồn upstream liên kết
- Repos: `morluto/rea`, `EncidXVII/claude-reverse-engineering-skill`.
- Tham chiếu sâu: `skills/astrix-win-python-electron-re/references/cheatsheet.md` (chỉ đọc khi gặp ca đặc thù).
