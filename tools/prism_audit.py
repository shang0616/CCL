"""Prism offline audit. Do not execute the simulator, launcher or compiler."""
import json
import math
from pathlib import Path
from random import Random

from pulse_audit import sha, line
from splice_audit import costs, lines, PARENT
from tally_audit import unpack_zip

HERE = "docs/evidence/prism/"
INDEX = HERE + "index.json"
DATA = "experiments/prism/"
SRC = ["prism/probe.cclng", "prism/probe.plan", DATA+"contract.json", DATA+"run.ps1", DATA+"world.py"]
FOLLOW = [DATA+"counter.py", DATA+"counter.ps1"]
FILES = SRC + [HERE+path for path in ("v01/result.json", "v01/inputs.zip", "v02/result.json", "review.json")] + [DATA+"prepare.ps1"] + FOLLOW + [HERE+"v03/result.json"]
SEEDS = (271, 443, 601, 829, 997)
IMAGE = "388B8FDB8EF624D20480FE0E860FBE3A338376AE26BB6B21D5721016B0C18B65"


def require(ok, what):
    if not ok:
        raise ValueError("prism "+what)


def dot(x, y):
    return sum(a*b for a, b in zip(x, y))


def squared(x, y):
    return sum((a-b)**2 for a, b in zip(x, y))


def sensors(seed):
    """Reconstruct hidden target and distractor first, then their wire order."""
    rng, key, new = (Random(seed+i) for i in (0, 30000, 70000))
    def draw(n):
        return [2*rng.random()-1 for _ in range(n)]
    banks = []
    for _ in range(24):
        banks.append((draw(3), rng.choice([-1.25, 1.25])))
    def channel(offset, z, q, noise):
        return [15*math.tanh(dot(a, z)+w*q+0.065*e)
                for (a, w), e in zip(banks[offset:], noise)]
    x, y, independent, trials = [], [], [], []
    for _ in range(24):
        a, b, c, d = draw(3), draw(1)[0], draw(12), draw(12)
        x.append(channel(0, a, b, d))
        y.append(channel(12, a, b, c))
        independent.append(channel(12, a, 2*new.random()-1, c))
    for i in range(48):
        z, other, bg = draw(3), draw(3), draw(2)
        probe, n1, n2 = channel(0, z, bg[0], draw(12)), draw(12), draw(12)
        trials.append((probe, z, other, bg, n1, n2, key.choice([0, 1])))
    for arm in 'ABCDSTEF'+('iv' if seed == 271 else ''):
        train_y = independent if arm in 'CDF' else y[1:]+y[:1] if arm in 'ST' else y
        third = Random(seed+90000)
        queries = []
        for i, (probe, z, other, bg, n1, n2, answer) in enumerate(trials):
            f = int(arm in 'BDT' and i >= 16)
            if i >= 16 and arm in 'EF':
                bg = [third.uniform(-1, 1)]*2
            opts = [channel(12, z, bg[f], n1), channel(12, other, bg[1-f], n2)]
            if answer != (arm == 'v'):
                opts.reverse()
            queries.append((probe, *opts, answer ^ int(arm in 'iv')))
        yield dict(i='invert', v='swap').get(arm, arm+str(seed)), list(zip(x, train_y)), queries


def margin(history, x, a, b):
    # Dual form: search the original exemplars, no matrix materialization.
    return sum(dot(x, v)*(dot(w, a)-dot(w, b)) for v, w in history)


