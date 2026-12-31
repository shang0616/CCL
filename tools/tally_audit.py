"""Replay Tally from wire records and compare independently packed bytes. No PE execution."""
import io
import json
import struct
from zipfile import ZipFile

from pulse_audit import digests, files, line, rolling, sha

HERE = "docs/evidence/tally/"
INDEX = HERE + "index.json"


def require(ok, why):
    if not ok:
        raise ValueError("tally " + why)


def unpack_zip(data):
    with ZipFile(io.BytesIO(data)) as z:
        require(len(z.namelist()) == len(set(z.namelist())), "repeated name")
        return {f:z.read(f) for f in z.namelist() if not f.endswith("/")}


def as_bytes(snapshot):
    return {name:bytes.fromhex(value) for name,value in snapshot.items()}


def sealed(words):
    return words+[rolling(words)]


def pack(words):
    return struct.pack(f"<{len(words)}I", *(i+1 for i in words))


def ticket(text, events, version, q, scope):
    cmd, number, n, *tail = map(int, text.split())
    require((cmd,number,n) == (61,q,len(events)) and tail[8:] == scope
            and all(0 <= i < 256 for i in tail[:8]), "issued scope")
    return sealed([version, q, n, *tail, *sum(events, [])])


def checkpoint(data):
    parts = [data.get(f"{name}/{j:03}", b"") for name,count in (("w",241),("ask",8),("bill",8),("end",8))
             for j in range(count)]
    body = b"TL1"+struct.pack("<265H", *map(len,parts))+b"".join(parts)
    code = 0
    for x in body:
        code = (257*code+x+1) % 1000000007
    return body+struct.pack("<I",code)


def equivalent(run, version, pulse):
    calls, st = run["calls"], run["states"]
    initial = [[1,9,1,1,4,1,2,3,4,5,17], [1,21,2,2,4,-1,0,1,-1,0,0]]
    require(calls["init"]["stdin"] == "".join(line(*t) for t in initial), "openings")
    data = as_bytes(run["complete"])
    new = version == 632
    state = {"w/"+k:v for k,v in files(initial).items()}
    require(calls["interrupted"]["killedWhileBlocked"] and calls["approved"]["killedWhileBlocked"]
            and calls["lost"]["closedReader"] and not calls["lost"]["stdout"], "interruption")
    for q, (scope, values) in enumerate([([9,1,1],[1,2,3,4,5,17]), ([21,2,1],[1,0,1,0,0,0]),
                                        ([9,1,2],[17,2,3,4,5,1])], 1):
        issued = ("interrupted","settle","next2") if new else ("interrupted","issue2","issue3")
        wire = calls[issued[q-1]]["stdout"].splitlines()[-1]
        ask = ticket(wire, initial, version, q, scope)
        bill = sealed(ask+values)
        key = [q, *ask[3:11]] + (values if new else [])
        sent = "lost" if q == 1 else ("pay" if new else "bill")+str(q)
        require(calls[sent]["stdin"] == wire+"\n", "request handoff")
        approval = ("approved","next2","next3") if new else ("approved","stage2","stage3")
        settlement = ("settle","next2","next3") if new else ("commit","commit2","commit3")
        require(line(8,*key) in calls[approval[q-1]]["stdin"].splitlines(True)
                and line(9,*key) in calls[settlement[q-1]]["stdin"].splitlines(True), "reviewed input")
        state[f"ask/{q-1:03}"] = pack(ask)
        if q==1:
            pending = line(62,1,1,7,2,*scope,*ask[3:11])
            require(calls["pending"]["stdout"] == pending and
                    all(st["interrupted"][k] == sha(v) for k,v in state.items()), "pending")
            if not new:
                require(calls["staleView"]["stdout"] == pending and calls["absent"]["stdout"] == "70 1\n"
                        and st["save"] == st["noRetry"] == st["identical"] and
                        calls["rollback"]["exit"] == 0, "sender ambiguity")
                state["anchor"] = checkpoint(state)
        state[f"bill/{q-1:03}"] = pack(bill)
        if q==1:
            dup = "duplicate" if new else "resend"
            require(st["lost"] == st["lookup"] == st[dup] and st["lost"]["bill/000"] == sha(pack(bill))
                    and "w/003" not in st["lost"] and "end/000" not in st["lost"]
                    and calls[dup]["stdin"] == wire+"\n" and
                    calls["lookup"]["stdout"] == calls[dup]["stdout"] == line(72,1,*values), "duplicate")
        state[f"end/{q-1:03}"] = pack(sealed(bill+[8]))
        if q==1 and new:
            state["anchor"] = checkpoint(state)
            require(st["preview"] == digests(state) == st["restore"] and
                    calls["approved"]["stdout"] == calls["preview"]["stdout"] ==
                    line(62,3,1,7,2,*scope,*ask[3:11],*values) and
                    calls["save"]["stdout"] == calls["restore"]["stdout"] == calls["verifyRestored"]["stdout"]
                    == line(len(state["anchor"])) and "3 6\n" in calls["settle"]["stdout"]
                    and st["denied"] == st["lost"] and st["noEffect"] == st["interrupted"], "staged restore")
        initial.append([2,*scope,0,*values])
        state.update({"w/"+k:v for k,v in files(initial).items()})
    state.update({"w/"+k:v for k,v in files(initial+[[op,9,1,2]+[0]*7 for op in (3,4)]).items()})
    require({k:v for k,v in data.items() if not k.startswith("sample/")} == state and
            {k[2:]:v for k,v in data.items() if k.startswith("w/")} == as_bytes(pulse["raw"]) and
            digests(data) == st["next3" if new else "revise"], "event equivalence")
    if new:
        require(st["obsolete"] == st["occupied"] == st["next3"], "occupied recovery")
    return state


