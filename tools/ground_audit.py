"""Ground 1: independent finite set semantics. Never execute the subject or use its decisions."""
import io
import json
from collections import Counter
from itertools import product
from zipfile import ZipFile

from pulse_audit import sha, digests
from tally_audit import unpack_zip
from splice_audit import PARENT, costs, lines
from batchlink_audit import cost
from pairstep_audit import MODELS, trace, view
from shutter_audit import HERE as OLD

HERE = "docs/evidence/ground/"
INDEX = HERE+"index.json"
KIT = "CCL-Ground-1.zip"
RUNS = ("b01","v01","v02","b02","v06","v07","v03","v04","v05")
ROLES = ("match","intake","derive","inspect","direct")
CHAIN = ROLES[1:4]
CLAIMS = dict(live=True, whole_prefix=True, fixed_query=True, grounded=True, authenticated=False,
              isolation_by_os=False, independent_compiler=False, learned=False)
FAILURES = {"v02":"evidence-0 release","v07":"hidden output 814\n1\n"}
DENY = lines(815)


def require(ok, why):
    if not ok:
        raise ValueError("ground "+why)


def call(r, name, image, msg="", answer=""):
    c = r["calls"][name]
    require((c["image"],c["stdin"],c["stdout"]) == (image,msg,answer), "wire "+name)


def flow(r, tag, request, epoch, k, status, files, steps=3):
    msg = lines(*request)
    for i,role in enumerate(CHAIN[:steps]):
        answer = DENY if k is None else lines(813,epoch,k)
        if i==2:
            answer = DENY if status is None else lines(814,status)
        call(r,tag+"-"+role,r["images"][role],msg,answer)
        msg = answer
    require(digests(files)==r["states"][tag],"store "+tag)


def build(raw, runs, archive):
    old = json.loads(raw[PARENT+"result.json"])
    seed = unpack_zip(raw[PARENT+"CCL-Pulse-1.zip"])
    cc = old["station"]["ccl.exe"]
    kit = {p:seed[p] for p in ("source","station.exe","prep/a","prep/plan")}
    kit["使用说明.txt"] = raw["ground/使用说明.txt"]
    grants = dict(match="r model 6\nr permit 0\nr tape 0\n",
                  intake="r table 0\nr view 16\nw raw 17\n",
                  derive="r raw 17\nw table 0\nw view 16\n",
                  inspect="r table 0\nr view 16\nr raw 17\n",direct="r raw 17\n")
    for name in ("b01","b02","v05"):
        r = runs[name]
        for flag,tag in enumerate(("verify","build")):
            call(r,tag,sha(seed["station.exe"]),lines(flag),lines(3,2,*range(4,13)))
        call(r,"prep",cc)
        for role in CHAIN if name=="v05" else ROLES:
            parts = [raw["footprint/common.cclng"],archive[r["inputs"]["common.cclng"]]]
            if role=="match":
                parts = [raw["pairstep/choose.cclng"],raw["shutter/guard.cclng"]]
            if role in ("intake","inspect"):
                parts.append(archive[r["inputs"]["verify.cclng"]])
            parts.append(archive[r["inputs"][role+".cclng"]])
            recipe = archive[r["inputs"][role+".plan"]]
            require(recipe.endswith(grants[role].encode()) and recipe.count(b"\n")==1+len(parts)+grants[role].count("\n"),
                    "grants "+role)
            ids = range(28,28+len(parts))
            out = lines(*map(len,parts),len(recipe))
            call(r,role+"-make",old["loader"],lines(1,*ids),out)
            if name!="v05":
                call(r,role+"-check",old["loader"],lines(0,*ids),out)
            else:
                kit[role+"/recipe"] = recipe
                kit[role+"/make.ints"] = lines(1,*ids).encode()
                for i,b in enumerate(parts):
                    kit[f"{role}/add/{i:03}"] = b
            call(r,role+"-build",cc)
    return kit