def assess(history, queries):
    def q(x):
        return tuple(map(round, x))
    data = [(q(a), q(b)) for a, b in history]
    wire = ''.join(line(*(v+15 for v in a+b)) for a, b in data)
    output, correct, rows = '', [], []
    for i, (u, l, r, answer) in enumerate(queries):
        x, a, b = map(q, (u, l, r))
        wire += line(*(v+15 for v in x+a+b)) + line(answer)
        score = margin(data, x, a, b)
        pick = int(score < 0)
        n = 1+sum(correct)
        output += line(1, score, pick, n, i+2)
        ok = int(pick == answer)
        if i >= 16:
            nearest = min(data, key=lambda p: squared(p[0], x))[1]
            dbl = int(margin(history, u, l, r) < 0)
            prob = n/(i+2)
            require(x not in dict(data) and a != b, "test collision")
            rows.append(dict(
                hit=ok, ties=int(score == 0), raw=int((dot(x, a) < dot(x, b)) == answer),
                nearest=int((squared(a, nearest) > squared(b, nearest)) == answer),
                left=1-answer, double=int(dbl == answer), quantized_changes=int(pick != dbl),
                wrong_confident=int(prob >= 0.8 and not ok), brier=(prob-ok)**2,
                frozen=((1+sum(correct[:16]))/18-ok)**2, recent=((1+sum(correct[-8:]))/10-ok)**2))
        correct.append(ok)
    return wire, output, rows


def analyze(calls):
    groups = {arm: [] for arm in 'ABCDSTEF'}
    for seed in SEEDS:
        for tag, hist, tests in sensors(seed):
            wire, output, rows = assess(hist, tests)
            c = calls[tag]
            require((c["image"], c["stdin"], c["stdout"]) == (IMAGE, wire, output), "trace "+tag)
            if tag[0] in groups:
                groups[tag[0]].append(rows)
    first = calls['A271']
    prefix = ''.join(first['stdin'].splitlines(True)[:25])
    reply = first['stdout'].splitlines(True)[0]
    for tag, data, previous in [('range', '31'+prefix[prefix.index(' '):], ''),
                                ('short', prefix, reply), ('badkey', prefix+'2\n', reply),
                                ('extra', first['stdin']+'0\n', first['stdout'])]:
        c = calls[tag]
        require((c['image'], c['stdin'], c['stdout']) == (IMAGE, data, previous+'0 8\n'), "reject "+tag)
    summary = {}
    for arm, batches in groups.items():
        rows = sum(batches, [])
        result = {key: sum(r[key] for r in rows) for key in rows[0]}
        for key in ('brier', 'recent', 'frozen'):
            result[key] = round(result[key]/len(rows), 6)
        result["per_sensor"] = [{key:sum(r[key] for r in batch) for key in ('hit','raw','nearest','left')}
                                for batch in batches]
        summary[arm] = result
    for arm, foil in [('A','S'), ('B','T'), ('D','B')]:
        wins = sum(a['hit'] > (b['hit'] if arm == 'D' else max(b['hit'], a['raw'], a['nearest'], a['left']))
                   for a, b in zip(summary[arm]['per_sensor'], summary[foil]['per_sensor']))
        summary[arm].update(wins=wins, passed=wins >= 4 and summary[arm]['hit'] > 80)
    transitions = {}
    for first, second in ('AB', 'AC', 'BD', 'CD', 'AE', 'BE', 'CF', 'DF', 'EF'):
        pairs = [(a['hit'], b['hit']) for u, v in zip(groups[first], groups[second]) for a, b in zip(u, v)]
        transitions[first+second] = dict(lost=pairs.count((1, 0)), gained=pairs.count((0, 1)),
                                        retained=pairs.count((1, 1)), both_wrong=pairs.count((0, 0)))
    summary["paired"] = transitions
    return summary


