"""Offline Stride review. Construct expected byte images, never call the candidate."""
import json
import struct

from pulse_audit import digests, files, line, readout, sha
from tally_audit import as_bytes, pack, sealed, unpack_zip

HERE = "docs/evidence/stride/"
INDEX = HERE + "index.json"
ROLES = ("agent", "meter", "judge")
RUNS = ("b01", "b02", "v01", "v02", "v03", "v04", "v05", "v06", "v07")


def require(ok, why):
    if not ok:
        raise ValueError("stride " + why)


def predict(job, results, n):
    key, version, domain, impl, *x = job[:10]
    choices = [x[i:] + x[:i] for i in range(1, 6)] + [x[::-1]]
    distance = [sum(a != b for a, b in zip(x, v)) for v in choices]
    action = distance.index(max(distance))
    baseline = readout(x, domain, impl)
    value = readout(results[0], domain) if len(set(map(tuple, results))) == 1 else -1
    flag = 0 if not results else 3 if value < 0 else 1 if value == baseline else 2
    return line(n, 1, key, version, 2 if results else 1, len(results), baseline, action+1,
                readout(choices[action], domain, impl), flag, value, (1 << len(results))-1)


def simulate(data, last=4):
    # Two passes over tasks instead of incrementally ranking journal positions.
    expected = {k:v for k,v in data.items() if k.startswith("sample/") or k == "permit"}
    plan = list(map(int, data["permit"].split()))
    protocol, branch, revision, cap = plan[:4]
    jobs = [plan[i:i+12] for i in range(4, len(plan), 12)]
    require(protocol == 641 and branch > 0 and revision > 0 and 0 <= cap <= 8
            and len({j[0] for j in jobs}) == len(jobs) in range(1,5), "plan")
    observations = [list(map(int,v.split())) for k,v in data.items() if k.startswith("sample/")]
    events = [[1, *j[:10]] for j in jobs]
    reports = [predict(j, [], i+1) for i,j in enumerate(jobs)]
    results = {j[0]:[] for j in jobs}
    q, phase, key = 0, 0, [0,0,0]
    wakes = []

    def finish(reason):
        expected.update({"w/"+name:v for name,v in files(events).items()})
        require(expected == data, "different scope, grant, value or effect")
        return reports, wakes, line(641, reason, phase, q, cap-q, len(events), *key)

    for root in (1,2):
        for job in jobs:
            seen = results[job[0]]
            if root == 2 and readout(seen[0],job[2]) == readout(job[4:10],job[2],job[3]):
                continue
            key = [*job[:2], root]
            if q >= cap:
                return finish(2)
            if not job[10] & root:
                return finish(3)
            slot = f"/{q:03}"
            raw = data.get("ask"+slot,b"")
            require(len(raw) >= 44, "ticket")
            nonce = [v-1 for v in struct.unpack_from("<8I", raw, 12)]
            require(all(0 <= v < 256 for v in nonce), "nonce")
            q += 1
            phase = 1
            ask = sealed([641,q,len(events),*nonce,*key,*sum(events,[]),*plan])
            expected["ask"+slot] = pack(ask)
            wakes.append([line(-1,q,f,branch,revision,*nonce) for f in (1,0)])
            values = [r[11:] for r in observations if r[:11] == job[:10]+[root]]
            if len(values) != 1 or last == 1:
                return finish(7)
            y, = values
            require(len(y) == 6 and all(v in (range(1,65) if job[2] == 1 else range(-1,2)) for v in y), "sample")
            bill = sealed(ask + y)
            expected["bill"+slot] = pack(bill)
            phase = 2
            if not job[11] & root or last == 2:
                return finish(5)
            expected["end"+slot] = pack(sealed(bill+[8]))
            phase = 3
            if last == 3:
                return finish(0)
            phase = 4
            events.append([2,*key,0,*y])
            seen.append(y)
            reports.append(predict(job,seen,len(events)))
    return finish(1)


