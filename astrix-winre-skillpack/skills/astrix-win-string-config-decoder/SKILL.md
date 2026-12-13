---
name: astrix-win-string-config-decoder
version: "1.2"
category: decoding
description: "Giải mã từ gốc chuỗi ẩn, stack strings, cấu hình tĩnh và Dynamic API Hashing bằng FLOSS, api_hash_lookup.py và script Python độc lập."
---

# `astrix-win-string-config-decoder`

## 1. Khi nào kích hoạt
- Tệp PE ít chuỗi rõ bất thường, xây chuỗi từng byte/dword trên stack hoặc gọi hàm giải mã chuỗi qua index/offset.
- Không dùng IAT mà duyệt `PEB->Ldr` + bảng Export rồi so sánh hằng số hash 32-bit (`0x0726774C`, `0xE553A458`...).

## 2. Quy trình cốt lõi
1. Chạy `floss -j <target> > floss.json` (nếu có) rồi lọc bằng Python lấy stack/tight/decoded strings — cấm in toàn bộ stdout FLOSS.
2. Khi gặp hằng số API hash, chạy `python skills/astrix-win-string-config-decoder/scripts/api_hash_lookup.py --hash 0x... --scan-system`.
3. Định vị hàm wrapper giải mã chuỗi trong IDA: dùng 1 lượt `py_eval` quét toàn bộ `XrefsTo(decrypt_fn)`, trích tham số `(ptr, len, key)`, giải mã hàng loạt và gắn comment vào IDB.
4. Viết script Python độc lập đọc trực tiếp section/resource/overlay của binary gốc và xuất toàn bộ bảng chuỗi/cấu hình JSON sạch.

## 3. Luật tiết kiệm token & Evidence
- Phải giải mã hàng loạt bằng Python/IDAPython cho 100% callsite, không giải mã thủ công lẻ tẻ 1–2 chuỗi rồi dừng.
- Mọi kết quả giải mã phải chạy thực tế kiểm chứng trước khi đưa vào báo cáo.
- Phân tách cứng **Observed** (có `VA`/`RVA`, hex, output script) / **Inferred** / **Unknown**.

## 4. Nguồn upstream liên kết
- Repos: `guelfoweb/malware-analysis-static`, `JoasASantos/REA-Prompts`, `mrexodia/ida-pro-mcp`.
- Scripts cục bộ: `skills/astrix-win-string-config-decoder/scripts/api_hash_lookup.py`.
- Tham chiếu sâu: `skills/astrix-win-string-config-decoder/references/cheatsheet.md` (chỉ đọc khi gặp ca đặc thù).
