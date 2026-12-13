---
name: astrix-win-x64dbg-debugging
version: "1.2"
category: dynamic-analysis
description: "Gỡ lỗi động có kiểm soát trong VM Windows cô lập bằng x64dbg-mcp và windbg-mcp để bắt khóa runtime, OEP và vùng nhớ giải mã."
---

# `astrix-win-x64dbg-debugging`

## 1. Khi nào kích hoạt
- Đã có giả thuyết tĩnh cụ thể (VA/RVA) nhưng khóa/payload được tính động từ môi trường hoặc cần unpack/dump vùng nhớ thực.
- Phân tích Time-Travel Debugging (TTD), crash dump hoặc điều khiển VMware snapshot qua `windbg-mcp`.

## 2. Quy trình cốt lõi
1. Xác nhận môi trường thực thi là **VM Windows cô lập đã chụp snapshot**; tuyệt đối không chạy mẫu nghi vấn trên máy thật.
2. Đặt breakpoint chính xác theo RVA đã tìm từ bước tĩnh qua `x64dbg-mcp` (ưu tiên Hardware Breakpoint trên dữ liệu/OEP để tránh sửa byte `0xCC` bị CRC check phát hiện).
3. Khi kiểm tra anti-debug (`IsDebuggerPresent`, `PEB.BeingDebugged`, `NtQueryInformationProcess(ProcessDebugPort=7)`, `RDTSC`): dùng ScyllaHide hoặc patch thanh ghi trả về có kiểm soát.
4. Trích vùng nhớ đã giải mã/key (`DumpModule` / `savedata`) ra file để kiểm chứng lại với script Python tĩnh.

## 3. Luật tiết kiệm token & Evidence
- Không single-step mù quáng hàng trăm lượt qua MCP (vừa tốn token vừa chậm) — luôn đặt conditional/API breakpoint nhảy thẳng tới điểm quyết định.
- Mọi thao tác sửa thanh ghi/bộ nhớ khi debug phải ghi nhận lại để phân biệt hành vi tự nhiên và hành vi cưỡng bức.
- Phân tách cứng **Observed** (có `VA`/`RVA`, hex, output script) / **Inferred** / **Unknown**.

## 4. Nguồn upstream liên kết
- Repos: `duty1g/x64dbg-mcp-server`, `Wasdubya/x64dbgMCP`, `memoryforensics1/windbg-mcp`.
- Tham chiếu sâu: `skills/astrix-win-x64dbg-debugging/references/cheatsheet.md` (chỉ đọc khi gặp ca đặc thù).
