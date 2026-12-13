# Cheatsheet — `astrix-win-ida-pro-mcp`

- **Category:** `native-re`
- **Upstreams:** `HexRaysSA/ida-mcp`, `mrexodia/ida-pro-mcp`, `fosdickio/binary_ninja_mcp`

## Ghi chú Kỹ thuật & Mẫu Lệnh Nhanh
- IDAPython batch Xref template (`py_eval`): `import idautils,idc,ida_funcs; t=idc.get_name_ea_simple('BCryptDecrypt'); print('\n'.join(f'{hex(x.frm)} in {ida_funcs.get_func_name(x.frm)}' for x in idautils.XrefsTo(t)))`.
- Đổi tên an toàn trong `py_eval`: `import ida_name; ida_name.set_name(ea, 'mw_decrypt_config', ida_name.SN_NOWARN | ida_name.SN_NOCHECK)`.
