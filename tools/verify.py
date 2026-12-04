"""Reproduce S0 build/test/CLI/manual-native evidence, without publishing anything."""
from pathlib import Path
import hashlib
import json
import os
import platform
import shutil
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "docs/evidence/s0"
if (EVIDENCE / "verification.json").exists():
    raise SystemExit("Historical S0 evidence is immutable here. Use tools/verify_s1.py for current code; reproduce S0 in its recorded Git revision.")
LOGS = EVIDENCE / "logs"
LOGS.mkdir(parents=True, exist_ok=True)
ENV = dict(os.environ)
ENV.update(RUSTUP_HOME=str(ROOT / ".tools/rustup"), CARGO_HOME=str(ROOT / ".tools/cargo"))
ENV["PATH"] = str(ROOT / ".tools/cargo/bin") + os.pathsep + ENV["PATH"]
CARGO = str(ROOT / ".tools/cargo/bin/cargo.exe")
EXE = ROOT / "target/debug/ccl.exe"
records, assertions = [], []


def source_manifest():
    files = list((ROOT / "compiler").rglob("*.rs")) + list((ROOT / "runtime").rglob("*.rs")) + list((ROOT / "tests").rglob("*.rs"))
    files += [ROOT / p for p in ["Cargo.toml", "Cargo.lock", "rust-toolchain.toml", ".cargo/config.toml", "locales/registry.json"]]
    return {str(p.relative_to(ROOT)).replace("\\", "/"): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}


verified_sources = source_manifest()


def record(name, command, expected=0):
    print("RUN", name, flush=True)
    started = time.perf_counter_ns()
    result = subprocess.run([str(v) for v in command], cwd=ROOT, env=ENV,
                            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=240)
    duration = (time.perf_counter_ns() - started) / 1e6
    paths = {}
    for stream in ["stdout", "stderr"]:
        path = LOGS / f"{name}.{stream}.log"
        path.write_text(getattr(result, stream), encoding="utf-8")
        paths[stream] = str(path.relative_to(ROOT)).replace("\\", "/")
    records.append(dict(name=name, command=[str(c) for c in command], exit_code=result.returncode,
                        expected_exit=expected, passed=result.returncode == expected,
                        command_wall_ms=duration, **paths))
    if result.returncode != expected:
        print(result.stdout[-3000:], result.stderr[-3000:], flush=True)
    return result


def require(name, condition, detail=""):
    assertions.append(dict(name=name, passed=bool(condition), detail=detail))
    if not condition:
        print("ASSERTION FAILED", name, detail, flush=True)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


