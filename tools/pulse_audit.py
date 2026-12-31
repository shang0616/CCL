"""Independent offline replay. Never load a candidate executable or run a test script."""
import hashlib
import io
import json
import struct
from zipfile import ZipFile

HERE = "docs/evidence/pulse/"
INDEX = HERE + "index.json"


def require(ok, reason):
    if not ok:
        raise ValueError("pulse " + reason)


def sha(buf):
    return hashlib.sha256(buf).hexdigest().upper()


def line(*nums):
    return " ".join(map(str, nums)) + "\n"


def rolling(words, value=0):
    for x in words:
        value = (value * 257 + x + 2) % 1000000007
    return value


def files(events):
    result = {"000": b"0\n0\n"}
    value = 0
    for i, row in enumerate(events, 1):
        value = rolling([i, *row], value)
        result[f"{i:03}"] = struct.pack("<14I", 422, i+1, *(x+1 for x in row), value+1)
    return result


def digests(items):
    return {k: sha(v) for k, v in items.items()}


def readout(x, domain, impl=0):
    observed = {1: x[:3], 2: x[::2], 3: x[1:]}.get(impl, x)
    if domain == 1:
        return min(max(observed), 7 if impl == 4 else 64)
    return int(1 in observed) + 2 * int(-1 in observed and impl != 4)


def reference(run):
    """Turn the single-step control inputs into answers and exact journal bytes."""
    previous, transcript, events, history = [0, 0], "", [], []
    tasks, roots = {}, {}
    for k in range(1, 10):
        step = run["calls"][f"s{k}"]
        request = list(map(int, step["stdin"].split()))
        width, count, op, task, version, *tail = request[len(previous):]
        require(request[:len(previous)] == previous and count == len(events)
                and width == 4 + len(tail), "single-step handoff")
        key = task, version
        root = tail[0] if op >= 2 else 0
        if op == 1:
            tasks[key] = tail
            roots[key] = {}
            row = tail
        elif op == 2:
            roots[key][root] = tail[1:]
            row = [root, 0, *tail[1:]]
        elif op in (3, 4):
            row = [root] + [0]*7
        if op:
            events.append([op, task, version, *row])
        active = {r for r in roots[key] if next(e[0] for e in reversed(events)
                  if e[0] >= 2 and e[1:4] == [task, version, r]) != 3}
        alternatives = {tuple(roots[key][r]) for r in active}
        domain, impl, *x = tasks[key]
        base = readout(x, domain, impl)
        variants = [x[j:]+x[:j] for j in range(1, 6)] + [x[::-1]]
        distance = [sum(a != b for a, b in zip(x, y)) for y in variants]
        action = distance.index(max(distance)) + 1
        value = readout(next(iter(alternatives)), domain) if len(alternatives) == 1 else -1
        state = 0 if not active else 3 if len(alternatives) > 1 else 1 if value == base else 2
        result = [len(events), int(bool(op)), task, version, base, action,
                  readout(variants[action-1], domain, impl), state, value, sum(active)]
        words = [420, 1, len(events)] + [v for e in events for v in e]
        previous = [1, *result, len(words)+1, *words, rolling(words)]
        require(step["stdout"] == "".join(f"{x}\n" for x in previous), "legacy answer")
        transcript += line(*result[:4], op, root, *result[4:])
        if k == 5:
            transcript += "5 10 0 0 0\n"
        history.append(result)
    require([e[0] for e in events] == [1, 1, 2, 2, 2, 3, 4] and
            [(r[7], r[8], r[9]) for r in history[2:6]] ==
            [(2, 17, 1), (1, 1, 1), (3, -1, 3), (2, 17, 1)], "conflict or withdrawal")
    return events, transcript


