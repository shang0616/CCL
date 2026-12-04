"""Run potentially crashing compiler inputs in independent bounded child processes."""
from pathlib import Path
import argparse
import ctypes
import hashlib
import json
import os
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--phase", choices=["before", "after"], required=True)
parser.add_argument("--binary", type=Path, required=True)
parser.add_argument("--configuration", choices=["debug", "release"], default="debug")
args = parser.parse_args()
exe = args.binary.resolve()
label = "robustness-before" if args.phase == "before" else "robustness-after-" + args.configuration
out = ROOT / "docs/evidence/s1" / label
work = ROOT / "target" / label
out.mkdir(parents=True, exist_ok=True)
work.mkdir(parents=True, exist_ok=True)
if os.name == "nt":
    ctypes.windll.kernel32.SetErrorMode(0x0001 | 0x0002 | 0x8000)
cases = []
for n in [32, 1000, 10000, 30000]:
    cases.append(("left-"+str(n), "fn main():\n    print("+" + ".join(["1"]*n)+")\n", [], None if n == 32 else "E_AST_DEPTH"))
for n in [16, 500]:
    cases.append(("nested-"+str(n), "fn main():\n    print("+"("*n+"1"+")"*n+")\n", [], None if n == 16 else "E_PARSE"))
cases += [
    ("large-literal", "fn main():\n    let a = ["+",".join(["1"]*10000)+"]\n    print(sum(a))\n", [], None),
    ("large-range-quota", "fn main():\n    let a = 0..1000000\n    print(sum(a))\n", ["--quota-bytes", "1024"], "E_QUOTA"),
    ("calls-default", "fn recur(n: I64) -> I64:\n    return recur(n + 1)\nfn main():\n    print(recur(0))\n", [], "E_DEPTH"),
    ("calls-unbounded-request", "fn recur(n: I64) -> I64:\n    return recur(n + 1)\nfn main():\n    print(recur(0))\n", ["--depth", "100000"], "E_LIMIT_CONFIG"),
    ("steps-exhausted", "fn main():\n    let a = [1, 2, 3]\n    while true:\n        print(sum(a))\n", ["--steps", "100"], "E_STEPS"),
    ("bad-input", "fn main():\n    let = [\n", [], "E_PARSE"),
    ("deep-block", "fn main():\n"+"".join("    "*(i+1)+"if true:\n" for i in range(100))+"    "*101+"print(1)\n", [], "E_DEPTH"),
]
records = []
if args.phase == "after":
    for command in ["check", "emit-ir"]:
        cases.append((command+"-long-left", "fn main():\n    print("+" + ".join(["1"]*10000)+")\n", [], "E_AST_DEPTH", command))
    cases.append(("deep-ir", "["*500+"0"+"]"*500, [], "E_IR", "check-ir"))
    deep_manifest = work / "deep.toml"
    deep_manifest.write_text("manifest_version=1\nx="+"["*2000+"0"+"]"*2000,encoding="utf-8")
    cases.append(("deep-manifest", "fn main():\n    print(1)\n", ["--project",str(deep_manifest)], "E_MANIFEST_SYNTAX", "check"))
for name, source, flags, expected, *override in cases:
    command_name = override[0] if override else "run"
    file = work / (name + (".ccir" if command_name=="check-ir" else ".cclng"))
    data = source.encode("utf-8")
    file.write_bytes(data)
    command = [str(exe), command_name, str(file), "--json", *([] if command_name=="check-ir" else ["--locale", "en"]), *flags]
    start = time.perf_counter()
    try:
        result = subprocess.run(command, cwd=ROOT, capture_output=True, encoding="utf-8", errors="replace", timeout=12)
        code, stdout, stderr = result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired as e:
        code, stdout, stderr = None, str(e.stdout or ""), str(e.stderr or "")
    log_prefix = out / name
    log_prefix.with_suffix(".stdout.log").write_text(stdout, encoding="utf-8")
    log_prefix.with_suffix(".stderr.log").write_text(stderr, encoding="utf-8")
    try:
        payload = json.loads(stdout)
    except json.JSONDecodeError:
        payload = {}
    diag = payload.get("diagnostic") or payload.get("fault") or {}
    controlled = code in (0, 1, 2) and bool(payload)
    passed = (code == 0 and not diag) if expected is None else code == 1 and diag.get("code") == expected
    if payload.get("stats"):
        passed = passed and payload["stats"]["live_buffers"] == 0 and payload["stats"]["live_bytes"] == 0
    record = dict(name=name, command=command, input_sha256=hashlib.sha256(data).hexdigest(), input_bytes=len(data),
        exit_code=code, duration_ms=(time.perf_counter()-start)*1000, controlled=controlled,
        diagnostic=diag, expected_after_repair=expected, passed_after_repair=passed,
        output=payload.get("output"), stats=payload.get("stats"),
        stdout=str(log_prefix.with_suffix(".stdout.log").relative_to(ROOT)).replace("\\", "/"),
        stderr=str(log_prefix.with_suffix(".stderr.log").relative_to(ROOT)).replace("\\", "/"))
    records.append(record)
    print(name, "exit", code, "diagnostic", diag.get("code"), flush=True)
report = dict(phase=args.phase, configuration=args.configuration, compiler_binary_sha256=hashlib.sha256(exe.read_bytes()).hexdigest(),
    commit_at_execution=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
    independent_processes=True, timeout_seconds=12, scope="finite adversarial cases, not a stack-safety proof",
    records=records, crashes=sum(not r["controlled"] for r in records),
    all_after_repair_expectations_pass=all(r["passed_after_repair"] for r in records))
(out / "results.json").write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print(json.dumps({k:v for k,v in report.items() if k!="records"},ensure_ascii=False))
raise SystemExit(0 if args.phase=="before" or report["all_after_repair_expectations_pass"] else 1)