def check(raw):
    idx = json.loads(raw[INDEX])
    spec = json.loads(raw[DATA+"contract.json"])
    require(idx["id"] == spec["id"] == "prism.win64@1" and
            sha(raw[DATA+"contract.json"]) == "5532AA0BE65125DEAEBD02636881ADFA9EF54456C218CA2EF71953C9C12C0E54",
            "contract")
    require(idx["sha256"] == {p:sha(raw[p]).lower() for p in FILES}, "inventory")
    review = json.loads(raw[HERE+"review.json"])
    for r in (review["review"], review["followup"]):
        require(r["request"] == r["model"] and r["status"] == "SUCCESS" and r["toolSteps"] == 0
                and r["tokens"] > 0 and r["seconds"] > 0, "reported model")
    require(not review["useG1Credits"]
            and review["smoke"]["answer"] == "CCL-323", "reported peer receipt")
    worlds = json.loads(raw["experiments/duet/inputs.json"])["worlds"]
    for i in range(6):
        rows = worlds["w"+str(i)]
        for x in rows[18:42]:
            require(len({sum(abs(a-b) for a,b in zip(x[2:5], s[2:5])) for s in rows[:18]}) == 1, "Duet tie")
    ref = json.loads(raw[PARENT+"result.json"])
    station = sha(unpack_zip(raw[PARENT+"CCL-Pulse-1.zip"])["station.exe"])
    cc = ref["station"]["ccl.exe"]
    old = unpack_zip(raw[HERE+"v01/inputs.zip"])
    current = {Path(p).name:raw[p] for p in SRC+["pulse/events.cclng", "duet/end.cclng"]}
    require(set(old) == set(current) and all(old[k] == current[k] for k in old if k != "run.ps1"), "source")
    runs = {v:json.loads(raw[HERE+v+"/result.json"]) for v in ('v01','v02')}
    require("Send-Bytes" in runs["v01"]["where"] and runs["v01"]["failure"] == idx["failure"], "failure")
    for tag, run in runs.items():
        done = tag == "v02"
        sources = current if done else old
        calls = run["calls"]
        require(run["run"] == tag and run["ok"] is done and run["prior"] == 7*done
                and run["path"] == "" and run["os"].startswith("Microsoft Windows NT ")
                and run["image"] == IMAGE and len(calls) == (42 if done else 6)
                and run["inputs"] == {p:sha(b) for p,b in sources.items()}, "batch "+tag)
        for k,c in calls.items():
            require(c["exit"] == 0 and not c["timeout"] and not c["stderr"] and 0 <= c["wall_ms"] <= 15000
                    and c["cpu_ms"] >= 0 and sha(c["stdin"].encode()) == c["stdin_sha"]
                    and sha(c["stdout"].encode()) == c["stdout_sha"] and len(c["stdout"].encode()) == c["size"],
                    "stream "+k)
        for key, image, stdin, stdout in [
                ("build", station, lines(1), lines(3,2,*range(4,13))),
                ("verify", station, lines(0), lines(3,2,*range(4,13))),
                ("prep", cc, "", ""), ("compile", cc, "", ""),
                ("make", ref["loader"], lines(1,28,29,30), lines(3701,1519,140,34)),
                ("check", ref["loader"], lines(0,28,29,30), lines(3701,1519,140,34))]:
            c = calls[key]
            require((c["image"], c["stdin"], c["stdout"]) == (image, stdin, stdout), "build "+key)
    post = json.loads(raw[HERE+"v03/result.json"])
    require(post["prior"] == 49 and post["run"] == "v03" and post["build"] == "v02"
            and post["ok"] and post["image"] == IMAGE and post["path"] == "" and len(post["calls"]) == 10
            and post["inputs"] == {Path(p).name:sha(raw[p]) for p in [*FOLLOW, DATA+"world.py"]}, "follow-up")
    for k,c in post["calls"].items():
        require(k[0] in 'EF' and c["exit"] == 0 and not c["timeout"] and not c["stderr"]
                and 0 <= c["wall_ms"] <= 15000 and c["cpu_ms"] >= 0
                and sha(c["stdin"].encode()) == c["stdin_sha"] and sha(c["stdout"].encode()) == c["stdout_sha"]
                and len(c["stdout"].encode()) == c["size"], "counter "+k)
    runs["v03"] = post
    usage = costs(runs)
    usage.update(unmetered_launch=1, attempts=usage["calls"]+1)
    limit = spec["limits"]
    require(usage == idx["usage"] and usage["attempts"] <= limit["calls"]
            and usage["elapsed_ms"] <= limit["elapsed_ms"]
            and usage["scratch_snapshot_bytes"] <= limit["scratch_mib"]*2**20
            and sum(len(raw[p]) for p in [*FILES,INDEX]) <= limit["evidence_mib"]*2**20, "cost")
    require(idx["results"] == analyze(runs["v02"]["calls"] | post["calls"]), "results")