def forks(run, version):
    new = version == 632
    calls = run["calls"]
    a,b = as_bytes(run["A"]),as_bytes(run["B"])
    initial = [[1,9,1,1,4,1,2,3,4,5,17]]
    wire = calls["init"]["stdout"].splitlines()[-1]
    ask = ticket(wire,initial,version,1,[9,1,1])
    left, right = [1,2,3,4,5,17], [7,2,3,4,5,1]
    for side, data, values in (("A",a,left),("B",b,right)):
        bill = sealed(ask+values)
        require(data["ask/000"] == pack(ask) and data["bill/000"] == pack(bill)
                and calls["bill"+side]["stdin"] == wire+"\n"
                and calls["read"+side]["stdout"] == line(62,2,1,7,1,9,1,1,*ask[3:11],*values), "twin bill")
        if new or side == "B":
            require(data["end/000"] == pack(sealed(bill+[8])), "twin decision")
        if new:
            require(data["w/002"] == files(initial+[[2,9,1,1,0,*values]])["002"], "twin outcome")
    key = [1,*ask[3:11]]
    cross = calls["crossed"]
    if new:
        require(cross["stdin"] == line(8,*key)+line(8,*key,*left)+line(9,*key,*left)
                and cross["stdout"] == "1 6\n"*3 and run["states"]["crossed"] == run["states"]["readB"]
                and calls["mismatch"]["stdin"] == line(9,*key,*left)+line(9,*key)
                and calls["mismatch"]["stdout"] == "1 6\n"*2 and run["states"]["correct"] == run["states"]["mismatch"]
                and calls["settled"]["stdin"] == line(9,*key,*right), "cross-branch acceptance")
    else:
        require(cross["stdin"] == line(8,*key) and cross["stdout"].startswith("62 3 1 7 ")
                and "w/002" not in b and not run["ok"], "original defect")


def budget(run, version):
    data = as_bytes(run["retired"])
    require(set(data) == {"w/000","w/001","sample/007"} - ({"sample/007"} if version==631 else set())
            | {f"{k}/{i:03}" for i in range(8) for k in ("ask","end")}, "credit files")
    for i in range(8):
        request = data[f"ask/{i:03}"]
        token = [x-1 for x in struct.unpack_from("<8I", request,12)]
        ask = sealed([version,i+1,1,*token,9,1,1,1,9,1,1,4,1,2,3,4,5,17])
        require(request == pack(ask) and data[f"end/{i:03}"] == pack(sealed(ask+[7])), "cancel")
    if version == 632:
        require(run["calls"]["restart"]["stdout"] == line(62,5,8,0,1,9,1,1,*token)+"1 8\n"
                and digests(data) == run["states"]["cancel"] == run["states"]["restart"], "no refund")


