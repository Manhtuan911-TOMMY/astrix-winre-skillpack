---
name: astrix-win-frida-win-trace
version: "1.2"
category: dynamic-analysis
description: "Quan sát hành vi runtime và bắt dữ liệu rõ trước mã hóa/sau giải mã trong VM Windows bằng Frida và Frida-MCP."
---

# `astrix-win-frida-win-trace`

## 1. Khi nào kích hoạt
- Cần bắt nhanh plaintext request/response HTTPS, khóa đối xứng runtime hoặc tham số gọi hàm nội bộ trong VM Windows.
- Ứng dụng dùng TLS/custom crypto phức tạp nhưng gọi qua biên giới WinAPI (`WinHttpSendRequest`, `BCryptEncrypt`, `CryptDecrypt`, `WSASend`).

## 2. Quy trình cốt lõi
1. Viết Frida JS gọn có bộ lọc rõ ràng (chỉ log khi đúng module caller hoặc kích thước > ngưỡng), xuất kết quả dạng JSON Lines ra file log.
2. Hook cặp `onEnter` (lưu con trỏ buffer đầu ra vào `this.outPtr`) và `onLeave` (đọc dữ liệu sau khi API ghi xong như `BCryptDecrypt`, `WinHttpReadData`).
3. Với hàm nội bộ không export: dùng `Process.getModuleByName('target.exe').base.add(0xRVA)` từ kết quả phân tích tĩnh để gắn `Interceptor.attach`.
4. Đọc tóm tắt log bằng script Python (gom nhóm API + mẫu buffer hex/ASCII ngắn) thay vì stream hàng vạn dòng trace vào chat.

## 3. Luật tiết kiệm token & Evidence
- Chỉ chạy Frida bên trong máy ảo lab cô lập.
- Luôn giới hạn kích thước hexdump mỗi sự kiện (ví dụ `Math.min(len, 256)`) hoặc ghi binary blob ra đĩa.
- Phân tách cứng **Observed** (có `VA`/`RVA`, hex, output script) / **Inferred** / **Unknown**.

## 4. Nguồn upstream liên kết
- Repos: `Akhil-Chaturvedi/Frida-MCP`, `juank115/reverse-engineerskill`, `zhaoxuya520/reverse-skill`.
- Tham chiếu sâu: `skills/astrix-win-frida-win-trace/references/cheatsheet.md` (chỉ đọc khi gặp ca đặc thù).
