# pipe-bench

Runner benchmark CLI ringan berbasis Python standard library untuk mengukur waktu eksekusi, SLA, dan *exit code* *pipeline* di Termux.

## Contoh
```bash
PYTHONPATH=src python -m pipe_bench.cli run \
  --spec config/tasks.example.json \
  --repeat 2 \
  --report-json reports/latest.json \
  --report-md reports/latest.md

