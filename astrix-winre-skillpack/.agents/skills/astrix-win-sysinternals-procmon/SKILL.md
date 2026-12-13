---
name: astrix-win-sysinternals-procmon
version: "1.2"
category: dynamic-analysis
description: "Lập hồ sơ hành vi cấp hệ điều hành trong VM Windows cô lập bằng bộ công cụ Sysinternals (ProcMon, Autoruns, TCPView)."
---

# `astrix-win-sysinternals-procmon`

## 1. Khi nào kích hoạt
- Cần lập bản đồ nhanh toàn bộ file, khóa Registry, tiến trình con, mutex, named pipe và kết nối mạng mà binary tạo ra trong VM.
- Kiểm tra lỗi DLL Hijacking (`NAME NOT FOUND` trong `ProcMon`) hoặc cơ chế persistence (`Autoruns`).

## 2. Quy trình cốt lõi
1. Trong VM đã snapshot, bật `ProcMon` với bộ lọc chặt theo `Process Name` / `PID` (loại bỏ nhiễu hệ thống Windows) và xuất ra CSV/XML.
2. Viết script Python gom nhóm CSV `ProcMon` theo loại tác vụ: `WriteFile`, `RegSetValue`, `Process Create`, `TCP Connect` và DLL `NAME NOT FOUND`.
3. Dùng `Process Explorer` / `Strings` trên memory image để kiểm tra command-line thực, biến môi trường, Mutant (Mutex) và Section/Pipe handles.
4. Chạy `Autoruns` diff trước/sau thực thi để ghi nhận toàn bộ điểm neo khởi động cùng hệ thống (Run keys, Scheduled Tasks, Services, WMI, COM hijack).

## 3. Luật tiết kiệm token & Evidence
- Tuyệt đối không mở trực tiếp file CSV ProcMon vài chục MB bằng tool đọc file của LLM — bắt buộc tổng hợp bằng Python trước.
- Mọi phát hiện hành vi động phải nối ngược về hàm/RVA tương ứng trong binary nếu cần viết báo cáo RE sâu.
- Phân tách cứng **Observed** (có `VA`/`RVA`, hex, output script) / **Inferred** / **Unknown**.

## 4. Nguồn upstream liên kết
- Repos: `juank115/reverse-engineerskill`, `mrphrazer/agentic-malware-analysis`.
- Tham chiếu sâu: `skills/astrix-win-sysinternals-procmon/references/cheatsheet.md` (chỉ đọc khi gặp ca đặc thù).
