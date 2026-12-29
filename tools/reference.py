"""Read the pilot catalog. Only an explicit --ccl runs a fixed, local S0 example."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
CATALOG = "docs/reference/catalog.json"
SOURCES = {"docs/rfc/0004-host-bound-integer-input-v1.md", "runtime/interpreter.rs",
           "tests/bound_input.rs"}
DOMAINS = set("spec primitives types construction resources scheduling library compiler "
              "hardware bootstrap invention verification cases cost".split())
PROGRAM = "#!ccl locale=en\nfn main():\n    let data = read_ints()\n    print(sum(data))\n"
MAX = (1 << 63) - 1
MIN = -(1 << 63)


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def oracle(values):
    # Independent of the interpreter: all prefixes use unbounded mathematical sums.
    for end in range(1, len(values) + 1):
        if not MIN <= sum(values[:end]) <= MAX:
            return {"output": [], "fault": "E_OVERFLOW"}
    return {"output": [str(sum(values))], "fault": None}


def check(data, root=ROOT):
    require(data["format"] == "ccl.reference/0.1" and data["governance"] == "2.1",
            "unsupported catalog version")
    require(set(data["domains"]) == DOMAINS and all(data["domains"].values()), "domain drift")
    require(data["v2_defined_entries"] == 0 and len(data["entries"]) == 1, "pilot scope")
    entry = data["entries"][0]
    require((entry["id"], entry["version"], entry["scope"], entry["domain"], entry["verification"])
            == ("s0.core.array.sum", "1", "S0_REFERENCE_ONLY", "primitives", "s0-sum-cli-v1"),
            "incorrect reference scope, identity or verification method")
    require(entry["inputs"] == ["Array<I64>"] and entry["outputs"] == ["I64"]
            and entry["requires"] == ["s0-bound-input-v1", "Array<I64>"], "signature drift")
    for field in ("semantics", "conditions", "effects", "limits", "resources"):
        require(isinstance(entry.get(field), str) and entry[field].strip(), field)
    require(entry["errors"].get("E_OVERFLOW"), "missing error contract")
    require(set(entry["sources"]) == SOURCES, "missing or unknown source")
    for path, expected in entry["sources"].items():
        original = root / path
        if path == "runtime/interpreter.rs":
            # The S0 receipt predates the in-memory binding. Verify both identities.
            sources = json.loads((root / "docs/evidence/live/sources.json").read_bytes())
            require(hashlib.sha256(original.read_bytes()).hexdigest() == sources["source_files"][path],
                    "review source drift: " + path)
            original = root / "docs/history/pre-live/interpreter.rs.txt"
        require(hashlib.sha256(original.read_bytes()).hexdigest() == expected,
                "review source drift: " + path)
    cases = entry["cases"]
    require([c["role"] for c in cases] == ["ordinary", "counterexample", "reordered"],
            "missing paired cases")
    for case in cases:
        raw = case["input"]
        require(isinstance(raw, list) and 1 <= len(raw) <= 16, "pilot input size")
        numbers = [int(value) for value in raw]
        require(all(str(n) == v and MIN <= n <= MAX for n, v in zip(numbers, raw)), "invalid I64")
        require(case["expect"] == oracle(numbers), "prefix expectation mismatch")
    ordinary, bad, good = cases
    require(sorted(bad["input"]) == sorted(good["input"]) and bad["expect"]["fault"]
            and not good["expect"]["fault"] and not ordinary["expect"]["fault"],
            "cases do not distinguish prefix and final overflow")
    return entry


def verify_cli(exe, entry):
    exe = exe.resolve(strict=True)
    results = []
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        source = path / "sum.cclng"
        source.write_bytes(PROGRAM.encode())
        inputs = path / "numbers.txt"
        for case in entry["cases"]:
            inputs.write_bytes(("\n".join(case["input"]) + "\n").encode("ascii"))
            proc = subprocess.run([exe, "run", source, "--no-project", "--input", inputs, "--json"],
                                  cwd=path, capture_output=True, timeout=5)
            report = json.loads(proc.stdout)
            fault = report["fault"]
            actual = {"output": report["output"], "fault": None if fault is None else fault["code"]}
            require(actual == case["expect"] and proc.returncode == int(fault is not None)
                    and report["stats"]["live_buffers"] == 0,
                    f"{case['role']}: inconsistent CLI behavior: {report}")
            results.append({"role": case["role"], "input": case["input"], "exit": proc.returncode,
                            "stderr": proc.stderr.decode("utf-8"), "actual": report})
    return {"exe_sha256": hashlib.sha256(exe.read_bytes()).hexdigest(), "program": PROGRAM,
            "entry": entry["id"], "version": entry["version"], "results": results,
            "catalog_sha256": hashlib.sha256((ROOT / CATALOG).read_bytes()).hexdigest(),
            "checker_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--get", help="exact id@version")
    options.add_argument("--ccl", type=Path, help="explicit path to a trusted local S0 executable")
    args = parser.parse_args()
    catalog = json.loads((ROOT / CATALOG).read_text("utf-8"))
    item = check(catalog)
    if args.get:
        if args.get != f"{item['id']}@{item['version']}":
            parser.error("unknown reference or version")
        result = item
    elif args.ccl:
        result = verify_cli(args.ccl, item)
    else:
        result = {"scope": item["scope"], "static": "ok", "behavior": "not run",
                  "domains": len(DOMAINS), "v2_defined_entries": 0}
    print(json.dumps(result, ensure_ascii=False))