def relay(run, label, mode="auto"):
    data = as_bytes(run[label])
    reports, wakes, tail = simulate(data)
    scopes = (len(data["permit"].split())-4)//12
    prefix = "" if mode in ("resume","approved") else "".join(reports[:scopes])
    agent = meter = judge = prefix
    for i,(buy,review) in enumerate(wakes):
        slot = f"/{i:03}"
        if i or mode != "approved":
            agent += review if i == 0 and mode == "resume" else buy
            if "bill"+slot not in data:
                meter += tail.replace("641 7 ","641 9 ")
                judge += tail.replace("641 7 ","641 9 ")
            else:
                meter += review
                judge += line(643,i+1) if "end"+slot in data else tail
        if "end"+slot in data:
            agent += reports[scopes+i]
            meter += reports[scopes+i]
            judge += reports[scopes+i]
    expected = (agent+tail, meter+tail, judge+tail)
    if label == "cold":
        require(run["pipe"]["stdout"] == expected[2], "unattended output")
    else:
        incoming = "1\n"
        for role,out in zip(ROLES,expected):
            call = run["calls"][label+"-"+role]
            require(call["role"] == role and call["stdin"] == incoming and call["stdout"] == out,
                    "handoff "+label+" "+role)
            incoming = out
        require(run["states"][label] == digests(data), "snapshot "+label)
    return data


def compare(run):
    a = run["calls"]
    data = relay(run,"normal")
    other = as_bytes(run["manual"])
    reports,wakes,tail = simulate(other)
    journal = lambda d: {k:v for k,v in d.items() if k.startswith("w/")}
    require(journal(data) == journal(other) == journal(relay(run,"shuffled"))
            and len(wakes) == 3 and len(reports) == 5 and tail == line(641,1,4,3,5,5,9,1,2), "effects")
    manual = []
    for i,(buy,review) in enumerate(wakes,1):
        pre = "".join(reports[:2]) if i == 1 else reports[i]
        scope = ([9,1,1],[21,2,1],[9,1,2])[i-1]
        wait = line(641,10,1,i,8-i,i+1,*scope)
        for tag,inp,out in (("ask","2\n",pre+buy+wait),("bill",buy,review),("ack",review,line(643,i))):
            call = a[tag+str(i)]
            require(call["stdin"] == inp and call["stdout"] == out, "manual "+tag)
            manual.append(call)
    manual.append(a["finish"])
    require(a["finish"]["stdin"] == "2\n" and a["finish"]["stdout"] == reports[-1]+tail, "finish")
    automatic = [a["normal-"+r] for r in ROLES]
    def cost(seq,raw):
        return dict(processes=len(seq), stdin_bytes=sum(len(s["stdin"]) for s in seq),
                    stdout_bytes=sum(s["size"] for s in seq), cpu_ms=sum(s["cpu_ms"] for s in seq),
                    retained_bytes=sum(len(v) for k,v in raw.items() if k.startswith(("ask/","bill/","end/","w/"))))
    return dict(manual=cost(manual,other),pipeline=cost(automatic,data))


def interruption(run):
    calls, states = run["calls"], run["states"]
    stages = [as_bytes(run[s]) for s in ("interrupted","paid","approved")]
    for i,(state,tag) in enumerate(zip(stages,("stopped","delivered","approval")),1):
        simulate(state,i)
        require(states[tag] == digests(state), "checkpoint "+tag)
    reports, pairs, _ = simulate(stages[0],1)
    (buy,review), = pairs
    require(calls["stopped"]["alive"] and calls["stopped"]["exit"] != 0
            and calls["stopped"]["stdout"] == "".join(reports)+buy
            and states["stopped"] == states["refused"] and calls["refused"]["stdout"] == line(641,4,1,1,7,2,9,1,1)
            and states["delivered"] == states["duplicate"] == states["billed"]
            and all(calls[k]["stdin"] == buy and calls[k]["stdout"] == review
                    for k in ("delivered","duplicate","otherBill"))
            and calls["approval"]["stdin"] == review and states["approval"] == states["ready"]
            and states["rechecked"] == states["beforeChanged"] and states["stale"] == states["newTicket"],
            "lost, duplicate or mismatched delivery")
    for i,tag in enumerate(("haltMeter","haltJudge","paused")):
        require(states[tag] == digests({**stages[i],"halt":b"1\n"}) and
                calls[tag]["stdout"] == line(641,6,i+1,1,7,2,9,1,1), "pause "+tag)
    for label in ("branch","revision","cost","scope","task","swapped","empty"):
        if label == "empty" and not run["ok"]:
            continue
        reject = as_bytes(run["reject-"+label])
        changes = [k for k,v in stages[-1].items() if reject[k] != v]
        if label == "swapped":
            require(sorted(changes) == ["bill/000","sample/000"]
                    and states["otherBill"]["bill/000"] == sha(reject["bill/000"]), "fork")
            simulate({k:v for k,v in reject.items() if k!="end/000"},2)
        elif label == "empty":
            require(changes == ["end/000"] and not reject["end/000"], "truncated")
        else:
            before,after = (d["permit"].split() for d in (stages[-1],reject))
            index = dict(branch=1,revision=2,cost=3,scope=15,task=13)[label]
            require(changes == ["permit"] and [j for j,(x,y) in enumerate(zip(before,after)) if x!=y] == [index],
                    "scope mutation "+label)
        require(states[label] == states["before-"+label] == digests(reject), "negative "+label)
    first = relay(run,"recovered","resume")
    if run["ok"]:
        second = relay(run,"continued","approved")
        require(states["rollback"] == states["ready"] and calls["rollback"]["stdout"] == calls["ready"]["stdout"]
                and states["continued"] == states["repeat"] and
                all(v == second[k] for k,v in first.items() if k.startswith("w/")), "recovery or rollback")