def check_kit(raw, run, direct, pulse):
    zip_data = raw[HERE+"v06/CCL-Tally-1.zip"]
    pkg = unpack_zip(zip_data)
    require(sha(zip_data)==run["zip"] and digests(pkg)==run["files"] and
            direct["images"]==run["images"] and all(h.lower().encode() in pkg["使用说明.txt"]
            for h in run["images"].values()), "cold identity")
    parent = unpack_zip(raw["docs/evidence/pulse/v06/CCL-Pulse-1.zip"])
    expected = {k:parent[k] for k in ("source","station.exe","work/w/000","prep/a","prep/plan")}
    expected["使用说明.txt"] = raw["tally/使用说明.txt"]
    expected["open.txt"] = run["calls"]["init"]["stdin"].encode()
    for q, sample in enumerate(("9 1 1 4 1 2 3 4 5 17 1 1 2 3 4 5 17",
                                "21 2 2 4 -1 0 1 -1 0 0 1 1 0 1 0 0 0",
                                "9 1 1 4 1 2 3 4 5 17 2 17 2 3 4 5 1")):
        expected[f"work/sample/{q:03}"] = (sample+"\n").encode()
    source = parent["source"]
    cursor, units = 88, []
    for i in range(4,88,3):
        n = int.from_bytes(source[i:i+3], "little")
        units.append(source[cursor:cursor+n])
        cursor += n
    offset = raw["tally/offset.cclng"]
    require(offset.count(b",8+")==5 and offset.replace(b",8+",b",")==units[14].split(b"fn relation(")[0].rstrip()+b"\n",
            "journal offset")
    for name in ("live","meter","view"):
        peer = name=="meter"
        ids = [7,8,11] if peer else [7,8,9 if name=="view" else 10,11,13]
        ext = [offset,raw["pulse/events.cclng"]]
        if not peer:
            ext.append(raw["pulse/loop.cclng"])
        ext.append(raw["tally/main.cclng"])
        if peer:
            ext.append(raw["tally/meter.cclng"])
        cfg = raw["tally/meter.plan" if peer else "tally/live.plan"]
        if name=="view":
            cfg = cfg.replace(b"m w",b"r w").replace(b"\nw ",b"\nr ")
        grants = { "live": b"r bill 8\nm w 241\nw ask 8\nw end 8\n",
                   "view": b"r bill 8\nr w 241\nr ask 8\nr end 8\n",
                   "meter": b"r ask 8\nr end 8\nr sample 8\nw bill 8\n" }
        require(cfg.endswith(grants[name]), "role grants")
        expected[name+"/source"] = source
        expected[name+"/recipe"] = cfg
        for i, b in enumerate(ext):
            expected[f"{name}/add/{i:03}"] = b
        project = {chr(97+i):v for i,v in enumerate([units[j] for j in ids]+ext)}
        project["plan"] = cfg
        require(digests(project)==direct[name+"Units"], "direct project")
        for mode, action in enumerate(("check","make")):
            key = name+"/"+action+".ints"
            expected[key] = "".join(line(x) for x in [mode,*ids,28,29,30,31]).encode()
            call = run["calls"][name+"-"+action]
            require(call["stdin"].encode()==expected[key] and call["stdout"]=="".join(line(len(b)) for b in project.values())
                    and call["image"]==pulse["loader"], "seed assembly")
    for name in ("save","restore"):
        expected[name+"/plan"] = raw[f"tally/{name}.plan"]
        expected[name+"/a"] = raw[f"tally/{name}.cclng"]
        expected[name+"/b"] = raw["tally/anchor.cclng"]
    require(pkg==expected, "unlisted input or wrong bytes")