def replay(raw, r):
    prior = json.loads(raw[OLD+"v01/result.json"])
    records = unpack_zip(raw[OLD+"records.zip"])
    require(r["states"]==prior["states"],"old records")
    outcomes = {}
    publications = []
    for name in (*MODELS,"observer","limited","mixed","joint"):
        d = {p:records[h] for p,h in r["states"][name].items()}
        events = list(map(int,d["permit"][5:].split()))[1:]
        tape = list(map(int,d["tape"][14:].split()))
        states = tape[::2]
        allowed = d["permit"][4] and list(map(view,states))==tape[1::2]
        fits = any(trace(m,events)[0]==states for m in MODELS)
        answer = lines(801,int(fits)) if allowed else DENY
        call(r,name,r["images"]["match"],lines(800),answer)
        outcomes[name] = int(fits) if allowed else None
        if allowed:
            publications.append((d["tape"],prior["calls"][name+"-2"]["stdout"].encode(),answer.encode()))
    require(outcomes["joint"]==1 and outcomes["mixed"]==0,"replay control")
    return dict(outcomes=outcomes,authorized_bytes=[sum(map(len,c)) for c in zip(*publications)],
                distinct=[len(set(c)) for c in zip(*publications)])


def closure(init, roots):
    """Simultaneous rounds, no native worklist or certificate checker."""
    _,_,r,n,p,q,*body = init
    rules = [(frozenset((a,b)),c) for a,b,c in zip(*[iter(body)]*3,strict=True)]
    facts = {i:1 for i in roots}
    for depth in range(2,n+1):
        additions = {c for pair,c in rules if pair<=facts.keys()}-facts.keys()
        if not additions:
            break
        facts.update(dict.fromkeys(additions,depth))
    return bytes(facts.get(i,0) for i in range(n)),int(p in facts)+2*int(q in facts)


def reconstruct(t):
    init = t["init"]
    _,e,r,n = init[:4]
    header = bytes([81,*init[1:]])
    rows = [closure(init,{j for j in range(r) if mask>>j&1}) for mask in range(1<<r)]
    d = {"raw/000":header,"table":header+b"".join(row for row,_ in rows)}
    frames = [d.copy()]
    states = [0]
    roots = set()
    reached = {0}
    for k,b in enumerate(t["batches"],1):
        d[f"raw/{k:03}"] = bytes([82,e,k,*b])
        private = bytearray([83,e,k])
        for x in b:
            (roots.add if x<r else roots.discard)(x%r)
            mask = sum(1<<i for i in roots)
            reached.add(mask)
            heights,status = closure(init,roots)
            private.extend([x,mask,status,*map(bool,heights)])
        states.append(status)
        d[f"view/{k-1:03}"] = bytes(private)
        frames.append(d.copy())
    require(states==t["expected"],"manual labels")
    return frames,dict(status=states,rows=len(rows),visited=sorted(reached),
                       classes=[sum(z==v for _,z in rows) for v in range(4)],
                       events=sum(map(len,t["batches"])),table_bytes=len(d["table"]),
                       raw_bytes=sum(len(v) for p,v in d.items() if p.startswith("raw/")),
                       view_bytes=sum(len(v) for p,v in d.items() if p.startswith("view/")))


def exposure(init):
    # Exhaustive thought experiment, not observed frequencies or new native calls.
    r = init[2]
    last,trail = Counter(),Counter()
    witness = []
    values = [closure(init,{j for j in range(r) if m>>j&1})[1] for m in range(1<<r)]
    for path in product(range(2*r),repeat=4):
        m = 0
        seen = []
        for x in path:
            m = m | (1<<x) if x<r else m & ~(1<<(x-r))
            seen.append(values[m])
        last[seen[-1]] += 1
        trail[tuple(seen)] += 1
        if seen==[1,3,2,0]:
            witness.append(list(path))
    return dict(paths=sum(last.values()),last_classes=len(last),sequence_classes=len(trail),
                singleton_sequences=sum(x==1 for x in trail.values()),paths_for_1320=witness,
                smallest_final=min(last.values()),smallest_sequence=min(trail.values()))