def package(raw, run):
    data = raw[HERE+"v06/CCL-Stride-1.zip"]
    parent = unpack_zip(raw["docs/evidence/pulse/v06/CCL-Pulse-1.zip"])
    items = {k:parent[k] for k in ("source","station.exe","work/w/000","prep/a","prep/plan")}
    items.update({"使用说明.txt":raw["stride/使用说明.txt"],"go.txt":b"1\n","inspect.txt":b"0\n"})
    state = relay(run,"cold")
    items.update({"work/"+k:v for k,v in state.items() if k=="permit" or k.startswith("sample/")})
    require(raw["stride/offset.cclng"] == raw["tally/offset.cclng"].replace(b",8+", b",wat()+"), "offset")
    rights = ("r bill 8,r end 8,m w 241,w ask 8", "r w 241,r ask 8,r end 8,r sample 8,w bill 8",
              "r w 241,r ask 8,r bill 8,r sample 8,w end 8")
    for name,ports in zip(ROLES,rights):
        spec = raw[f"stride/{name}.plan"]
        require(spec.decode().splitlines()[10:] == ["r permit 0","r halt 0",*ports.split(",")], "port rights")
        items[name+"/source"] = parent["source"]
        items[name+"/recipe"] = spec
        for i,source in enumerate(("stride/"+name,"stride/offset","pulse/events","pulse/loop","stride/main")):
            items[f"{name}/add/{i:03}"] = raw[source+".cclng"]
        for i,k in enumerate(("check","make")):
            req = "".join(line(v) for v in (i,7,8,28,11,13,29,30,31,32))
            items[name+"/"+k+".ints"] = req.encode()
            require(run["calls"][name+"-"+k]["stdin"] == req, "build input")
    pipe = run["pipe"]
    require(items == unpack_zip(data) and digests(items) == run["files"] and sha(data) == run["zip"]
            and pipe["native"] == 3 and not pipe["exit"] and not pipe["timeout"] and not pipe["stderr"]
            and pipe["command"] == r"..\agent\linked.exe < ..\go.txt | ..\meter\linked.exe | ..\judge\linked.exe"
            and run["states"]["inspect"] == digests(state) and run["calls"]["inspect"]["stdout"] == line(641,0,4,3,5,5,9,1,2),
            "cold package or static pipe")


def costs(runs):
    calls = [c for r in runs.values() for c in r["calls"].values()]
    return dict(calls=len(calls)+3, elapsed_ms=sum(r["wall_ms"] for r in runs.values()),
                tapped_cpu_ms=sum(c["cpu_ms"] for c in calls),
                scratch_snapshot_bytes=sum(r["scratch_bytes"] for r in runs.values()))


