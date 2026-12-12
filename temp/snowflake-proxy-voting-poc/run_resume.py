# 从 E4 开始续跑剩余实验(E1-E3 已跑完落盘)。先执行前 5 个代码格 setup, 再从 E4 格执行到最后一格。
# 必须用 python -u 启动。任一格失败立即停止并返回非零码。
import json, os, sys, traceback, time

os.environ.setdefault("MPLBACKEND", "Agg")
os.chdir(os.path.dirname(os.path.abspath(__file__)))

nb = json.load(open("snowflake_proxy_voting_concurrency_poc.ipynb", encoding="utf-8"))
code_cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
idx_e4 = next(i for i, s in enumerate(code_cells) if "完整生命周期" in s and "E4" in s.splitlines()[0])
print(f"code cells={len(code_cells)}, E4 起始 code index={idx_e4}", flush=True)

ns = {"__name__": "__main__", "display": lambda *a: print(a[0] if a else "", flush=True)}
results = []
t_all = time.time()
for i in list(range(0, 5)) + list(range(idx_e4, len(code_cells))):
    src = code_cells[i]
    print(f"\n===== CELL {i}: {src.splitlines()[0][:60]} =====", flush=True)
    t0 = time.time()
    try:
        exec(compile(src, f"cell_{i}", "exec"), ns)
        dt = time.time() - t0
        print(f"===== CELL {i} OK ({dt:.0f}s) =====", flush=True)
        results.append((i, "OK", round(dt)))
    except Exception:
        dt = time.time() - t0
        print(f"===== CELL {i} FAILED ({dt:.0f}s) =====", flush=True)
        traceback.print_exc()
        results.append((i, "FAILED", round(dt)))
        print("检测到 cell 失败，停止执行。", flush=True)
        break

print("\n===== 执行结束, 用时 %.0fs =====" % (time.time() - t_all), flush=True)
for i, st, dt in results:
    print(f"cell {i}: {st} ({dt}s)", flush=True)
failed = [r for r in results if r[1] == "FAILED"]
print("FAILED_CELLS:", failed, flush=True)
if failed:
    sys.exit(1)
