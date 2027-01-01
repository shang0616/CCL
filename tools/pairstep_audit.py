"""PairStep 1. Offline finite-state oracle. No compiler, subject or driver calls."""
import json
from functools import lru_cache
from itertools import combinations, product

from pulse_audit import sha, digests
from tally_audit import unpack_zip
from splice_audit import lines, costs as aggregate, PARENT
from batchlink_audit import cost

HERE = "docs/evidence/pairstep/"
INDEX = HERE+"index.json"
KIT = "CCL-PairStep-1.zip"
RUNS = ("b01","v01","v02","b02","v03","v04")
MODELS = ("roots","other","swap","loss","recent","stale")
CASES = {name:(name,name,int(name in ("recent","stale"))) for name in MODELS}
CASES.update(equal=("roots","other",0),mirror=("roots","swap",0),forget=("roots","loss",0),
             short=("recent","stale",1),adapter=("roots","observer",0),wrongtask=("roots","roots",1))
CLAIMS = dict(wire=770, finite_step=True, whole_translation=False, external_execution=True,
              independent_backend=False, learned=False, held_out=False)


def require(ok, why):
    if not ok:
        raise ValueError("pairstep "+why)


def call(r, key, image, request="", answer=""):
    c = r["calls"][key]
    require((c["image"],c["stdin"],c["stdout"])==(image,request,answer),"wire "+key)
    return c