def check(raw):
    idx = json.loads(raw[INDEX])
    runs = {k:json.loads(raw[HERE+k+"/result.json"]) for k in RUNS}
    contract = json.loads(raw["experiments/stride/contract.json"])
    limits = contract["limits"]
    require(idx["id"] == contract["id"] == "stride.win64@1" and idx["platform"] == "Windows x64"
            and idx["claims"] == dict(wire=641, independent_os_sandbox=False, manual_dynamic_relay=False,
                                      simulated=True, shared_rollback_detected=False, new_learning=False)
            and all(sha(raw[k]).lower() == v for k,v in idx["sha256"].items()), "scope or seal")
    inputs = unpack_zip(raw[HERE+"inputs.zip"])
    require(set(inputs) == {h+"/"+f for r in runs.values() for f,h in r["inputs"].items()} and
            all(sha(v) == k.split("/")[0] for k,v in inputs.items()), "archived inputs")
    for file,h in runs["v07"]["inputs"].items():
        require(any(sha(raw[p]) == h for p in ("stride/"+file,"experiments/stride/"+file) if p in raw),
                "source identity")
    use = costs(runs)
    require(use == idx["usage"] and use["calls"] <= limits["calls"] == 190
            and use["elapsed_ms"] <= limits["elapsed_ms"] == 210000
            and use["scratch_snapshot_bytes"] <= limits["scratch_mib"]*2**20
            and sum(len(raw[k]) for k in idx["sha256"]) < limits["evidence_mib"]*2**20, "budget")
    pulse = json.loads(raw["docs/evidence/pulse/v06/result.json"])
    require({k:r["failure"].strip() for k,r in runs.items() if not r["ok"]} == idx["failures"]
            and set(idx["failures"]) == {"v01","v04"} and runs["v04"]["failure"] == "empty exit 9"
            and runs["v01"]["failure"].strip() == "normal output "+runs["v01"]["calls"]["normal-judge"]["stdout"].strip(),
            "original failures")
    for label,r in runs.items():
        build = runs["b01" if label in ("b01","v01") else "b02"]
        require(r["images"] == build["images"] and r["run"] == label and r["path"] == "", "identity "+label)
        for tag,c in r["calls"].items():
            if tag in ("build","verify"):
                image = runs["v06"]["files"]["station.exe"]
            elif tag.endswith(("-make","-check")):
                image = pulse["loader"]
            elif tag == "prep" or tag.endswith("-build"):
                image = pulse["station"]["ccl.exe"]
            else:
                image = build["images"][c.get("role","agent")]
            code = 2 if tag in ("forged","invalid","stale","rechecked","swapped","branch","revision","cost","scope","task") else 0
            if tag in ("stopped","empty"):
                code = -1 if tag == "stopped" else 9
            require(c["image"] == image and c["exit"] == code and not c["timeout"] and not c["stderr"]
                    and 0 <= c["wall_ms"] <= limits["timeout_ms"] and c["cpu_ms"] >= 0
                    and sha(c["stdin"].encode()) == c["stdin_sha"] and sha(c["stdout"].encode()) == c["stdout_sha"]
                    and c["size"] == len(c["stdout"].encode()), "execution "+label+"/"+tag)
        if "prep" in r["calls"]:
            for role in ROLES:
                require(r["calls"][role+"-make"]["stdout"] == r["calls"][role+"-check"]["stdout"], "source check")
    relay(runs["v01"],"normal")
    live, denied = runs["v02"], runs["v03"]
    require(compare(live) == idx["comparison"], "manual comparison")
    reverse, full = relay(live,"reverse"), relay(live,"full")
    require(len([k for k in full if k.startswith("end/")]) == 8 and reverse["w/001"] != as_bytes(live["normal"])["w/001"],
            "capacity and order")
    for tag in ("refuse","denied","capped","partial","silent","ambiguous"):
        relay(denied,tag)
    st = denied["states"]
    require(st["denied"] == st["stillDenied"] == st["forged"] and st["silent"] == st["noRetry"]
            and st["invalid"] == st["fresh"] and denied["calls"]["noRetry"]["stdout"] == line(641,4,1,1,7,2,9,1,1),
            "authority or retry")
    for key in ("v04","v05"):
        interruption(runs[key])
    package(raw,runs["v06"])
    fit, x, y = (relay(runs["v07"],k) for k in ("fit","differX","differY"))
    for twin,change,task in ((x,"sample/003",593),(y,"sample/001",712)):
        require([k for k,v in fit.items() if k.startswith(("sample/","permit")) and twin[k]!=v] == [change]
                and "ask/002" not in fit and struct.unpack_from("<I",twin["ask/002"],44)[0] == task+1,
                "counterfactual")
