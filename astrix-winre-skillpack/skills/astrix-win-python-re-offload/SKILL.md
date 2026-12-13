---
name: astrix-win-python-re-offload
version: "1.2"
category: python-re
description: "Giảm 80-94% token bằng cách đẩy quét tĩnh, nhận diện hằng số mật mã, tháo lắp cục bộ và giải mã hàng loạt sang Python và Reversecore_MCP."
---

# `astrix-win-python-re-offload`

## 1. Khi nào kích hoạt
- Mọi bài toán RE trên Windows cần quét hằng số crypto, trích section/resource/overlay, tháo lắp vài chục lệnh hoặc giải mã hàng trăm bản ghi.
- Khi có sẵn Python cục bộ (`pefile`, `lief`, `capstone`, `pycryptodome`) hoặc `Reversecore_MCP`.

## 2. Quy trình cốt lõi
1. Chạy `python skills/astrix-win-python-re-offload/scripts/py_quick_scan.py <target>` để nhận diện tức thì AES/RC4/ChaCha20/SHA256/TEA/Zlib/Zstd, PE nhúng và chuỗi nhạy cảm trong ≤ 40 dòng JSON.
2. Khi gọi `Reversecore_MCP`, luôn dùng cấu hình `REVERSECORE_PROFILE=tiered`, `REVERSECORE_SCHEMA_PROFILE=compact` và truyền `detail="summary"` ở lượt đầu.
3. Khi cần đọc hợp ngữ tại một RVA cụ thể mà chưa mở IDA/Ghidra: viết one-liner Python dùng `pefile`/`lief` + `capstone` disassemble đúng 30–60 lệnh quanh địa chỉ đó.
4. Thực hiện mọi phép biến đổi byte (XOR rolling, RC4, AES-GCM, custom bitshift, LZNT1/Zlib) bằng script Python chạy thật trên file thay vì tính tay.

## 3. Luật tiết kiệm token & Evidence
- Mọi script Python phục vụ triage/offload phải giới hạn stdout ≤ 40 dòng JSON hoặc lưu kết quả lớn ra đĩa.
- Ưu tiên stdlib trước, tự động tận dụng `pefile`/`lief`/`capstone`/`Crypto` khi `doctor.py` xác nhận đã cài.
- Phân tách cứng **Observed** (có `VA`/`RVA`, hex, output script) / **Inferred** / **Unknown**.

## 4. Nguồn upstream liên kết
- Repos: `sjkim1127/Reversecore_MCP`, `DietrichGebert/ponytail`, `mksglu/context-mode`.
- Scripts cục bộ: `skills/astrix-win-python-re-offload/scripts/py_quick_scan.py`.
- Tham chiếu sâu: `skills/astrix-win-python-re-offload/references/cheatsheet.md` (chỉ đọc khi gặp ca đặc thù).
