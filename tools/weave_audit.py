"""Offline Weave verifier. Enumerate unknown inputs; rebuild every expected receipt."""
import json
import struct
from itertools import combinations, product

from pulse_audit import digests, line, sha
from tally_audit import as_bytes, pack, sealed, unpack_zip

HERE = "docs/evidence/weave/"
INDEX = HERE + "index.json"
ROLES = ("agent", "meter", "judge")
RUNS = ("b01", "v01", "v02", "v03", "v04", "v05", "v06", "v07")


def require(ok, reason):
    if not ok:
        raise ValueError("weave " + reason)


def words(data):
    require(len(data) % 4 == 0, "length")
    return [x-1 for x, in struct.iter_unpack("<I", data)]


def mask(ids):
    return sum(1 << (j-1) for j in ids)


def solution(job, values):
    """First smallest subset with the same output under all digit completions."""
    base, a, b, _ = job
    operands = [i for i in (a,b) if i]
    available = [i for i in operands if i in values]
    for size in range(len(available)+1):
        for group in combinations(available, size):
            if not operands:
                return base, set()
            domains = [[values[i]] if i in group else range(10) for i in operands]
            answers = {base + (v[0] if len(v)==1 else v[0]*v[1]) for v in product(*domains)}
            if len(answers) == 1:
                return answers.pop(), set(group)
    return -1, set()


def external(data):
    return {k:v for k,v in data.items() if k in ("permit","halt","w/000") or k.startswith("sample/")}