def check_envelope(run, events, transcript):
    calls = run["calls"]
    opening = "".join(line(*e) for e in events[:2])
    suffix = "3 5 9 1 2\n0 9 1\n4 6 9 1 2\n0 21 2\n"
    inputs = calls["flow"]["stdin"].splitlines()
    require(len(inputs) == 7, "batch frames")
    packet = list(map(int, inputs[2].split()))
    offers = [packet[i:i+17] for i in range(2, len(packet), 17)]
    require(len(offers) == 4 and all(len(o) == 17 for o in offers), "offer size")
    received = {(tuple(o[:10]),o[10]):o[11:] for o in offers}
    require(len(received) == 4 and all(received.get((tuple(e[1:]), root)) is not None
            for e in events[:2] for root in (1,2)), "offer coverage")
    for e in events[2:5]:
        task = next(t for t in events[:2] if t[1:3] == e[1:3])
        require(received[tuple(task[1:]),e[3]] == e[5:], "observation source")
    frame = line(5, 8, *sum(offers, []))
    reverse = line(5, 8, *sum(offers[::-1], []))
    require(calls["flow"]["stdin"] == opening+frame+suffix and
            calls["reverse"]["stdin"] == (opening+reverse+suffix).replace("\n","\r\n")
            and calls["continue"]["stdin"] == frame+suffix
            and calls["continue"]["stdout"] == "".join(transcript.splitlines(True)[3:])
            and calls["kill"]["stdin"].startswith(opening+line(5, 1, *sum(offers, [])))
            and not calls["kill"]["stdin"].endswith("\n"), "order or interruption")


def check_dialog(run, events, transcript):
    calls = run["calls"]
    # Enforce request-before-reply using the measured byte offsets in BOTH pipes.
    for tag, expected in {"interactive": 3, "different": 2, "cancel": 1, "wrongScope": 1,
                          "wrongToken": 1, "lost": 1, "stale": 2, "stop": 2}.items():
        c = calls[tag]
        src, dst = c["stdin"].splitlines(True), c["stdout"].splitlines(True)
        require(len(c["marks"]) == expected and src[:3] ==
                [line(*events[0]), line(*events[1]), "6 8\n"], "initial prompt")
        rows = events[:2]
        for j, mark in enumerate(c["marks"]):
            idx = 2 + 2*j
            require(mark["slots"] == len(rows) and mark["out_bytes"] == len("".join(dst[:idx+1]))
                    and mark["in_bytes"] == len("".join(src[:j+3])) and
                    0 <= mark["elapsed_ms"] <= c["wall_ms"], "feedback ordering")
            ticket = list(map(int, dst[idx].split()))
            task = events[1 if j == 1 else 0]
            root = 1 + int(j == 2)
            require(ticket[:2] == [len(rows), 13] and ticket[10:] == task[1:]+[root] and
                    all(0 <= v < 256 for v in ticket[2:10]), "request scope")
            if j+3 == len(src):
                require(tag in ("stop", "lost"), "missing reply")
                continue
            reply = list(map(int, src[j+3].split()))
            if tag == "cancel":
                require(reply == [-1] and "2 11 9 1 1\n" in dst, "unavailable")
            elif tag == "wrongToken":
                require(reply[:2]+reply[3:21] == ticket[:2]+ticket[3:] and reply[2] != ticket[2], "token")
            elif tag == "wrongScope":
                require(reply[:10] == ticket[:10] and reply[10:21] != ticket[10:], "scope")
            elif tag == "stale" and j:
                require(src[j+3] == src[3] and reply[:21] != ticket, "replay")
            else:
                require(reply[:21] == ticket and len(reply) == 27, "reply identity")
                actual = [2, *task[1:3], root, 0, *reply[21:]]
                if tag == "different" and j == 0:
                    require(readout(reply[21:], 1) == 7, "counterfactual")
                else:
                    require(actual == events[j+2], "unexpected observation")
                rows.append(actual)
        if tag == "interactive":
            require("".join(r for r in dst if r.split()[1] != "13") == transcript, "live result")
            rows.extend(events[-2:])
        if tag == "different":
            require(dst[-1] == "4 10 0 0 0\n" and len(dst) == 7, "needless follow-up")
        require(c["records"] == digests(files(rows)), "live writes")
    require(run["resumed"] == digests(files(events)) and calls["denied"]["stdout"] == "7 4\n7 4\n"
            and calls["limits"]["stdout"] == "2 5\n"*2+"2 0 9 1 0 0 7 1 7 0 -1 0\n"*29+"2 5\n", "restart or denial")


