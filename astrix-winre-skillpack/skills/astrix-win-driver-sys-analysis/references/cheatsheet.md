# Cheatsheet — `astrix-win-driver-sys-analysis`

- **Category:** `windows-internals`
- **Upstreams:** `guelfoweb/malware-analysis-static`, `zhaoxuya520/reverse-skill`, `memoryforensics1/windbg-mcp`

## Ghi chú Kỹ thuật & Mẫu Lệnh Nhanh
- Công thức giải mã IOCTL Python: `dev=(c>>16)&0xFFFF; acc=(c>>14)&3; fn=(c>>2)&0xFFF; meth=c&3` (`0=BUFFERED, 1=IN_DIRECT, 2=OUT_DIRECT, 3=NEITHER`).
- IOCTL Buffer locations (`IRP`): `METHOD_BUFFERED` -> `Irp->AssociatedIrp.SystemBuffer`; `METHOD_NEITHER` -> `Parameters.DeviceIoControl.Type3InputBuffer` & `Irp->UserBuffer` (cần `ProbeForRead`/`Write`!).
- Dangerous primitives (BYOVD): `MmMapIoSpace`, `ZwMapViewOfSection(\Device\PhysicalMemory)`, `ZwOpenProcess` + `ZwTerminateProcess`, `wrmsr`.
