from __future__ import annotations

import os
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def run_benchmark(
    tasks: list[dict[str, Any]],
    repeat: int = 1,
) -> dict[str, Any]:
    runs = max(1, repeat)
    results: list[dict[str, Any]] = []

    for task in tasks:
        name = str(task["name"])
        cmd = [str(x) for x in task["cmd"]]
        cwd_raw = task.get("cwd")
        cwd = str(Path(cwd_raw).expanduser().resolve()) if cwd_raw else None
        max_sec = float(task.get("max_sec", 30.0))

        env = os.environ.copy()
        for k, v in (task.get("env") or {}).items():
            env[str(k)] = str(v)

        durations: list[float] = []
        exit_codes: list[int] = []
        stderr_tails: list[str] = []

        for _ in range(runs):
            t0 = time.perf_counter()
            proc = subprocess.run(
                cmd,
                cwd=cwd,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            elapsed = time.perf_counter() - t0
            durations.append(elapsed)
            exit_codes.append(proc.returncode)
            if proc.stderr:
                stderr_tails.append(proc.stderr.strip().splitlines()[-1])

        avg_sec = sum(durations) / len(durations)
        max_sec_obs = max(durations)
        min_sec_obs = min(durations)
        any_fail = any(code != 0 for code in exit_codes)
        over_sla = max_sec_obs > max_sec

        if any_fail:
            task_status = "FAIL"
        elif over_sla:
            task_status = "WARN"
        else:
            task_status = "OK"

        results.append(
            {
                "name": name,
                "status": task_status,
                "runs": runs,
                "exit_codes": exit_codes,
                "min_sec": round(min_sec_obs, 4),
                "avg_sec": round(avg_sec, 4),
                "max_sec_obs": round(max_sec_obs, 4),
                "sla_max_sec": max_sec,
                "last_stderr": stderr_tails[-1] if stderr_tails else "",
            }
        )

    statuses = [r["status"] for r in results]
    if "FAIL" in statuses:
        overall_status, exit_code = "FAIL", 2
    elif "WARN" in statuses:
        overall_status, exit_code = "WARN", 1
    else:
        overall_status, exit_code = "OK", 0

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "status": overall_status,
        "exit_code": exit_code,
        "tasks_count": len(results),
        "results": results,
    }
