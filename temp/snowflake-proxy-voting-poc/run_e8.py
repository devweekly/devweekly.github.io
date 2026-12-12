#!/usr/bin/env python3
"""Run only the independent E8 SMALL concurrency sweep.

This runner deliberately skips E1-E7 and the Account Usage diagnostics.
Required environment variables are the same as the Notebook:
SNOWFLAKE_ACCOUNT, SNOWFLAKE_USER, and key-pair/password authentication settings.
"""
import json
import os
import sys
import time
import traceback

os.environ.setdefault("MPLBACKEND", "Agg")
os.chdir(os.path.dirname(os.path.abspath(__file__)))

NOTEBOOK = "snowflake_proxy_voting_concurrency_poc.ipynb"
with open(NOTEBOOK, encoding="utf-8") as f:
    notebook = json.load(f)

cells = {
    cell.get("id"): cell
    for cell in notebook.get("cells", [])
    if cell.get("cell_type") == "code"
}
plan = [
    "02-config",   # configuration and imports
    "03-connect",  # connection factory
    "05-ddl",      # RUN_SETUP=False: no DDL is executed
    "06-seed",     # isolated test-data helpers
    "07-harness",  # measurement helpers
    "16e-e8",      # only the new E8 experiment
]
missing = [cell_id for cell_id in plan if cell_id not in cells]
if missing:
    raise RuntimeError(f"Notebook is missing required cell IDs: {missing}")

def display(value, *args, **kwargs):
    if hasattr(value, "to_string"):
        print(value.to_string(index=False), flush=True)
    else:
        print(value, flush=True)

namespace = {"__name__": "__main__", "display": display}
started = time.time()

for cell_id in plan:
    source = "".join(cells[cell_id].get("source", []))
    print(f"\n===== E8 runner: {cell_id} =====", flush=True)
    try:
        exec(compile(source, f"{NOTEBOOK}:{cell_id}", "exec"), namespace)
        print(f"===== {cell_id}: OK =====", flush=True)
    except Exception:
        print(f"===== {cell_id}: FAILED =====", flush=True)
        traceback.print_exc()
        sys.exit(1)

print(
    f"\nE8 finished in {time.time() - started:.1f}s. "
    "E1-E7 were not executed.",
    flush=True,
)
