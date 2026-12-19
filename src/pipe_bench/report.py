from __future__ import annotations

from typing import Any


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Pipe Bench Report",
        f"- Status: **{report['status']}** (exit={report['exit_code']})",
        f"- Tasks: {report['tasks_count']}",
        "",
        "| Task | Status | Avg (s) | Max (s) | SLA (s) | Exits |",
        "|---|---|---:|---:|---:|---|",
    ]
    for r in report["results"]:
        exits = ",".join(str(c) for c in r["exit_codes"])
        lines.append(
            f"| {r['name']} | {r['status']} | {r['avg_sec']} | {r['max_sec_obs']} | {r['sla_max_sec']} | {exits} |"
        )
    return "\n".join(lines) + "\n"