def check(raw):
    idx = json.loads(raw[INDEX])
    contract = json.loads(raw["experiments/tally/contract.json"])
    require(idx["id"]==contract["id"]=="tally.win64@1" and contract["parent"]=="docs/evidence/pulse/index.json"
            and idx["platform"]=="Windows x64" and idx["claims"]==dict(wire=632, simulated=True,
            exactly_once_external=False, authenticates_peer=False, automatic_retry=False, shared_rollback_detected=False)
            and all(sha(raw[p]).lower()==h for p,h in idx["sha256"].items()), "scope or seal")
    runs = {k:json.loads(raw[HERE+k+"/result.json"]) for k in "b01 b02 v01 v02 v03 v04 v05 v06 v07".split()}
    inputs = unpack_zip(raw[HERE+"inputs.zip"])
    require(set(inputs)=={h+"/"+f for r in runs.values() for f,h in r["inputs"].items()} and
            all(sha(v)==k.split("/")[0] for k,v in inputs.items()), "versioned inputs")
    for file,h in runs["v06"]["inputs"].items():
        require(any(sha(raw[p])==h for p in ("tally/"+file,"experiments/tally/"+file) if p in raw), "current source")
    calls = [c for r in runs.values() for c in r["calls"].values()]
    usage = dict(calls=len(calls), elapsed_ms=sum(r["wall_ms"] for r in runs.values()),
                 cpu_ms=sum(c["cpu_ms"] for c in calls), scratch_snapshot_bytes=sum(r["scratch_bytes"] for r in runs.values()))
    limits = contract["limits"]
    require(usage==idx["usage"] and len(calls)==limits["calls"]==170 and usage["elapsed_ms"]<=limits["elapsed_ms"]==180000
            and usage["scratch_snapshot_bytes"]<=limits["scratch_mib"]*2**20
            and sum(len(raw[p]) for p in idx["sha256"])<limits["evidence_mib"]*2**20, "budget")
    require({k:r["failure"].strip() for k,r in runs.items() if not r["ok"]}==idx["failures"]
            and set(idx["failures"])=={"b01","v03","v04"}, "failure record")
    pulse = json.loads(raw["docs/evidence/pulse/v06/result.json"])
    refusals = "altered misdirect foreign scope wrongReading expired swappedBill swappedAsk swappedEnd orphan oldVersion obsolete occupied".split()
    for label,r in runs.items():
        require(r["run"]==label and not r["path"], "harness")
        for tag,c in r["calls"].items():
            expected = {"interrupted":-1,"approved":-1,"lost":9}.get(tag,0)
            if tag in refusals or (label,tag)==("v07","late"):
                expected = 2
            if (label,tag)==("v04","export"):
                expected = 9
            if c["exe"]=="linked.exe":
                image = pulse["loader"] if tag.endswith(("-make","-check")) else r["images"][c.get("role","meter")]
            else:
                image = pulse["station"][c["exe"]]
            require(c["exit"]==expected and c["image"]==image and not c["timeout"] and not c["stderr"]
                    and 0<=c["wall_ms"]<=limits["timeout_ms"] and c["cpu_ms"]>=0
                    and sha(c["stdin"].encode())==c["stdin_sha"] and sha(c["stdout"].encode())==c["stdout_sha"]
                    and len(c["stdout"].encode())==c["size"], "execution "+label+"/"+tag)
    early, first, risk, old, direct, cold, last = (runs[f"v0{i}"] for i in range(1,8))
    require(all(v==runs["b02"]["images"][k] for r in (first,risk) for k,v in r["images"].items())
            and all(cold["images"][k]==v for k,v in last["images"].items()), "role identity")
    failed = json.loads(raw[HERE+"b01/after-failure.json"])
    require(not runs["b01"]["calls"]["paid"]["stdout"] and "bill/000" in failed
            and "w/003" not in failed and old["failure"]=="export exit 9", "failed effect")
    equivalent(early,631,pulse)
    equivalent(cold,632,pulse)
    forks(risk,631)
    forks(direct,632)
    budget(first,631)
    budget(last,632)
    repeated = as_bytes(first["recomputed"])
    require(repeated["bill/000"][-28:-4]==repeated["bill/001"][-28:-4]
            and repeated["w/003"]==bytes.fromhex(pulse["raw"]["003"]) and
            first["states"]["cached"]["bill/000"]==first["states"]["paid"]["bill/000"]
            and first["states"]["denied"]==first["states"]["issue"] and
            first["calls"]["late"]["stdout"]=="2 6\n2 6\n2 0 9 1 0 0 7 1 7 0 -1 0\n", "reallocation or cancellation")
    check_kit(raw,cold,direct,pulse)