def replay(data, stop=1):
    plan = list(map(int,data["permit"].split()))
    cap = plan[3]
    jobs = {i//4:plan[i:i+4] for i in range(4,len(plan),4)}
    require(plan[0] == 651 and min(plan[1:3]) > 0 and 0 <= cap <= 6 and 1 <= len(jobs) <= 6
            and len(plan)%4 == 0, "scope")
    expected = external(data)
    samples = [list(map(int,v.split())) for k,v in data.items() if k.startswith("sample/")]
    issued, active, witness, ancestry, rows = {}, {}, {}, {}, {}
    for i,job in jobs.items():
        base,a,b,right = job
        require(0<=base<=900000 and 0<=a<i and (not b or (0<b<i and a and b!=a)) and right in (0,1,2), "job")
        slot = f"/{i-1:03}"
        if "ask"+slot not in data:
            continue
        ask = words(data["ask"+slot])
        require(len(ask)>=19 and right>0, "denied")
        q, bits, nonce = ask[1], ask[4], ask[5:13]
        require(1<=q<=cap and q not in issued and all(0<=x<256 for x in nonce), "reservation")
        issued[q] = i
        parents = {j for j in witness if bits & mask([j])}
        addr, selected = solution(job,{j:witness[j][4] for j in parents})
        require(addr>=0 and selected==parents and mask(parents)==bits
                and all(witness[j][1]<q for j in parents), "insufficient proof")
        closure = parents.union(*(ancestry[j] for j in parents))
        chain = sum((witness[j] for j in sorted(closure)), [])
        ask = sealed([651,q,i,addr,bits,*nonce,len(plan),*plan,*chain])
        expected["ask"+slot] = pack(ask)
        value, phase, reason = -1, 1, 6 if closure <= active.keys() else 4
        if "bill"+slot in data:
            matches = [v for t,x,v in samples if (t,x)==(i,addr)]
            require(len(matches)==1 and 0<=matches[0]<=9, "sample")
            value,phase = matches[0],2
            bill = sealed(ask+[value])
            expected["bill"+slot] = pack(bill)
            if "open"+slot in data:
                require(right==2, "unexpected release")
                expected["open"+slot] = pack(bill)
            if "end"+slot in data:
                require(right==1 or "open"+slot in expected, "unlicensed")
                end = sealed(bill+[8])
                expected["end"+slot] = pack(end)
                phase = 3
                if "done"+slot in data:
                    phase = 4
                    done = sealed(end+[9])
                    expected["done"+slot] = pack(done)
                    witness[i] = [i,q,addr,bits,value,*nonce]
                    ancestry[i] = closure
                    if "loss"+slot in data:
                        flags = words(data["loss"+slot])[-3:-1]
                        require(flags == [1,-1] or (len(flags)==2 and flags[0]==2 and
                                0<=flags[1]<=9 and flags[1]!=value), "loss")
                        expected["loss"+slot] = pack(sealed(done+flags))
                        reason = flags[0]+1
                    elif reason!=4:
                        active[i] = value
                        reason = 1
        rows[i] = [phase,reason,value,active.get(i,-1),addr,bits,mask(closure)]
    count = len(issued)
    require(set(issued)==set(range(1,count+1)) and expected==data, "inventory or witness")
    stale = sum(row[1] in (2,3,4) for row in rows.values())
    for i,job in jobs.items():
        if i not in rows:
            addr, parents = solution(job,active)
            why = 5 if addr<0 else 7 if not job[3] else 8 if count==cap else 9
            rows[i] = [0,why,-1,-1,addr,-1 if addr<0 else mask(parents),0]
    out = "".join(line(652,i,*rows[i]) for i in jobs)
    out += line(653,stop,count,cap-count,len(active),stale,count-stale-len(active),len(jobs)-count)
    return jobs,rows,active,out


def wake(data,i,fresh):
    a = words(data[f"ask/{i-1:03}"])
    return line(-1,i,fresh,a[1],*a[15:17],*a[5:13])


def relay(run, tag, before=None, mode=1, cold=False):
    # Recreate a pass from the previous state; peer fixtures are hidden until after choice.
    dst = as_bytes(run["state-"+tag if cold else tag])
    src = dict(before) if before is not None else external(dst)
    for key,v in dst.items():
        if key.startswith(("open/","loss/")) and key not in src:
            src[key] = v
    jobs = replay(src)[0]
    agent = meter = judge = ""
    stop = 1
    for i,job in jobs.items():
        _,rows,active,_ = replay(src)
        phase,why,_,_,addr,bits,_ = rows[i]
        slot = f"/{i-1:03}"
        fresh = why==9 and (mode!=3 or set(job[1:3]) <= (active.keys() | {0}))
        if fresh:
            ask = dst.get("ask"+slot,b"")
            q = 1+sum(k.startswith("ask/") for k in src)
            require(words(ask)[1:5] == [q,i,addr,bits], "issue order or known support "+tag)
            src["ask"+slot] = ask
        if fresh or (phase==2 and why==6 and (job[3]==1 or "open"+slot in src)):
            agent += wake(src,i,int(fresh))
            q = words(src["ask"+slot])[1]
            if fresh and "bill"+slot not in dst:
                require(not any(list(map(int,v.split()))[:2]==[i,addr] for k,v in src.items()
                                if k.startswith("sample/")), "unexplained missing charge")
                meter += line(657,i,q)
                judge += line(657,i,q)
                stop = 3
                break
            if fresh:
                src["bill"+slot] = dst["bill"+slot]
            if fresh and job[3]==2:
                meter += line(654,i,q)
                judge += line(654,i,q)
            else:
                meter += wake(src,i,0)
                judge += line(655,i,q)
                src["end"+slot] = dst["end"+slot]
                phase = 3
        if phase==3 and why!=4:
            src["done"+slot] = dst["done"+slot]
        if mode==2 and i not in replay(src)[2]:
            stop = 2
            break
    require(src==dst,"lost or unsolicited effect "+tag)
    summary = replay(src,stop)[3]
    if cold:
        shell = run[tag]
        require(shell["stdout"] == judge+summary and not shell["exit"] and not shell["stderr"]
                and not shell["timeout"] and shell["native"]==3 and 0<=shell["wall_ms"]<=15000
                and shell["command"]==r"..\agent\linked.exe < ..\go.txt | ..\meter\linked.exe | ..\judge\linked.exe",
                "cold pipe")
    else:
        incoming = line(mode)
        for role,body in zip(ROLES,(agent,meter,judge)):
            call = run["calls"][tag+"-"+role]
            require(call["role"]==role and call["stdin"]==incoming and call["stdout"]==body+summary,
                    "wire "+tag+" "+role)
            incoming = body+summary
        require(run["states"][tag]==digests(src), "state "+tag)
    return src


def read_only(run, tag, state, mode=0, stop=0):
    call = run["calls"][tag]
    require(call["stdin"]==line(mode) and call["stdout"]==replay(state,stop)[3]
            and run["states"][tag]==digests(state), "readback "+tag)


def loss(run, tag, base, slot, change):
    state = as_bytes(run[tag])
    require(base.keys() | {slot} == state.keys() and all(state[k]==v for k,v in base.items())
            and words(state[slot])[-3:-1]==change and run["states"]["before-"+tag]==digests(state),
            "wrong intervention "+tag)
    read_only(run,tag,state,1,1)
    return state


def comparison(r):
    metrics = {}
    for tag,mode in (("fifo",2),("static",3),("proof",1),("tight",1),("cheap",3),("nonzero",1)):
        data = as_bytes(r[tag])
        calls = [r["calls"][tag+"-"+role] for role in ROLES]
        metrics[tag] = dict(mode=mode, active=sorted(replay(data)[2]), spent=sum(k.startswith("ask/") for k in data),
                            cpu_ms=sum(c["cpu_ms"] for c in calls),
                            wire_bytes=sum(len(c["stdin"])+len(c["stdout"]) for c in calls),
                            ledger_bytes=sum(len(v) for k,v in data.items() if k.startswith(("ask/","bill/","end/","done/"))))
    return metrics

def trials(runs):
    r = runs["v01"]
    main = external(as_bytes(r["proof"]))
    answer = {1:3,2:0,3:5,4:2,5:4,6:9}
    for name,mode,early in (("fifo",2,[]),("static",3,[2,6]),("proof",1,[2,3,5,6]),
                            ("tight",1,[2,3]),("cheap",3,[2,6])):
        s = relay(r,name,mode=mode)
        env = dict(main)
        if name in ("tight","cheap"):
            env["permit"] = main["permit"].replace(b"7 6 10",b"7 3 10")
        require(external(s)==env and sorted(replay(s)[2])==early, "fair start "+name)
        end = relay(r,name+"-late",s,mode)
        require(end["open/000"] == s["bill/000"],"late grant")
        if env==main:
            require(replay(end)[2]==answer,"full settlement")
            read_only(r,name+"-repeat",end,1,1)
    alt = relay(r,"nonzero")
    require([k for k in main if main[k]!=alt[k]]==["sample/007"] and sorted(replay(alt)[2])==[2,6],
            "counterfactual")
    require(replay(relay(r,"nonzeroLate",alt))[2]=={**answer,2:1,3:8,5:6}, "new address")
    shuffled = relay(r,"permuted")
    require(sorted(external(shuffled).values())==sorted(main.values())
            and sorted(replay(shuffled)[2])==[2,3,5,6], "permutation")
    bad = runs["v02"]
    clean = relay(bad,"clean")
    r = runs["v03"]
    a = relay(r,"clean")
    loss(r,"local",a,"loss/000",[1,-1])
    loss(r,"conflict",a,"loss/001",[2,1])
    loss(r,"shared",relay(r,"twoParents"),"loss/000",[1,-1])
    loss(r,"sameValue",relay(r,"zeros"),"loss/000",[1,-1])
    wait = relay(r,"waiting")
    ready = as_bytes(r["uncommitted"])
    prior = {**wait,"open/002":wait["bill/002"]}
    notice = wake(wait,3,0)
    c = r["calls"]
    require(ready=={**prior,"end/002":pack(sealed(words(wait["bill/002"])+[8]))}
            and c["trigger"]["stdout"]==notice+replay(prior,5)[3] and c["trigger"]["stdin"]=="4\n"
            and c["reviewOnly"]["stdin"]==c["reviewOnly"]["stdout"]==c["lateApproval"]["stdin"]==notice
            and c["lateApproval"]["stdout"]==line(655,3,3) and r["states"]["lateApproval"]==digests(ready),
            "pending late grant")
    late = loss(r,"late",ready,"loss/001",[1,-1])
    ok = relay(r,"unaffected",ready)
    require("done/002" not in late and sorted(replay(ok)[2])==[2,3,5,6]
            and replay(relay(r,"ordinary",ready))[2]==answer, "stale approval or collateral damage")
    r = runs["v04"]
    c,st = r["calls"], r["states"]
    cut = as_bytes(r["cut"])
    require(replay(cut)[1][1][0]==1 and c["stopped"]["alive"] and c["stopped"]["stdout"]==wake(cut,1,1),
            "actual interruption")
    bypass = relay(r,"bypass",cut)
    billed = as_bytes(r["billed"])
    require(billed=={**bypass,"bill/000":pack(sealed(words(cut["ask/000"])+[3]))}
            and st["delivered"]==st["duplicate"]==digests(billed)
            and all(c[k]["stdin"]==wake(cut,1,1) and c[k]["stdout"]==line(654,1,1)
                    for k in ("delivered","duplicate")) and replay(relay(r,"late",billed))[2]==answer, "duplicate")
    other = relay(r,"other")
    other_end = relay(r,"otherLate",other)
    for tag in ("wrongGrant","version","haltMeter","graft","otherApproval","cycle"):
        dst = as_bytes(r[tag])
        require(st["before-"+tag]==st[tag]==digests(dst) and not c[tag]["stdout"], "failed write "+tag)
        if tag=="haltMeter":
            read_only(r,"haltAgent",dst,1,4)
            require("halt" in dst, "halt")
        else:
            try:
                replay(dst)
            except ValueError:
                pass
            else:
                require(False,"valid negative "+tag)
    graft = as_bytes(r["graft"])
    require(all(graft[k]==v for k,v in other_end.items() if not k.endswith("/002") or k.startswith("sample/"))
            and graft["done/002"]==as_bytes(r["late"])["done/002"],"fork")
    silent = relay(r,"missed")
    require(sorted(replay(relay(r,"resumed",silent))[2])==sorted(replay(relay(r,"absent"))[2])==[2,3,5,6],
            "silent or forbidden peer")
    r = runs["v05"]
    for name,mode,remain in (("early",2,[2,6]),("later",1,[2,3,5,6])):
        s = relay(r,name+"-wait",mode=mode)
        full = relay(r,name+"-complete",s)
        result = loss(r,name+"-loss",full,"loss/000",[1,-1])
        require(replay(full)[2]=={**answer,1:0} and sorted(replay(result)[2])==remain,"support order")
    require(external(as_bytes(r["early-complete"]))==external(as_bytes(r["later-complete"])), "same world")
    other = relay(r,"second",relay(r,"fork"))
    counter = loss(r,"counter",other,"loss/002",[2,7])
    require(replay(counter)[2]=={2:4,5:7}, "include the source itself")
    r = runs["v06"]
    read_only(r,"inspect",counter)
    require(sorted(replay(relay(r,"first",counter))[2])==[1,2,5],"resume failed check")
    return clean,main


def kit(raw, r, main):
    data = raw[HERE+"v07/CCL-Weave-1.zip"]
    parent = unpack_zip(raw["docs/evidence/pulse/v06/CCL-Pulse-1.zip"])
    files = {k:parent[k] for k in ("source","station.exe","prep/a","prep/plan","work/w/000")}
    files.update({"使用说明.txt":raw["weave/使用说明.txt"],"go.txt":b"1\n","inspect.txt":b"0\n"})
    files.update({"work/"+k:v for k,v in main.items()})
    common = "3 9,:- advance,:require stamp,:decode error,:unpack loadlog,:numbers policy,:seal baseof,:arrived owner,:- -,:- -,r permit 0,r halt 0,r loss 6,r open 6,"
    grants = ("r bill 6,r end 6,w ask 6,w done 6", "r ask 6,r end 6,r done 6,r sample 12,w bill 6",
              "r ask 6,r bill 6,r done 6,r sample 12,w end 6")
    for role,ports in zip(ROLES,grants):
        recipe = raw[f"weave/{role}.plan"]
        require(recipe.decode().splitlines()==(common+ports).split(","),"caps "+role)
        files[role+"/source"] = parent["source"]
        files[role+"/recipe"] = recipe
        for j,src in enumerate(("pulse/events","stride/offset","stride/main","weave/"+role,"weave/main")):
            files[f"{role}/add/{j:03}"] = raw[src+".cclng"]
        for op,name in enumerate(("check","make")):
            inp = "".join(line(i) for i in (op,7,11,28,29,30,30,30,31,32))
            files[role+"/"+name+".ints"] = inp.encode()
            require(r["calls"][role+"-"+name]["stdin"]==inp, "compiler input")
    require(unpack_zip(data)==files and sha(data)==r["zip"] and digests(files)==r["files"], "package")
    initial = relay(r,"pipe",cold=True)
    require(external(initial)=={**main,"w/000":files["work/w/000"]}, "cold setup")
    read_only(r,"inspect",initial)
    read_only(r,"final",relay(r,"late",initial,cold=True))


def costs(runs):
    calls = [c for r in runs.values() for c in r["calls"].values()]
    return dict(calls=len(calls)+6,elapsed_ms=sum(r["wall_ms"] for r in runs.values()),
                tapped_cpu_ms=sum(c["cpu_ms"] for c in calls),
                scratch_snapshot_bytes=sum(r["scratch_bytes"] for r in runs.values()))


def check(raw):
    idx = json.loads(raw[INDEX])
    runs = {k:json.loads(raw[HERE+k+"/result.json"]) for k in RUNS}
    contract = json.loads(raw["experiments/weave/contract.json"])
    pre = json.loads(raw[HERE+"precheck.json"])
    require(pre==dict(partial=121,unique=102,all_operands=100,additional=2,possible_false_zero=19,
                      missing_times_three=list(range(0,30,3)),missing_times_zero=[0]),"precheck")
    require(idx["id"]==contract["id"]=="weave.win64@1" and idx["platform"]=="Windows x64"
            and idx["claims"]==dict(wire=651, simulated=True, automatic_rebinding=False, learned=False, independent_os_sandbox=False)
            and all(sha(raw[k]).lower()==v for k,v in idx["sha256"].items()), "scope or seal")
    inputs = unpack_zip(raw[HERE+"inputs.zip"])
    require(set(inputs)=={h+"/"+f for r in runs.values() for f,h in r["inputs"].items()} and
            all(sha(v)==k.split("/")[0] for k,v in inputs.items()), "archived inputs")
    for file,h in runs["v07"]["inputs"].items():
        require(any(sha(raw[p])==h for p in ("weave/"+file,"experiments/weave/"+file) if p in raw), "sources")
    usage = costs(runs)
    cap = contract["limits"]
    require(usage==idx["usage"] and usage["calls"]<=cap["calls"]==180 and usage["elapsed_ms"]<=cap["elapsed_ms"]==180000
            and usage["scratch_snapshot_bytes"]<=cap["scratch_mib"]*2**20
            and sum(len(raw[k]) for k in idx["sha256"])<cap["evidence_mib"]*2**20, "budget")
    require({k:r["failure"] for k,r in runs.items() if not r["ok"]}==idx["failures"]
            =={"v02":"local exit 2","v05":"counter outcome"},"failures")
    pulse = json.loads(raw["docs/evidence/pulse/v06/result.json"])
    for label,r in runs.items():
        require(r["run"]==label and r["path"]=="" and r["images"]==runs["b01"]["images"], "images")
        for tag,c in r["calls"].items():
            if tag in ("build","verify"):
                image = runs["v07"]["files"]["station.exe"]
            elif tag.endswith(("-make","-check")):
                image = pulse["loader"]
            elif tag=="prep" or tag.endswith("-build"):
                image = pulse["station"]["ccl.exe"]
            else:
                image = r["images"][c.get("role","agent")]
            code = 2 if tag in ("wrongGrant","version","haltMeter","graft","otherApproval","cycle") or (tag=="local" and label=="v02") else 0
            if tag=="stopped":
                code = -1
            require(c["image"]==image and c["exit"]==code and not c["timeout"] and not c["stderr"]
                    and 0<=c["wall_ms"]<=cap["timeout_ms"] and c["cpu_ms"]>=0
                    and sha(c["stdin"].encode())==c["stdin_sha"] and sha(c["stdout"].encode())==c["stdout_sha"]
                    and c["size"]==len(c["stdout"].encode()), "execution "+label+"/"+tag)
        if "prep" in r["calls"]:
            for role in ROLES:
                require(r["calls"][role+"-make"]["stdout"]==r["calls"][role+"-check"]["stdout"], "source check")
    read_only(runs["b01"],"inspect",as_bytes(runs["b01"]["clean"]))
    clean,main = trials(runs)
    malformed = raw[HERE+"v02/malformed.bin"]
    require(malformed==pack(sealed(words(clean["done/000"])+[1,4294967284]))
            and runs["v02"]["states"]["before-local"]==digests({**clean,"loss/000":malformed}),"negative fixture")
    require(idx["comparison"]==comparison(runs["v01"]),"costs")
    kit(raw,runs["v07"],main)
