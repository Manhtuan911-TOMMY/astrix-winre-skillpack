# Cheatsheet — `astrix-win-token-saviour`

- **Category:** `context-efficiency`
- **Upstreams:** `vagkaratzas/token-saviour`, `mksglu/context-mode`, `rtk-ai/rtk`, `oraios/serena`, `INK-Q/agy-fast`

## Ghi chú Kỹ thuật & Mẫu Lệnh Nhanh
- Ngưỡng cứng redirect ra file tạm: `5120 bytes` (`raw_dump_redirect_threshold_bytes`).
- Gộp lượt gọi độc lập (`pe_triage.py` + `py_quick_scan.py`) trong cùng turn theo chuẩn `agy-fast` (-34% turns).
- Khi dùng `Reversecore_MCP`: đặt biến môi trường `REVERSECORE_PROFILE=tiered` và `REVERSECORE_SCHEMA_PROFILE=compact`.
