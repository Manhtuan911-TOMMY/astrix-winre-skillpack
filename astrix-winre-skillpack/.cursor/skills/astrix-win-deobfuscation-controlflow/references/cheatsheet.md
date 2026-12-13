# Cheatsheet — `astrix-win-deobfuscation-controlflow`

- **Category:** `deobfuscation`
- **Upstreams:** `mrexodia/ida-pro-mcp`, `zhaoxuya520/reverse-skill`, `sandbornm/angr_mcp`

## Ghi chú Kỹ thuật & Mẫu Lệnh Nhanh
- MBA rút gọn kinh điển: `(x | y) + (x & y) == x + y`; `(x ^ y) + 2*(x & y) == x + y`; `(x | ~y) - (~x & y) == x - y - 1`.
- Z3 kiểm chứng Opaque Predicate trong 3 dòng Python: `s=Solver(); s.add(cond != True); print('ALWAYS_TRUE' if s.unsat() else s.model())`.
