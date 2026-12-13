---
name: astrix-win-crypto-protocol-re
version: "1.2"
category: decoding
description: "Nhận diện và tái tạo thuật toán mật mã, Windows CNG/CryptoAPI, luồng nén và giao thức nhị phân tùy chỉnh."
---

# `astrix-win-crypto-protocol-re`

## 1. Khi nào kích hoạt
- `py_quick_scan.py` phát hiện S-Box/hằng số crypto hoặc binary gọi `BCrypt*`, `NCrypt*`, `CryptDecrypt`, `SystemFunction032`, `RtlDecompressBuffer`.
- Cần bóc tách cấu trúc gói tin mạng C2/IPC, file lưu trữ độc quyền, TLV, Protobuf hoặc MessagePack.

## 2. Quy trình cốt lõi
1. Đối chiếu `crypto_and_magic_hits` từ `py_quick_scan.py`: kiểm tra hằng số có bị biến đổi nhẹ không (custom S-Box, custom ChaCha constant, TEA delta).
2. Truy vết luồng khóa (Key Schedule & KDF): xác định nguồn `Key`, `IV/Nonce`, `Salt`, số vòng lặp PBKDF2/SHA256 và mode (`CBC`, `GCM`, `CTR`).
3. Kiểm tra lớp nén trước/sau mã hóa: `RtlDecompressBuffer` (`COMPRESSION_FORMAT_LZNT1=2`, `XPRESS=3`, `XPRESS_HUFF=4`), `Zlib` (`0x78 0x9C`), `Zstd` (`0xFD2FB528`).
4. Phân tích parser đọc byte stream để dựng schema gói tin (`Magic | Version | Length | CmdID | Payload | Checksum`) và viết codec Python hai chiều.

## 3. Luật tiết kiệm token & Evidence
- Luôn kiểm tra endianness, padding (PKCS#7 vs zero-pad) và thứ tự `Compress -> Encrypt` hay `Encrypt -> Sign`.
- Kiểm chứng codec Python trên ít nhất 1 mẫu buffer/file thực trích từ binary hoặc pcap.
- Phân tách cứng **Observed** (có `VA`/`RVA`, hex, output script) / **Inferred** / **Unknown**.

## 4. Nguồn upstream liên kết
- Repos: `JoasASantos/REA-Prompts`, `trailofbits/skills`, `sjkim1127/Reversecore_MCP`.
- Tham chiếu sâu: `skills/astrix-win-crypto-protocol-re/references/cheatsheet.md` (chỉ đọc khi gặp ca đặc thù).
