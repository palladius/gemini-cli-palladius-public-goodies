#!/usr/bin/env python3
"""Run local Docker-free oracle verification across all Harbor v1.4 tasks.

For each task directory under `evals/harbor/`:
1. Copies `environment/fixtures/*` into an isolated temporary APP_DIR.
2. Executes `solution/solve.sh` with `APP_DIR` pointing at the temp dir.
3. Executes `pytest` against `tests/test_state.py` with the same `APP_DIR`.

Exit code is 0 iff every Harbor task's oracle passes 100% of assertions.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def run_task(task_dir: Path) -> bool:
    name = task_dir.name
    fixtures_dir = task_dir / "environment" / "fixtures"
    solve_sh = task_dir / "solution" / "solve.sh"
    test_py = task_dir / "tests" / "test_state.py"

    for required in (task_dir / "task.toml", task_dir / "instruction.md", solve_sh, test_py):
        if not required.exists():
            print(f"[FAIL] {name}: missing required Harbor file {required.name}")
            return False

    with tempfile.TemporaryDirectory(prefix=f"harbor-oracle-{name}-") as tmp:
        app_dir = Path(tmp) / "app"
        app_dir.mkdir(parents=True, exist_ok=True)
        if fixtures_dir.exists():
            for item in fixtures_dir.iterdir():
                dest = app_dir / item.name
                if item.is_dir():
                    shutil.copytree(item, dest)
                else:
                    shutil.copy2(item, dest)

        env = os.environ.copy()
        env["APP_DIR"] = str(app_dir)
        env["PYTHONDONTWRITEBYTECODE"] = "1"

        print(f"\n=== Running Harbor oracle: {name} ===")
        solve_res = subprocess.run(["bash", str(solve_sh)], env=env, text=True)
        if solve_res.returncode != 0:
            print(f"[FAIL] {name}: solution/solve.sh exited {solve_res.returncode}")
            return False

        pytest_res = subprocess.run(
            [sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", str(test_py), "-v"],
            env=env,
            text=True,
        )
        if pytest_res.returncode != 0:
            print(f"[FAIL] {name}: pytest exited {pytest_res.returncode}")
            return False

        print(f"[PASS] {name}: oracle reward = 1")
        return True


def main() -> int:
    harbor_root = Path(__file__).resolve().parent
    task_dirs = sorted(
        d for d in harbor_root.iterdir() if d.is_dir() and (d / "task.toml").exists()
    )
    if not task_dirs:
        print(f"No Harbor tasks found in {harbor_root}")
        return 1

    results = [run_task(td) for td in task_dirs]
    passed = sum(1 for r in results if r)
    print(f"\nSummary: {passed}/{len(results)} Harbor oracle tasks passed.")
    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
