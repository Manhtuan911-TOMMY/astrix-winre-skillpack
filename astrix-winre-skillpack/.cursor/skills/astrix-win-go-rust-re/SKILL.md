---
name: astrix-win-go-rust-re
version: "1.2"
category: runtime-re
description: "Dịch ngược tệp nhị phân Windows biên dịch từ Go (pclntab, Go register ABI) và Rust (demangling, monomorphized types, tokio)."
---

# `astrix-win-go-rust-re`

## 1. Khi nào kích hoạt
- Binary tĩnh lớn (3–25MB) chứa `.gopclntab`, `go.buildid`, `runtime.main` (Go) hoặc chuỗi panic `src\main.rs` / `_ZN` / `_R` (Rust).
- Decompiler báo chuỗi bị dính liền hàng nghìn ký tự (do không kết thúc bằng `\x00`) và hàng nghìn hàm runtime nhiễu.

## 2. Quy trình cốt lõi
1. Xác định ngôn ngữ & phiên bản compiler bằng `rea` (`inspect_go_binary` / `inspect_rust_binary`) hoặc script Python quét magic `pclntab` / `rustc` commit string.
2. Với **Go**: khôi phục tên hàm từ `pclntab` (kể cả khi bị strip), chỉ tập trung vào package `main.*` và các package nghiệp vụ ngoài `runtime/*`, `internal/*`; chú ý Go 1.17+ Register ABI (`RAX, RBX, RCX, RDI, RSI, R8-R11`) và `string = {ptr, len}`.
3. Với **Rust**: demangle toàn bộ symbol, lọc theo tên crate đích hoặc chuỗi lỗi trong `core::panicking`; nhận diện layout `String`/`Vec<T> = {ptr, cap, len}` (24 bytes x64) và `Result`/`Option` discriminant.
4. Cắt chuỗi theo độ dài tường minh (`len`) bằng script Python/IDAPython để tránh đọc tràn blob `.rdata`.

## 3. Luật tiết kiệm token & Evidence
- Bỏ qua 95% hàm thuộc standard library/runtime (`runtime.*`, `std::*`, `tokio::runtime::*`) — chỉ đọc code của tác giả.
- Áp đúng struct `{char* ptr, size_t len}` cho Go/Rust slice trước khi phân tích hàm xử lý chuỗi.
- Phân tách cứng **Observed** (có `VA`/`RVA`, hex, output script) / **Inferred** / **Unknown**.

## 4. Nguồn upstream liên kết
- Repos: `EncidXVII/claude-reverse-engineering-skill`, `morluto/rea`, `sjkim1127/Reversecore_MCP`.
- Tham chiếu sâu: `skills/astrix-win-go-rust-re/references/cheatsheet.md` (chỉ đọc khi gặp ca đặc thù).
