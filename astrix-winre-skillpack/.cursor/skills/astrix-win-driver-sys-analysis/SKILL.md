---
name: astrix-win-driver-sys-analysis
version: "1.2"
category: windows-internals
description: "Phân tích tĩnh và kiểm toán Windows Kernel Driver (.sys): DriverEntry, IRP dispatch, giải mã IOCTL, WDM/KMDF/Minifilter và WinDbg."
---

# `astrix-win-driver-sys-analysis`

## 1. Khi nào kích hoạt
- Tệp nhị phân có `Subsystem == NATIVE (1)` (`.sys`): WDM, KMDF, File System Minifilter, BYOVD hoặc anti-cheat/EDR driver.
- Cần giải mã bảng `IOCTL`, kiểm toán bề mặt giao tiếp User-Kernel hoặc gỡ lỗi kernel crash dump qua `windbg-mcp`.

## 2. Quy trình cốt lõi
1. Định vị `DriverEntry(DriverObject, RegistryPath)` (hoặc sau `GsDriverEntry` stub): thu thập `IoCreateDevice*`, `IoCreateSymbolicLink` (`\DosDevices\...`).
2. Ánh xạ mảng `DriverObject->MajorFunction`: đặc biệt `IRP_MJ_CREATE (0x00)`, `IRP_MJ_CLOSE (0x02)`, `IRP_MJ_DEVICE_CONTROL (0x0E)` (x64 offset `DriverObject + 0x70 + idx*8`).
3. Với KMDF tìm `WdfDriverCreate` / `WdfIoQueueCreate`; với Minifilter tìm `FltRegisterFilter` và bảng `FLT_OPERATION_REGISTRATION`.
4. Giải mã mọi hằng số 32-bit `IoControlCode` thành `(DeviceType, Access, Function, Method)` và kiểm tra lỗi nguy hiểm ở `METHOD_NEITHER`, `MmMapIoSpace`, `__readmsr`/`__writemsr`.

## 3. Luật tiết kiệm token & Evidence
- Luôn giải mã bitfield IOCTL bằng công thức Python chuẩn WDK, cấm đoán `Method` bằng mắt.
- Debug động `.sys` chỉ chạy trên VM kernel KDNET kèm VMware snapshot qua `windbg-mcp`.
- Phân tách cứng **Observed** (có `VA`/`RVA`, hex, output script) / **Inferred** / **Unknown**.

## 4. Nguồn upstream liên kết
- Repos: `guelfoweb/malware-analysis-static`, `zhaoxuya520/reverse-skill`, `memoryforensics1/windbg-mcp`.
- Tham chiếu sâu: `skills/astrix-win-driver-sys-analysis/references/cheatsheet.md` (chỉ đọc khi gặp ca đặc thù).
