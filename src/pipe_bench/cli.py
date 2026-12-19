from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .report import render_markdown
from .runner import run_benchmark


def _load_tasks(spec_path: Path) -> list[dict]:
    resolved = spec_path.expanduser().resolve()
    if not resolved.is_file():
        raise FileNotFoundError(f"Spec tidak ditemukan: {resolved}")
    data = json.loads(resolved.read_text(encoding="utf-8"))
    if not isinstance(data, list) or not data:
        raise ValueError("Spec JSON harus berupa list task non-kosong")
    return data


def cmd_run(args: argparse.Namespace) -> int:
    if args.spec:
        tasks = _load_tasks(Path(args.spec))
    else:
        if not args.cmd:
            print("Error: gunakan --spec atau -- CMD...", file=sys.stderr)
            return 3
        cmd = args.cmd[1:] if args.cmd and args.cmd[0] == "--" else args.cmd
        tasks = [
            {
                "name": args.name,
                "cwd": args.cwd,
                "cmd": cmd,
                "max_sec": args.max_sec,
            }
        ]

    report = run_benchmark(tasks=tasks, repeat=args.repeat)
    md = render_markdown(report)

    if args.report_json:
        rj = Path(args.report_json)
        rj.parent.mkdir(parents=True, exist_ok=True)
        rj.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    if args.report_md:
        rm = Path(args.report_md)
        rm.parent.mkdir(parents=True, exist_ok=True)
        rm.write_text(md, encoding="utf-8")

    print(md)
    return int(report["exit_code"])


def cmd_summary(args: argparse.Namespace) -> int:
    tasks = _load_tasks(Path(args.spec))
    report = run_benchmark(tasks=tasks, repeat=args.repeat)
    print(
        json.dumps(
            {
                "status": report["status"],
                "exit_code": report["exit_code"],
                "tasks_count": report["tasks_count"],
                "results": [
                    {"name": r["name"], "status": r["status"], "avg_sec": r["avg_sec"]}
                    for r in report["results"]
                ],
            },
            indent=2,
        )
    )
    return int(report["exit_code"])


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="pipe-bench", description="CLI pipeline benchmark runner")
    sub = p.add_subparsers(dest="command", required=True)

    rn = sub.add_parser("run", help="Jalankan benchmark dari --spec atau command tunggal")
    rn.add_argument("--spec", help="Path file JSON daftar task")
    rn.add_argument("--name", default="adhoc")
    rn.add_argument("--cwd")
    rn.add_argument("--max-sec", type=float, default=30.0)
    rn.add_argument("--repeat", type=int, default=1)
    rn.add_argument("--report-json")
    rn.add_argument("--report-md")
    rn.add_argument("cmd", nargs=argparse.REMAINDER)
    rn.set_defaults(func=cmd_run)

    sm = sub.add_parser("summary", help="Ringkasan JSON benchmark")
    sm.add_argument("--spec", required=True)
    sm.add_argument("--repeat", type=int, default=1)
    sm.set_defaults(func=cmd_summary)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except (FileNotFoundError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
