"""Project v2 goals to review files. No v1 generator or evidence writer is invoked."""
import argparse
import csv
import hashlib
import io
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MATRIX = Path("docs/traceability")
IDS = [f"N{i:02}" for i in range(1, 16)]
FIELDS = "id goal decision probe measure falsifier implementation evidence status".split()
SPEC = "SPEC.md"
DECISION = "docs/adr/0015-machine-native.md"
PLAN = "docs/planning/m0.md"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def parse(spec, table):
    lines = spec.splitlines()
    sections = [(i, m[1], m[2]) for i, line in enumerate(lines)
                if (m := re.fullmatch(r"### (N\d+) (.+)", line))]
    if [s[1] for s in sections] != IDS:
        raise ValueError("SPEC must define exactly N01–N15 in order")
    rows = list(csv.DictReader(io.StringIO(table)))
    if [r.get("id") for r in rows] != IDS:
        raise ValueError("missing, duplicate, out of order or foreign ID")
    spans = {}
    for (i, key, title), row in zip(sections, rows):
        if list(row) != FIELDS or not all(v and v.strip() == v for v in row.values()):
            raise ValueError(f"{key}: unexpected schema, whitespace or missing field")
        if row["goal"] != title or row["decision"] != "0015":
            raise ValueError(f"{key}: wrong title or decision")
        # A future evidence transition needs its own validation contract.
        if (row["implementation"], row["evidence"], row["status"]) != ("-", "-", "OPEN"):
            raise ValueError(f"{key}: v2.0 has no implementation or validation decisions")
        end = next((j for j in range(i + 1, len(lines)) if lines[j].startswith("#")), len(lines))
        while end > i and not lines[end - 1].strip():
            end -= 1
        if end <= i + 1:
            raise ValueError(f"{key}: empty goal")
        spans[key] = [i + 1, end]
    return rows, spans


def render(root):
    inputs = [SPEC, str((MATRIX / "requirements.csv").as_posix()), DECISION, PLAN]
    raw = {p: (root / p).read_bytes() for p in inputs}
    spec, table, decision, plan = (v.decode("utf-8") for v in raw.values())
    if not spec.startswith("# CCL 第二代技术规范 v2.0\n") or not decision.startswith("# ADR 0015 "):
        raise ValueError("unexpected specification or decision version")
    rows, spans = parse(spec, table)
    probes = set(re.findall(r"^## ([A-Z]\d+) ", plan, re.M))
    if probes != {r["probe"] for r in rows}:
        raise ValueError("probe/plan mismatch")
    md = ["# CCL 第二代需求追踪 v2.0", "",
          "[规范](../../SPEC.md) · [原表](requirements.csv) · [ADR 0015](../adr/0015-machine-native.md) · [验证路线](../planning/m0.md) · [原文行号与哈希](source-map.json)",
          "", "全部为开放目标，尚无第二代实现或验收证据。探针只检验所列局部命题。", "",
          "|编号|目标|首个探针|量度|反证或停止信号|状态|", "|---|---|---|---|---|---|"]
    for r in rows:
        md.append("|" + "|".join(r[k].replace("|", r"\|") for k in
                                 "id goal probe measure falsifier status".split()) + "|")

    def encode(obj):
        return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"

    return {"requirements.md": "\n".join(md) + "\n",
            "matrix-summary.json": encode(dict(version="2.0", requirements=len(rows),
                                               open=len(rows), validated=0)),
            "source-map.json": encode(dict(source=SPEC, lines_inclusive=spans,
                                           sha256={p: digest(data) for p, data in raw.items()}))}


def check(root=ROOT, write=False):
    stale = []
    for name, text in render(root).items():
        path = root / MATRIX / name
        data = text.encode("utf-8")
        if write:
            path.write_bytes(data)
        elif not path.is_file() or path.read_bytes() != data:
            stale.append(name)
    if stale:
        raise ValueError("stale v2 projections: " + ", ".join(stale))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="regenerate just the three v2 projections")
    check(write=parser.parse_args().write)
    print("CCL v2.0: N01–N15 open; 0 validated")
