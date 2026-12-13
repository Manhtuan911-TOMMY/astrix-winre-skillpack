---
name: astrix-win-progressive-disclosure
version: "1.2"
category: context-efficiency
description: "Chia nhỏ chiến dịch dịch ngược binary lớn (>5MB, multi-DLL, multi-stage loader) thành các chặng độc lập lưu trạng thái vào AGENTS.md."
---

# `astrix-win-progressive-disclosure`

## 1. Khi nào kích hoạt
- Phân tích tệp PE lớn (> 5MB), bộ phần mềm nhiều `.exe`/`.dll` hoặc malware loader đa giai đoạn (Stage 1 → 2 → 3).
- Phiên làm việc kéo dài nhiều pha cần chống tràn cửa sổ ngữ cảnh.

## 2. Quy trình cốt lõi
1. Khởi tạo file `AGENTS.md` cho ca phân tích dựa trên mẫu `reports/case-AGENTS-template.md`.
2. Chia chiến dịch thành 5 chặng khép kín: `P1 Triage` → `P2 Unpack/Stage` → `P3 Subsystem Mapping` → `P4 Deep Decode` → `P5 Verify & Report`.
3. Cuối mỗi chặng, ghi bảng hàm đã định danh (`VA`, prototype, vai trò), struct đã khôi phục và câu hỏi mở vào `AGENTS.md`.
4. Ở chặng tiếp theo, đọc `AGENTS.md` làm nguồn trạng thái chuẩn thay vì decompile lại các hàm đã chốt.

## 3. Luật tiết kiệm token & Evidence
- Mỗi artifact trung gian (unpacked PE, decrypted config, Ghidra JSON) phải lưu kèm SHA-256 vào `AGENTS.md`.
- Chỉ mở `references/cheatsheet.md` của skill liên quan khi gặp cấu trúc đặc thù chưa giải quyết được.
- Phân tách cứng **Observed** (có `VA`/`RVA`, hex, output script) / **Inferred** / **Unknown**.

## 4. Nguồn upstream liên kết
- Repos: `EncidXVII/claude-reverse-engineering-skill`, `guelfoweb/malware-analysis-static`, `anthropics/skills`.
- Tham chiếu sâu: `skills/astrix-win-progressive-disclosure/references/cheatsheet.md` (chỉ đọc khi gặp ca đặc thù).
