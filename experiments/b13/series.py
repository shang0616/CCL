"""Fixed public edits, fresh controls and independent checks after each S0 return."""
from hashlib import sha256
from pathlib import Path
from time import perf_counter_ns
import json

from experiments.b12.protocol import field, names, need, packet, reference, unpack
from experiments.b12.review import verify as resolve
from experiments.b13.review import verify

CASES = json.loads(Path(__file__).with_name("cases.json").read_bytes())
MODES = ("full", "whole", "part")


def tape(seq, mode):
    return [mode, len(seq), *(n for d in seq for n in field(packet(d)))]


def fresh(call, seq, split):
    pairs = []
    for i, d in enumerate(seq, 1):
        if split:
            leaves = [(name, bytes(call(f"{i}/leaf{j}", "leaf", program)))
                      for j, (name, program) in enumerate(d[:2])]
            pair = (bytes(call(f"{i}/definitions", "coff", names(leaves))),
                    bytes(call(f"{i}/reference", "ref", reference(*d[2:]))))
        else:
            out = call(str(i), "pair", packet(d))
            if out == [-1]:
                pairs.append(None)
                continue
            pair = unpack(out)
        resolve(d, *pair)
        pairs.append(pair)
    return pairs


def plain(rows):
    return [None if r.get("rejected") else (r["definition"], r["reference"]) for r in rows]


def summary(rows):
    return [{k: sha256(v).hexdigest() if isinstance(v, bytes) else v for k, v in row.items()}
            for row in rows]


def batch(call, seq, mode):
    frame = tape(seq, mode)
    out = call("edits", "edits", frame)
    return verify(seq, mode, frame, out), out


def hand(call):
    x = ["nova", [0, 1, -1, 0, 0]]
    y = ["core", [1, 0, -1, 1, 0]]
    a = [x, y, "key", ["core", 9]]
    b = [["nova", [0, 1, -1, 2, 502]], *a[1:]]
    seq = [a, b, [x, y, "key", ["core", -3]], a]
    oracle = fresh(call, seq, False)
    need(oracle[0] == oracle[3] and oracle[0][1] == oracle[1][1] and oracle[2] is None, "hand")
    for i, name in enumerate(MODES):
        rows, words = batch(lambda k, s, f: call(name, s, f), seq, i)
        need(plain(rows) == oracle and [r.get("offset") for r in rows] == [16, 32, None, 16],
             "hand scope", name)
    need(rows[1]["origins"] == [2, 1] and rows[3]["origins"] == [4, 4], "cold rebuild")
    # Keep the bytes untouched and relabel the reused piece as a new generation.
    forged = words.copy()
    forged[5 + sum(map(len, oracle[0])) + 2] = 2
    try:
        verify(seq, 2, tape(seq, 2), forged)
    except ValueError:
        pass
    else:
        raise ValueError("missed false new origin")
    for key, data in (("cut", tape(seq, 2)[:-1]), ("mode", tape(seq, 3))):
        need(call(key, "edits", data) == [-2], key)
    planned = sum(len(seq) * (1 if name == "fence" else 5) + 3 + int(name in ("layout", "fence"))
                  for name, seq in CASES.items())
    return dict(hand=summary(rows), forged_origin_rejected=True, planned=planned)


def main_batch(call, timings):
    results = {}
    for j, (name, seq) in enumerate(CASES.items()):
        def measured(lane, run):
            key = name + "/" + lane
            start = perf_counter_ns()
            result = run(lambda k, s, f: call(key + "/" + k, s, f))
            timings[key] = perf_counter_ns() - start
            return result

        oracle = measured("single", lambda c: fresh(c, seq, False))
        if name != "fence":
            need(oracle == measured("split", lambda c: fresh(c, seq, True)), "split", name)
        need([i for i, v in enumerate(oracle, 1) if v is None] == ([2,4] if name == "fence" else []),
             "reject", name)
        results[name] = {}
        for k in range(3):
            mode = (j + k) % 3
            rows, _ = measured(MODES[mode], lambda c: batch(c, seq, mode))
            need(plain(rows) == oracle, "byte mismatch", name, mode)
            results[name][MODES[mode]] = summary(rows)
        if name in ("layout", "fence"):
            prefix, _ = measured("prefix", lambda c: batch(c, seq[:3], 2))
            need(summary(prefix) == results[name]["part"][:3], "future suffix", name)
    layout = results["layout"]["part"]
    need([v["offset"] for v in layout] == [16,32,32,32,16] and
         layout[1]["definition"] == layout[2]["definition"] and
         layout[1]["origins"] != layout[2]["origins"], "layout")
    return results