def interventions(r, frames, t):
    origin = frames[-1]
    def patch(path,*edits):
        data = bytearray(origin[path])
        for pos,x in edits:
            require(data[pos]!=x,"empty perturbation")
            data[pos] = x
        return {**origin,path:bytes(data)}

    # Construct both coherent substitutions from changed events, not from the recorded views.
    swap,_ = reconstruct({**t,"batches":[[1,0],*t["batches"][1:]]})
    change,_ = reconstruct({**t,"batches":[*t["batches"][:-1],[3]],"expected":[*t["expected"][:-1],2]})
    probes = dict(hidden=patch("view/001",(6,0)),cycle=patch("table",(29,2),(31,2)),
                  omitted=patch("table",(61,0),(63,0)),truth=patch("view/000",(7,2)),
                  rawonly={**origin,"raw/001":swap[-1]["raw/001"]},
                  gap={p:b for p,b in origin.items() if p!="view/003"},stale=origin,
                  alternate=patch("table",(63,4)),joint=swap[-1],contrary=change[-1])
    accepted = dict(alternate=1,joint=1,contrary=2)
    for tag,d in probes.items():
        require(digests(d)==r["states"][tag],"intervention "+tag)
        answer = lines(814,accepted[tag]) if tag in accepted else DENY
        call(r,tag,r["images"]["inspect"],lines(813,61,5 if tag=="stale" else 6),answer)
    call(r,"blocked",r["images"]["intake"],lines(811,61,6,0),DENY)
    rejected = dict(invalid=[811,61,6,0,8],epoch=[811,60,6,0],duplicate=[811,61,5,3],
                    head=[810,7,1,2,1,0,0,0,0])
    for tag,msg in rejected.items():
        flow(r,tag,msg,None,None,None,{} if tag=="head" else origin)
    return dict(reader_rejected=sorted(set(probes)-set(accepted)),reader_accepted=accepted,
                intake_rejected=["blocked",*rejected])


def recovery(r, frames):
    pending = {**frames[1],"raw/002":frames[2]["raw/002"]}
    second = (811,61,1,2,4)
    third = (811,61,2,3)
    flow(r,"pending",second,61,2,None,pending,1)
    require(digests(pending)==r["states"]["missing"],"missing view")
    call(r,"missing",r["images"]["inspect"],lines(813,61,2),DENY)
    call(r,"early",r["images"]["intake"],lines(*third),DENY)
    flow(r,"resume",(812,61,2),61,2,1,frames[2])
    call(r,"duplicate",r["images"]["intake"],lines(*second),DENY)
    flow(r,"built",third,61,3,None,frames[3],2)
    flow(r,"reread",(812,61,3),61,3,3,frames[3])


def evaluate(raw, runs):
    archive = unpack_zip(raw[HERE+"records.zip"])
    kit = build(raw,runs,archive)
    old = replay(raw,runs["v01"])
    live,cold = runs["v06"],runs["v05"]
    require(cold["rebuilt"]=={k:live["images"][k] for k in CHAIN},"rebuild")
    tasks = json.loads(raw["experiments/ground/tasks.json"])
    results = {}
    for name,t in tasks.items():
        frames,stats = reconstruct(t)
        results[name] = stats
        epoch = t["init"][1]
        for i,files in enumerate(frames):
            tag = f"{name}-{i}"
            z = stats["status"][i]
            msg = [811,epoch,i-1,*t["batches"][i-1]] if i else t["init"]
            flow(live,tag,msg,epoch,i,z,files)
            call(live,tag+"-direct",live["images"]["direct"],lines(813,epoch,i),lines(814,z))
            if name=="evidence":
                kit[f"case/{i}.ints"] = lines(*msg).encode()
                flow(cold,f"cold-{i}",msg,epoch,i,z,files)
        if name=="evidence":
            require(4 not in stats["visited"],"unused mask")
            # v02 filled absent slots with the range index. Reader never released a status.
            failed = {"raw/000":frames[0]["raw/000"]}
            failed["table"] = failed["raw/000"]+bytes(
                1 if j<4 and mask>>j&1 else 24+mask*8+j for mask in range(16) for j in range(8))
            flow(runs["v02"],"evidence-0",t["init"],61,0,None,failed)
            # v07 had already stopped on the bad fixture before saving a frame.
            # The separate inventory is an after-failure check only.
            require(frames[-1]["view/002"][6]==0 and
                    json.loads(raw[HERE+"v07/after.json"])==digests(frames[-1]),"unchanged fixture")
            call(runs["v07"],"hidden",live["images"]["inspect"],lines(813,61,6),lines(814,1))
            probes = interventions(runs["v03"],frames,t)
            recovery(runs["v04"],frames)
    blob = raw[HERE+"v05/"+KIT]
    with ZipFile(io.BytesIO(blob)) as z:
        require({"demo/view/","demo/raw/","bin/"}<=set(z.namelist()),"empty directories")
    require(sha(blob)==cold["zip"] and unpack_zip(blob)==kit and digests(kit)==cold["files"],"cold content")
    calls = live["calls"]
    return dict(replay=old,live=results,changes=probes,exposure=exposure(tasks["evidence"]["init"]),
                by_role={k:cost([c for p,c in calls.items() if p.endswith("-"+k)]) for k in ROLES[1:]},
                released_bytes=sum(c["size"] for p,c in calls.items() if p.endswith("-inspect")))