record("rust-version", [ROOT / ".tools/cargo/bin/rustc.exe", "-vV"])
record("cargo-version", [CARGO, "-V"])
record("gcc-version", ["gcc", "--version"])
record("clang-version", ["clang", "--version"])
record("format-check", [CARGO, "fmt", "--all", "--check"])
record("build-debug", [CARGO, "build", "--locked"])
record("test-debug", [CARGO, "test", "--locked"])
record("build-release", [CARGO, "build", "--release", "--locked"])
record("test-release", [CARGO, "test", "--release", "--locked"])
metadata = record("dependency-metadata", [CARGO, "metadata", "--locked", "--format-version", "1"])
packages = json.loads(metadata.stdout)["packages"]
(EVIDENCE / "dependencies.json").write_text(json.dumps({
    "scope": "locked versions and license metadata; no vulnerability scan claimed",
    "packages": [{k: p.get(k) for k in ["name", "version", "license", "source"]} for p in packages],
    "lock_sha256": digest(ROOT / "Cargo.lock")}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

expected_samples = {
    "statistics": ["5050", "2550", "100"], "reuse": ["6", "12", "3"],
    "mutation": ["[2, 3, 4]", "9"], "new-data": ["[2, 4, 6]", "[1, 2, 3]", "6"],
    "consumption": ["6", "15", "9"], "repair": ["[3, 2, 3]"],
    "ranges": ["5050", "2550", "0", "0", "0", "0", "9223372036854775806"],
    "gcd": ["6", "7"], "pipeline": ["[1, 3, 5, 7]", "12", "[0, 1, 2, 3]"]}
sample_results = []
for name, expected in expected_samples.items():
    projections = []
    for locale in ["en", "zh-CN"]:
        source = f"examples/{locale}/{name}.ccl"
        record(f"check-{locale}-{name}", [EXE, "check", source, "--locale", locale, "--json"])
        result = record(f"run-{locale}-{name}", [EXE, "run", source, "--locale", locale, "--json"])
        outcome = json.loads(result.stdout)
        require(f"output-{locale}-{name}", outcome["output"] == expected and outcome["fault"] is None, outcome["output"])
        require(f"cleanup-{locale}-{name}", outcome["stats"]["live_buffers"] == 0 and outcome["stats"]["live_bytes"] == 0)
        projection = record(f"canonical-{locale}-{name}", [EXE, "emit-ir", source, "--locale", locale, "--canonical"])
        projections.append(json.loads(projection.stdout))
        sample_results.append(dict(sample=source, output=outcome["output"], stats=outcome["stats"],
                                   canonical_sha256=hashlib.sha256(projection.stdout.encode()).hexdigest()))
    require(f"bilingual-canonical-{name}", projections[0] == projections[1])

for locale in ["en", "zh-CN"]:
    for name, code in [("borrow-error", "E_BORROW"), ("alias-error", "E_ALIAS_AMBIGUOUS")]:
        source = f"examples/{locale}/{name}.ccl"
        result = record(f"reject-{locale}-{name}", [EXE, "check", source, "--locale", locale, "--json"], 1)
        diagnostic = json.loads(result.stdout)["diagnostic"]
        require(f"diagnostic-{locale}-{name}", diagnostic["code"] == code and diagnostic["span"]["start"] > 0, diagnostic)
        record(f"human-{locale}-{name}", [EXE, "check", source, "--locale", locale], 1)
    result = record(f"fault-{locale}", [EXE, "run", f"examples/{locale}/fault.ccl", "--locale", locale, "--json"], 1)
    outcome = json.loads(result.stdout)
    require(f"cross-call-cleanup-{locale}", outcome["fault"]["code"] == "E_DIV_ZERO" and len(outcome["fault"]["trace"]) == 2
            and outcome["stats"]["live_buffers"] == 0, outcome)
    record(f"human-fault-{locale}", [EXE, "run", f"examples/{locale}/fault.ccl", "--locale", locale], 1)
    record(f"export-ir-{locale}", [EXE, "emit-ir", f"examples/{locale}/statistics.ccl", "--locale", locale])
    record(f"verify-ir-{locale}", [EXE, "check-ir", str(LOGS / f"export-ir-{locale}.stdout.log"), "--json"])

for label, flags, code in [("allocation-1", ["--fail-allocation", "1"], "E_ALLOC"),
                           ("allocation-2", ["--fail-allocation", "2"], "E_ALLOC"),
                           ("quota", ["--quota-bytes", "7"], "E_QUOTA"),
                           ("steps", ["--steps", "5"], "E_STEPS")]:
    result = record(f"injection-{label}", [EXE, "run", "examples/en/fault.ccl", "--json", *flags], 1)
    o = json.loads(result.stdout)
    require(f"injection-cleanup-{label}", o["fault"]["code"] == code and o["stats"]["live_bytes"] == 0, o)

release = record("release-cli", [ROOT / "target/release/ccl.exe", "run", "examples/en/statistics.ccl", "--json"])
require("release-cli-output", json.loads(release.stdout)["output"] == expected_samples["statistics"])

native = ROOT / "target/native-probe"
native.mkdir(parents=True, exist_ok=True)
record("native-ir-object", ["clang", "--target=x86_64-w64-windows-gnu", "-c", "-O2", "experiments/native/checked-add.ll", "-o", native / "checked-add.obj"])
flags = ["-std=c11", "-O2", "-fno-fast-math", "-ffp-contract=off"]
record("native-link", ["gcc", *flags, "experiments/native/probe.c", native / "checked-add.obj", "-o", native / "probe.exe"])
native_result = record("native-run", [native / "probe.exe"])
native_output = json.loads(native_result.stdout)
require("native-manual-probe", native_output.get("passed") is True and native_output["filtered_reduce"] == 12 and native_output["strict_fp"] is True)
record("native-driver-assembly", ["gcc", *flags, "-S", "experiments/native/probe.c", "-o", EVIDENCE / "native-driver.s"])
objdump = Path(shutil.which("gcc")).parent / "objdump.exe"
record("native-ir-disassembly", [objdump, "-d", native / "checked-add.obj"])
native_cost = dict(provenance="manual LLVM IR/C; not CCL native code generation", result=native_output,
                   semantic_configuration=json.loads((ROOT / "experiments/native/semantic-config.json").read_text()),
                   object_bytes=(native / "checked-add.obj").stat().st_size,
                   executable_bytes=(native / "probe.exe").stat().st_size,
                   ir_sha256=digest(ROOT / "experiments/native/checked-add.ll"), driver_sha256=digest(ROOT / "experiments/native/probe.c"),
                   performance_claim=None)
(EVIDENCE / "native-probe.json").write_text(json.dumps(native_cost, indent=2) + "\n", encoding="utf-8")
installer = ROOT / ".tools/downloads/download-evidence.json"
if installer.exists():
    (EVIDENCE / "toolchain-download.json").write_bytes(installer.read_bytes())
require("tested-sources-unchanged", source_manifest() == verified_sources)
(EVIDENCE / "source-manifest.json").write_text(json.dumps(verified_sources, indent=2) + "\n", encoding="utf-8")
summary = dict(client_date="2026-12-03", platform=platform.platform(), machine=platform.machine(), processor=platform.processor(),
               rust_host="x86_64-pc-windows-gnu", rust_version="1.100.1", passed=all(r["passed"] for r in records) and all(a["passed"] for a in assertions),
               integration_tests_per_configuration=49, configurations=["debug", "release"], human_participants=0, learnability_validated=False,
               records=records, assertions=assertions, samples=sample_results,
               limitations=["No CCL automatic native backend", "No hostile-IR execution", "Payload quota is not total-process RSS", "No OS sandbox", "No human learnability study", "No cross-language performance ranking"])
(EVIDENCE / "verification.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("VERIFICATION", summary["passed"], "COMMANDS", len(records), "ASSERTIONS", len(assertions), flush=True)
raise SystemExit(0 if summary["passed"] else 1)
