"""Strict-S0 end-to-end CLI benchmark. Does not rank native languages."""
from pathlib import Path
import hashlib
import json
import platform
import statistics
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/evidence/s0"
if (OUT / "benchmark.json").exists():
    raise SystemExit("Historical S0 measurements are preserved. Use tools/native_core_benchmark.py for a new, uniquely named run.")
INPUTS = ROOT / "benchmarks/s0"
INPUTS.mkdir(parents=True, exist_ok=True)
EXE = ROOT / "target/release/ccl.exe"
records = []
for size in [10, 100, 1000]:
    programs = {
        "sum": (f"fn main():\n    let data = 0..{size}\n    print(sum(data))\n", size * (size - 1) // 2),
        "map-filter-reduce": (f"fn main():\n    let data = 0..{size}\n    var mapped = 0..len(data)\n    for i in 0..len(data):\n        set(mut mapped, i, data[i] * 2 + 1)\n    var total = 0\n    for i in 0..len(mapped):\n        let value = mapped[i]\n        if value > 3:\n            total = total + value\n    print(total)\n", sum(2*i+1 for i in range(size) if 2*i+1>3)),
        "readonly-reuse": (f"fn total(data: Array<I64>) -> I64:\n    var value = 0\n    for i in 0..len(data):\n        value = value + data[i]\n    return value\n\nfn main():\n    let data = 0..{size}\n    print(total(data) + total(data))\n", size * (size - 1)),
    }
    for name, (source, expected) in programs.items():
        path = INPUTS / f"{name}-{size}.ccl"
        path.write_text(source, encoding="utf-8")
        samples = []
        for iteration in range(25):
            start = time.perf_counter_ns()
            result = subprocess.run([str(EXE), "run", str(path), "--json"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=30)
            elapsed = (time.perf_counter_ns() - start) / 1e6
            outcome = json.loads(result.stdout)
            if result.returncode or outcome["output"] != [str(expected)] or outcome["fault"] or outcome["stats"]["live_buffers"]:
                raise RuntimeError((name, size, result.returncode, outcome))
            if iteration >= 5:
                samples.append(elapsed)
        quartiles = statistics.quantiles(samples, n=4, method="inclusive")
        records.append(dict(workload=name, size=size, source=str(path.relative_to(ROOT)).replace("\\", "/"),
                            input_sha256=hashlib.sha256(path.read_bytes()).hexdigest(), expected=expected, samples_ms=samples,
                            median_ms=statistics.median(samples), iqr_ms=quartiles[2]-quartiles[0], runtime_stats=outcome["stats"]))
        print("BENCH", name, size, "PASS", flush=True)
data = dict(configuration="strict-s0-v1", backend="CCL reference interpreter, built in Rust release mode", platform=platform.platform(),
            input_hash_representation="raw file bytes, including original line endings",
            precision="I64; no floating workload in this suite", overflow_checks=True, bounds_checks=True, reduction="input order, left to right",
            faults="checked E_OVERFLOW/E_BOUNDS/E_DIV_ZERO; adversarial cases in tests/s0.rs", warmups=5, repetitions=20,
            measured="CLI end-to-end: process startup + source read + parse/check/IR verification + execution + output/JSON",
            excludes="compiler build time and GPU transfer; no claim of isolated execution time", battery_and_thermal_control="not controlled; smoke baseline only",
            comparison="no C++/Rust/Mojo/Python performance ranking", records=records)
environment_file = OUT / "environment.json"
if environment_file.exists():
    data["hardware"] = json.loads(environment_file.read_text(encoding="utf-8-sig"))
data["host_compiler"] = "Rust 1.100.1 x86_64-pc-windows-gnu"
data["compiler_configuration"] = "Cargo release opt-level=3, overflow-checks=true; generic target CPU; no fast-math"
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "benchmark.json").write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