def check(raw):
    idx = json.loads(raw[INDEX])
    meta = json.loads(raw["experiments/ground/contract.json"])
    runs = {n:json.loads(raw[HERE+n+"/result.json"]) for n in RUNS}
    require(idx["id"]==meta["id"]=="ground.win64@1" and idx["claims"]==CLAIMS
            and idx["platform"]=="Windows x64" and idx["failures"]==FAILURES,"claims")
    expected = {HERE+"records.zip",HERE+"v07/after.json",HERE+"v05/"+KIT,*(HERE+n+"/result.json" for n in RUNS)}
    current = runs["v05"]["inputs"]
    for f,h in current.items():
        path = ("experiments/ground/" if f.endswith((".ps1",".json")) else "ground/")+f
        expected.add(path)
        require(sha(raw[path])==h,"input "+f)
    require(current["contract.json"]=="6757D9EEC9166104CDD69B3FC50A30B50B8BFF10B8C269F6B52F5A8952D7C4C5"
            and current["tasks.json"]=="E2C819DFF0287B919B9946E31A7D631D9ECE814C8414E2ED9E4579E7D7B77695","contract")
    require(set(idx["sha256"])==expected and all(sha(raw[p]).lower()==v for p,v in idx["sha256"].items()),"inventory")
    archive = unpack_zip(raw[HERE+"records.zip"])
    require(sha(raw[HERE+"records.zip"])=="92B169147562695F5836672FA4BAF644E2F8A46BFF38EEFBF0D903896A49C702",
            "archive identity")
    members = {h for n,r in runs.items() if n!="v01" for d in r["states"].values() for h in d.values()}
    members.update(h for r in runs.values() for h in r["inputs"].values())
    require(set(archive)==members and all(sha(v)==h for h,v in archive.items()),"records")
    prior = 0
    for name,num,frames in zip(RUNS,(18,10,3,18,68,1,23,12,30),(0,10,1,0,17,0,14,5,7),strict=True):
        r = runs[name]
        base = "b01" if name in RUNS[:3] else "b02"
        actors = runs[base]["images"]
        changed = {f for f,h in r["inputs"].items() if current.get(f)!=h}
        allowed = {"derive.cclng","direct.cclng","verify.cclng"} if base=="b01" else (
            {"changes.ps1","restore.ps1"} if name=="v07" else set())
        require(changed==allowed and runs[base]["inputs"].items()<=r["inputs"].items()
                and set(actors)==set(ROLES) and len(set(actors.values()))==5,"revision "+name)
        require(r["run"]==name and r["path"]=="" and r["os"].startswith("Microsoft Windows NT ")
                and r["ok"] is (name not in FAILURES) and r.get("failure")==FAILURES.get(name)
                and r["images"]==actors and r.get("owner",name)==base and r["priorCalls"]==prior
                and len(r["calls"])==num and len(r["states"])==frames and r["scratch_bytes"]>0
                and r["wall_ms"]>0 and {"contract.json","tasks.json"}<=r["inputs"].keys(),"batch "+name)
        for key,c in r["calls"].items():
            require(c["exit"]==0 and not c["timeout"] and not c["stderr"] and 0<=c["wall_ms"]<=15000
                    and c["cpu_ms"]>=0 and sha(c["stdin"].encode())==c["stdin_sha"]
                    and sha(c["stdout"].encode())==c["stdout_sha"] and len(c["stdout"].encode())==c["size"],"stream "+key)
        prior += num
    caps = meta["limits"]
    u = costs(runs)
    require(idx["usage"]==u and prior==u["calls"]<=caps["calls"]==184
            and u["elapsed_ms"]<=caps["elapsed_ms"]==210000 and caps["timeout_ms"]==15000
            and u["scratch_snapshot_bytes"]<=64*2**20==caps["scratch_mib"]*2**20
            and sum(len(raw[k]) for k in expected|{INDEX})<8*2**20==caps["evidence_mib"]*2**20,"budget")
    require(idx["comparison"]==evaluate(raw,runs),"analysis")
