# 从 E4 开始重跑剩余实验(E1-E3 结果已落盘, 不重跑)。
# 先执行前 5 格 setup(config/connect/ddl/seed/harness), 再从 E4 格执行到最后一格。
# 必须用 python -u 启动(无缓冲)。任一 cell 失败即停止并返回非零退出码。
import json, os, sys, traceback, time

os.environ.setdefault("MPLBACKEND", "Agg")
os.chdir(os.path.dirname(os.path.abspath(__file__)))

nb = json.load(open("snowflake_proxy_voting_concurrency_poc.ipynb", encoding="utf-8"))
code_cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
idx_e4 = next(i for i, s in enumerate(code_cells) if "E4:" in s and "生命周期" in s)
print(f"code cells={len(code_cells)}, E4 起始格 index={idx_e4}", flush=True)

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
        print("检测到 cell 失败，后续 cell 依赖本次状态，停止执行。", flush=True)
        break

print("\n===== 剩余部分执行结束, 用时 %.0fs =====" % (time.time() - t_all), flush=True)
for i, st, dt in results:
    print(f"cell {i}: {st} ({dt}s)", flush=True)
failed = [r for r in results if r[1] == "FAILED"]
print("FAILED_CELLS:", failed, flush=True)
if failed:
    sys.exit(1)