def check_bundle(raw, run, bridge, control, dialog):
    package = raw[HERE+"v06/CCL-Pulse-1.zip"]
    with ZipFile(io.BytesIO(package)) as z:
        entries = {name: z.read(name) for name in z.namelist() if not name.endswith("/")}
        require(len(z.namelist()) == 18 and "bin/" in z.namelist(), "extra package entry")
    with ZipFile(io.BytesIO(raw["docs/evidence/station/v05/CCL-Station-1.zip"])) as z:
        base = {p: z.read(p) for p in ("station.exe", "source")}
    names = {"recipe": "dialog.plan", "prep/a": "prep.cclng", "prep/plan": "prep.plan",
             "add/000": "events.cclng", "add/001": "loop.cclng", "add/002": "dialog.cclng", "使用说明.txt": "使用说明.txt"}
    ids = (7, 8, 10, 11, 13, 14, 28, 29, 30)
    copies = {f"{d}/{p}/000": b for d in ("work","fresh") for p, b in (("w", b"0\n0\n"), ("p", b"CCL1\n"))}
    expected = {**base, **copies, **{k: raw["pulse/"+v] for k, v in names.items()},
                "demo.txt": control["calls"]["flow"]["stdin"].encode(), "query.txt": b"0 9 1\n0 21 2\n"}
    for mode, tag in enumerate(("check", "make")):
        expected[tag+".ints"] = "".join(f"{i}\n" for i in (mode, *ids)).encode()
    require(entries == expected and sha(package) == run["zip"] and run["contents"] == digests(entries), "package inputs")
    src, cursor, parts = base["source"], 88, []
    for offset in range(4, 88, 3):
        size = int.from_bytes(src[offset:offset+3], "little")
        parts.append(src[cursor:cursor+size])
        cursor += size
    parts.extend(entries[f"add/{i:03}"] for i in range(3))
    require(len(src) == cursor <= 131072 < cursor+len(parts[28])+len(parts[29]), "extension pressure")
    for role in ("watch", "live", "dialog"):
        selected = list(ids if role == "dialog" else ids[:-1])
        plan = raw["pulse/live.plan"] if role != "dialog" else entries["recipe"]
        if role == "watch":
            selected[2] = 9
            plan = plan.replace(b"m w", b"r w")
        project = {chr(97+i):parts[x] for i, x in enumerate(selected)}
        project["plan"] = plan
        target = run["units"] if role == "dialog" else bridge[role+"Project"]
        require(digests(project) == target, "module bytes")
        for tag in ("make", "check"):
            call = run["calls"][tag] if role == "dialog" else bridge["calls"][role+("-create" if tag == "make" else "-check")]
            require(call["stdout"] == "".join(f"{len(buf)}\n" for buf in project.values())
                    and call["stdin"] == "".join(f"{x}\n" for x in [int(tag == "make"), *selected]), "module order")
    require(run["loader"] == bridge["loader"] and run["dialog"] == dialog["liveDialog"]
            and all(bridge[k] == control[k] for k in ("watch", "live"))
            and run["dialog"].lower().encode() in entries["使用说明.txt"], "independent assembly")