def row(rule, state, event):
    cells = [state%4,state//4]
    k,value = divmod(event,4)
    if rule in ("recent","stale"):
        cells = [value,cells[1 if rule=="stale" else 0]]
    else:
        if rule=="loss" and k==0:
            cells[1] = 0
        cells[k ^ int(rule=="swap")] = value
    return cells[0]+4*cells[1]


def table(rule):
    return tuple(row(rule,s,e) for s,e in product(range(16),range(8)))


def view(x):
    return x//4 | x%4


def compare(a,b):
    # Expand by depth to a fixed point, retaining the lexicographic minimum.
    paths = {(0,0):()}
    depth = 0
    while True:
        additions = {}
        for (i,j),path in paths.items():
            if len(path)!=depth:
                continue
            for e in range(8):
                pair = a[8*i+e],b[8*j+e]
                if pair not in paths:
                    additions[pair] = min(additions.get(pair,(9,)),path+(e,))
        if not additions:
            break
        paths.update(additions)
        depth += 1

    def witness(f):
        return min((p for (x,y),p in paths.items() if f(x)!=f(y)),key=lambda p:(len(p),p),default=())
    return sum(x!=y for x,y in zip(a,b,strict=True)),len(paths),witness(int),witness(view)


def wire(a,b):
    n,reach,h,p = compare(a,b)
    return lines(n,reach,len(h),*h,len(p),*p)


def trace(name,events):
    x = 0
    states = []
    for e in events:
        x = row(name,x,e)
        states.append(x)
    answers = [s%4 if name=="observer" else view(s) for s in states]
    return states,answers


def interleave(a,b):
    return lines(*(v for pair in zip(a,b,strict=True) for v in pair))


def build(raw, runs):
    before = json.loads(raw[PARENT+"result.json"])
    seed = unpack_zip(raw[PARENT+"CCL-Pulse-1.zip"])
    kit = {p:seed[p] for p in ("source","station.exe","prep/a","prep/plan")}
    kit["使用说明.txt"] = raw["pairstep/使用说明.txt"]
    cc = before["station"]["ccl.exe"]
    for key in ("b01","b02","v04"):
        r = runs[key]
        for flag,tag in enumerate(("verify","build")):
            call(r,tag,sha(seed["station.exe"]),lines(flag),lines(3,2,*range(4,13)))
        call(r,"prep",cc)
    for tag,role,ids,parts,grants in (
            ("b01","check",(0,0,1,28,29,30),("arith","product","check"),
             "2 6\n:- finish\n:start main\n:- -\n:- -\n:- -\n:- -\nr shell 0\nr program 0\nr image 0\n"),
            ("b02","choose",(28,29),("product","choose"),"2 2\n:- policy\n:- -\nr model 6\n")):
        plan = raw["pairstep/"+role+".plan"]
        require(plan==grants.encode(),"read-only plan")
        sizes = [int.from_bytes(seed["source"][4+i*3:7+i*3],"little") for i in ids if i<28]
        for i,name in enumerate(parts):
            data = raw["pairstep/"+name+".cclng"]
            kit[f"{role}/add/{i:03}"] = data
            sizes.append(len(data))
        kit[role+"/recipe"] = plan
        kit[role+"/make.ints"] = lines(1,*ids).encode()
        out = lines(*sizes,len(plan))
        for run in (runs[tag],runs["v04"]):
            call(run,role+"-make",before["loader"],lines(1,*ids),out)
            call(run,role+"-build",cc)
        call(runs[tag],role+"-check",before["loader"],lines(0,*ids),out)
    for name in (*MODELS,"observer"):
        call(runs["b01"],name+"-build",cc)
    return kit


def review(raw, runs, archive):
    pre,live = runs["v01"],runs["v02"]
    images = runs["b01"]["images"]
    rules = json.loads(raw["experiments/pairstep/rules.json"])
    require(tuple(rules)==MODELS,"closed corpus")
    common = raw["footprint/common.cclng"]
    shell = (b"fn step(x: I64, y: I64) -> I64:\n    return ?\n"
             +common[common.index(b"fn unite("):common.index(b"fn bit(")]+raw["pairstep/stream.cclng"])
    units = {k:shell.replace(b"?",v.encode()) for k,v in rules.items()}
    units["observer"] = units["roots"].replace(b"unite(x%4,x/4)",b"unite(x%4,x%4)")
    pe = {k:archive[h] for k,h in images.items() if k!="check"}
    results = {}
    for key,(s,t,task) in CASES.items():
        d = dict(shell=shell,program=units[s],image=pe[t])
        require(pre["states"][key]==digests(d),"pair "+key)
        a,b,c = table(s),table(t),table(("roots","recent")[task])
        # The first expression has a fixed ABI offset only in this pinned build.
        require(pe[t][1418:1421]==bytes.fromhex("49 ff cc"),"entry")
        out = lines(771,int(pe[s]==pe[t]),1418,len(pe[s]),len(pe[t]))
        out += wire(a,b)+wire(c,a)+wire(c,b)+interleave(a,b)
        call(pre,key,images["check"],lines(770,task),out)
        n,reachable,state,answer = compare(a,b)
        results[key] = dict(same_build=pe[s]==pe[t],different_steps=n,reachable_pairs=reachable,
                            state_witness=list(state),public_witness=list(answer),
                            source_policy_errors=compare(c,a)[0],image_policy_errors=compare(c,b)[0])
        if key in ("mirror","forget","short"):
            require(state and (not answer or answer==state),"trace plan")
            for side,rule in zip("ab",(s,t),strict=True):
                call(live,key+"-state-"+side,images[rule],lines(1,*state),interleave(*trace(rule,state)))
    for key,reason in dict(changed=3,hole=4,divzero=4,truncated=6,wrongrole=1).items():
        unit = units["roots"]
        target = pe["roots"]
        if key=="changed":
            unit,target = units["observer"],pe["observer"]
        if key in ("hole","divzero"):
            unit = shell.replace(b"?",b"(x+)" if key=="hole" else b"(y/0)")
        if key=="truncated":
            target = target[:1418+33]
        require(pre["states"][key]==digests(dict(shell=shell,program=unit,image=target)),"negative "+key)
        call(pre,key,images["check"],lines(770,2 if key=="wrongrole" else 0),lines(774,reason))
    for key in units:
        states = table(key)
        outputs = [v%4 if key=="observer" else view(v) for v in states]
        call(live,key,images[key],lines(0),interleave(states,outputs))
        if key=="observer":
            mismatch = [i for i,v in enumerate(states) if view(v)!=outputs[i]]
            results["adapter"]["wrong_observations"] = len(mismatch)
            results["adapter"]["first_observation_error"] = list(divmod(mismatch[0],8))
    return results


def score(signals):
    return sum(a!=b for a,b in combinations(signals,2))


@lru_cache(maxsize=1)
def opportunity():
    distinct = tuple({table(k):k for k in MODELS}.values())
    metrics = []
    best = -1
    for size in range(1,5):
        scores = {h:score([trace(k,h)[1] for k in distinct]) for h in product(range(8),repeat=size)}
        maximum = max(scores.values())
        metrics += [maximum,sum(s==maximum for s in scores.values()),sum(scores.values())]
        if maximum>best:
            chosen = next(h for h,s in scores.items() if s==maximum)
            best = maximum
    return chosen,tuple(metrics),scores[(0,1,2,3)]


def feedback(runs):
    r = runs["v03"]
    images = runs["b01"]["images"]
    actor = runs["b02"]["images"]["choose"]
    events,metrics,fixed = opportunity()
    choose = lines(782,len(events),*events,*metrics)
    for key,names in (("normal",MODELS),("reverse",reversed(MODELS))):
        data = {f"model/{i:03}":runs["v01"]["calls"][k]["stdout"].encode() for i,k in enumerate(names)}
        require(r["states"][key]==digests(data),"model inputs")
        call(r,key,actor,lines(780),choose)
    out = {}
    forecasts = {name:trace(name,events) for name in MODELS}

    def decision(alive,ask=None):
        count = len({table(k) for k in alive})
        header = [784] if ask is None else [783,ask]
        return lines(*header,count,*(int(k in alive) for k in MODELS))

    for name in (*MODELS,"observer"):
        states,answers = trace(name,events)
        call(r,name+"-live",images[name],lines(1,*events),interleave(states,answers))
        first = [k for k,(_,v) in forecasts.items() if v==answers]
        reps = {table(k):k for k in first}.values()
        gains = [score([forecasts[k][0][i] for k in reps]) for i in range(len(events))]
        ask = gains.index(max(gains)) if max(gains) else None
        msg = lines(781,1,*events,*answers)
        call(r,name,actor,msg,decision(first,ask))
        final = first
        if ask is not None:
            detail = lines(ask,states[ask])
            final = [k for k in first if forecasts[k][0][ask]==states[ask]]
            call(r,name+"-audit",actor,msg+detail,decision(final))
            if name=="roots":
                deny = lines(781,0,*events,*answers)
                call(r,"limited",actor,deny,decision(first))
                call(r,"unasked",actor,deny+detail,lines(785))
                call(r,"misbound",actor,msg+lines((ask+1)%4,states[ask]),lines(785))
        out[name] = dict(public=answers,initial=first,inspect=ask,remaining=final)
    return dict(events=list(events),unique_models=len({table(k) for k in MODELS}),
                fixed_score=fixed,maximums=list(metrics[::3]),ties=list(metrics[1::3]),
                score_sums=list(metrics[2::3]),outcomes=out)


def cold(raw, runs, archive, kit):
    r = runs["v04"]
    for name in ("equal","mirror","forget","short","adapter"):
        p = runs["v01"]
        c = p["calls"][name]
        kit.update({name+"/"+file:archive[h] for file,h in p["states"][name].items()})
        kit[name+"/query"] = c["stdin"].encode()
        call(r,name,r["images"]["check"],c["stdin"],c["stdout"])
    q = runs["v03"]
    kit.update({"lab/"+p:archive[h] for p,h in q["states"]["normal"].items()})
    for name,tag in dict(ask="normal",public="swap",audit="swap-audit",outside="observer").items():
        c = q["calls"][tag]
        kit["lab/"+name] = c["stdin"].encode()
        call(r,name,r["images"]["choose"],c["stdin"],c["stdout"])
    data = raw[HERE+"v04/"+KIT]
    require(sha(data)==r["zip"] and unpack_zip(data)==kit and digests(kit)==r["files"],"cold archive")


def evaluate(raw, runs):
    archive = unpack_zip(raw[HERE+"records.zip"])
    kit = build(raw,runs)
    pairs = review(raw,runs,archive)
    session = feedback(runs)
    cold(raw,runs,archive,kit)
    return dict(pairs=pairs,feedback=session,
                phases={n:cost(list(r["calls"].values())) for n,r in runs.items()})


def costs(runs):
    # PowerShell Measure-Object reports null for the empty working directories.
    require(runs["v02"]["scratch_bytes"] is None,"empty relay")
    return aggregate({**runs,"v02":dict(runs["v02"],scratch_bytes=0)})


def check(raw):
    idx = json.loads(raw[INDEX])
    meta = json.loads(raw["experiments/pairstep/contract.json"])
    runs = {n:json.loads(raw[HERE+n+"/result.json"]) for n in RUNS}
    require(idx["id"]==meta["id"]=="pairstep.win64@1" and idx["claims"]==CLAIMS
            and idx["platform"]=="Windows x64" and idx["failures"]=={},"scope")
    expected = {HERE+"records.zip",HERE+"v04/"+KIT,*(HERE+n+"/result.json" for n in RUNS)}
    current = runs["v04"]["inputs"]
    for f,h in current.items():
        path = ("experiments/pairstep/" if f.endswith((".ps1",".json")) else "pairstep/")+f
        expected.add(path)
        require(sha(raw[path])==h,"input "+f)
    require(set(idx["sha256"])==expected and all(sha(raw[p]).lower()==v for p,v in idx["sha256"].items()),"inventory")
    archive = unpack_zip(raw[HERE+"records.zip"])
    members = {h for r in runs.values() for d in r["states"].values() for h in d.values()}
    require(set(archive)==members|set(current.values()) and all(sha(v)==h for h,v in archive.items()),"records")
    before,later = runs["b01"]["images"],runs["b02"]["images"]
    require(set(before)=={"check","observer",*MODELS} and set(later)=={"choose"}
            and len(set(before.values())|set(later.values()))==9,"program identities")
    prior = 0
    for name,count,num,owner in zip(RUNS,(13,17,13,6,22,16),(0,17,0,0,2,0),
                                    (None,"b01","b01",None,"b02",None),strict=True):
        r = runs[name]
        images = before if name in RUNS[:3] else later
        if name=="v04":
            images = {"check":before["check"],**later}
        require(r["run"]==name and r["path"]=="" and r["os"].startswith("Microsoft Windows NT ")
                and r["ok"] is True and "failure" not in r and r["images"]==images and r.get("owner")==owner
                and r["priorCalls"]==prior and len(r["calls"])==count and len(r["states"])==num
                and r["wall_ms"]>0 and (name=="v02" or r["scratch_bytes"]>0),"run "+name)
        require(r["inputs"].items()<=current.items() and {"contract.json","rules.json"}<=r["inputs"].keys()
                and ("feedback.json" in r["inputs"])==(name in RUNS[3:]),"snapshot "+name)
        for key,c in r["calls"].items():
            require(c["exit"]==0 and not c["timeout"] and not c["stderr"] and 0<=c["wall_ms"]<=15000
                    and c["cpu_ms"]>=0 and sha(c["stdin"].encode())==c["stdin_sha"]
                    and sha(c["stdout"].encode())==c["stdout_sha"] and len(c["stdout"].encode())==c["size"],"stream "+key)
        prior += count
    caps = meta["limits"]
    u = costs(runs)
    require(idx["usage"]==u and prior==u["calls"]<=caps["calls"]==96
            and u["elapsed_ms"]<=caps["elapsed_ms"]==150000 and caps["timeout_ms"]==15000
            and u["scratch_snapshot_bytes"]<=48*2**20==caps["scratch_mib"]*2**20
            and sum(len(raw[k]) for k in expected)<6*2**20==caps["evidence_mib"]*2**20,"budget")
    require(idx["comparison"]==evaluate(raw,runs),"analysis")
