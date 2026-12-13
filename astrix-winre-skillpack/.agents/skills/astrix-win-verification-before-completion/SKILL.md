---
name: astrix-win-verification-before-completion
version: "1.2"
category: verification-and-quality
description: "Thực thi quy tắc sắt Bằng chứng trước - Kết luận sau: chạy thực tế mọi script giải mã/kiểm thử và kiểm tra exit code trước khi báo hoàn thành."
---

# `astrix-win-verification-before-completion`

## 1. Khi nào kích hoạt
- Ngay trước khi tuyên bố đã giải mã xong chuỗi/config, tìm ra key/flag, khôi phục xong giao thức hoặc hoàn tất bàn giao script/luật YARA.

## 2. Quy trình cốt lõi
1. Xác định lệnh kiểm chứng thực tế chứng minh kết luận (ví dụ: chạy `python decode_config.py sample.bin`, chạy solver `angr`, chạy `unittest` hoặc kiểm tra checksum).
2. Thực thi lệnh trực tiếp trên tệp mục tiêu, đọc đầy đủ `exit_code == 0` và kiểm tra đầu ra có đúng định dạng rõ nghĩa hay vẫn là byte rác.
3. Nếu output lỗi hoặc chỉ giải mã đúng một phần, quay lại sửa thuật toán/offset/endianness cho tới khi chạy xanh hoàn toàn.
4. Đính kèm đúng dòng lệnh tái lập và kết quả thực chạy vào báo cáo bàn giao.

## 3. Luật tiết kiệm token & Evidence
- Quy tắc sắt kế thừa `obra/superpowers`: **Không có bằng chứng thực chạy mới nhất trong phiên = Không được phép tuyên bố hoàn thành**.
- Cấm viết các từ 'về mặt lý thuyết script này sẽ giải mã được' mà chưa bấm chạy script đó trên dữ liệu thật.
- Phân tách cứng **Observed** (có `VA`/`RVA`, hex, output script) / **Inferred** / **Unknown**.

## 4. Nguồn upstream liên kết
- Repos: `obra/superpowers`, `morluto/rea`, `trailofbits/skills`.
- Tham chiếu sâu: `skills/astrix-win-verification-before-completion/references/cheatsheet.md` (chỉ đọc khi gặp ca đặc thù).