def check(raw):
    index = json.loads(raw[INDEX])
    spec = json.loads(raw["experiments/pulse/contract.json"])
    limits = spec["limits"]
    runs = {k: json.loads(raw[HERE+k+"/result.json"]) for k in "b01 b02 b03 v01 v02 v03 v04 v05 v06".split()}
    control, bridge, limit, dialog, cold = (runs[f"v0{k}"] for k in range(2, 7))
    require(spec["parent"] == "docs/evidence/station/index.json" and
            index["id"] == spec["id"] == "pulse.win64@1" and index["platform"] == "Windows x64"
            and index["claims"] == dict(single_process=True, online_requests=True, segmented_input=True,
                                       automatic_promotion=False, learned_policy=False, authenticates_sources=False)
            and all(sha(raw[p]).lower() == h for p, h in index["sha256"].items()), "scope or seal")
    require({k: r["failure"].strip() for k,r in runs.items() if not r["ok"]} == index["failures"]
            and set(index["failures"]) == {"b01","b02","v01"}
            and runs["b01"]["liveImports"][-1] == "bcrypt.dll/BCryptGenRandom"
            and runs["b02"]["calls"]["flow"]["stdout"] == "0 5\n"*7
            and runs["v01"]["calls"]["continue"]["stdout"] == control["calls"]["continue"]["stdout"], "failures")
    calls = [c for r in runs.values() for c in r["calls"].values()]
    usage = dict(calls=len(calls), elapsed_ms=sum(r["wall_ms"] for r in runs.values()),
                 cpu_ms=sum(c["cpu_ms"] for c in calls), scratch_snapshot_bytes=sum(r["scratch_bytes"] for r in runs.values()))
    require(usage == index["usage"] and len(calls) == 138 <= limits["calls"] == 150 and
            usage["elapsed_ms"] <= limits["elapsed_ms"] == 180000 and
            usage["scratch_snapshot_bytes"] <= limits["scratch_mib"]*2**20 and
            sum(len(raw[p]) for p in index["sha256"]) < limits["evidence_mib"]*2**20, "resource accounting")
    errors = dict(partial=1, portDenied=9, kill=-1, fork=2, hole=2, damaged=2, capped=2, missing=2,
                  badIndex=2, duplicate=2, mismatched=2, wrongScope=2, wrongToken=2, stale=2, lost=2, stop=-1)
    parent = json.loads(raw["docs/evidence/station/v05/result.json"])["first"]
    require(control["live"] != control["watch"] and dialog["liveDialog"] != dialog["watchDialog"]
            and dialog["liveImports"] == dialog["watchImports"] == control["liveImports"] ==
            control["watchImports"] == bridge["imports"] + ["bcrypt.dll/BCryptGenRandom"], "authority or imports")
    for name, r in runs.items():
        require(r["run"] == name and not r["path"] and r.get("station", parent) == parent, "trusted chain")
        for f, h in r["inputs"].items():
            require(any(p.endswith("/"+f) and digest.upper() == h for p,digest in index["sha256"].items()), "source "+f)
        for tag, c in r["calls"].items():
            require(c["exit"] == errors.get(tag, 0) and not c["timeout"] and not c["stderr"]
                    and 0 <= c["wall_ms"] <= limits["timeout_ms"] and c["cpu_ms"] >= 0
                    and sha(c["stdin"].encode("ascii")) == c["stdin_sha"]
                    and sha(c["stdout"].encode("ascii")) == c["stdout_sha"]
                    and len(c["stdout"]) == c["size"], "call "+tag)
            if c["exe"] != "linked.exe":
                require(parent[c["exe"]] == c["image"], "seed image")
            elif name == "v03" or tag in ("make", "check"):
                require(c["image"] == bridge["loader"], "loader image")
            elif name in ("v05", "v06"):
                require(c["image"] == dialog["watchDialog" if tag=="denied" else "liveDialog"], "dialog image")
            elif tag != "portDenied":
                role = "watch" if tag in ("denied", "coldFork") else "live"
                require(c["image"] == r.get(role, control[role]), "loop image")
    events, expected = reference(control)
    check_envelope(control, events, expected)
    slots = digests(files(events))
    c = control["calls"]
    require(expected == c["flow"]["stdout"] == c["reverse"]["stdout"] == cold["calls"]["demo"]["stdout"]
            and slots == control["slots"] == control["reference"] == control["continued"] == cold["slots"]
            and files(events) == {k: bytes.fromhex(v) for k,v in cold["raw"].items()}
            and cold["recovered"] == control["restored"]
            and all(cold["recovered"]["w/"+k] == v for k,v in slots.items())
            and cold["calls"]["query"]["stdout"] == cold["calls"]["restored"]["stdout"]
            == "7 0 9 1 0 0 7 1 7 3 -1 3\n7 0 21 2 0 0 1 1 1 1 1 1\n", "recovered slots")
    require(c["kill"]["visible_before_eof"] and c["kill"]["killed"] and
            control["prefix"] == digests(files(events[:3])) and c["fork"]["visible_before_eof"]
            and control["before"] == digests(files(events[:1])) and control["after"] == digests(files(events[1:2]))
            and c["detectFork"]["stdout"] == "4\n1\n7\n0\n1\n0\n0\n0\n" and
            c["wrong"]["stdout"] == "".join(line(2, x) for x in [5,6,6,6]+[5]*13+[3,6,6]) and
            c["denied"]["stdout"] == "7 4\n"*4+"7 0 9 1 0 0 7 1 7 3 -1 3\n" and
            c["withdrawn"]["stdout"].endswith("3 10 0 0 0\n3 0 9 1 0 0 7 1 7 0 -1 0\n") and
            c["blocked"]["stdout"].endswith("6 11 4 3 1\n"*2), "guard or fallback")
    tasks = [[1,i,1,1,0,1,2,3,4,5,6] for i in range(1,233)]
    require(limit["prefix"] == digests(files(tasks)) and
            limit["full"] == digests(files(tasks+[[2]+t[1:] for t in tasks[:8]])) and
            limit["calls"]["last"]["stdout"] == "240 8\n240 0 8 1 0 0 6 1 6 1 6 1\n240 8\n"
            and limit["calls"]["long"]["stdout"] == "240 11 9 1 1\n"*32, "capacity")
    check_dialog(dialog, events, expected)
    check_bundle(raw, cold, bridge, control, dialog)
