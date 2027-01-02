"""Reconstruct Duet from offered observations, independently of native traces."""
import json
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from pulse_audit import sha, line
from splice_audit import lines, costs, PARENT
from tally_audit import unpack_zip

HERE = "docs/evidence/duet/"
INDEX = HERE+"index.json"
DATA = "experiments/duet/"
PAIRS = list(combinations(range(3),2))
MODES = ("wait","first","last","nearest","partition","ordinal","pooled")
ROLES = ("client","worker")


def require(ok, reason):
    if not ok:
        raise ValueError("duet "+reason)


def key(x,f):
    if f==0:
        return ()
    if f==4:
        return tuple(x[a]<x[b] for a,b in PAIRS)
    a,b = PAIRS[f-1]
    return x[a]<x[b]


def best(memory):
    def loss(f):
        counts = defaultdict(Counter)
        for x,m,y in memory:
            counts[m,key(x,f)][y]+=1
        return sum(sum(c.values())-max(c.values()) for c in counts.values())
    return min(range(4),key=loss)


def decide(memory,x,allowed,need,mode,stage,f):
    if not allowed or not need or (not stage and mode==0):
        return 0

    def rank(m):
        obs = [(a,b) for a,j,b in memory if j==m]
        if stage:
            return -len(obs)
        if mode==1 or not obs:
            return 0
        if mode==2:
            return int(obs[-1][1]==need)
        if mode==3:
            closest = min(obs,key=lambda item:sum(abs(t-u) for t,u in zip(item[0],x)))
            return int(closest[1]==need)
        sample = [b for a,b in obs if key(x,f)==key(a,f)]
        return Fraction(sample.count(need),len(sample) or 1)
    return max(allowed,key=rank)


def infer(facts,c,goals):
    # Rebuild the two answers separately, without referring to the shared sum.
    def result(values):
        if len(values)>1:
            return 252
        return next(iter(values),251)
    p = set()
    q = set()
    dependencies = set()
    if 1 in facts and 2 in facts:
        a,b = facts[1][0],facts[2][0]
        p.add((a*a+2*a*b+b*b)%251)
        q.add((a+b+c)%251)
        dependencies.add(1)
    if 3 in facts:
        q.add(facts[3][0])
        dependencies.add(2)
    return (result(p) if goals&1 else 253, result(q) if goals&2 else 253,
            sum(dependencies) if goals&2 else 0)


def model(rows,mode):
    mem,book,bills,requests,replies = [],[],[],[],[]
    f = 0
    facts = {}
    for index,src in enumerate(rows,1):
        i,op,x,y,z,a,b,off,g,alt,mask = src[:11]
        require(i==index and len(src)==18,"frame")
        if op==0:
            facts = {k:(v,i,"given") for k,v in enumerate((a,b,alt),1) if v!=251}
            c,goals = off,g
        elif op==1:
            facts = {k:v for k,v in facts.items() if v[2]!="measured"}
        elif op in (2,4):
            facts[op-1] = (a,i,"given")
        else:
            facts.pop({3:3,5:1}[op],None)
        missing = [k for k in (1,2) if k not in facts]
        need = missing[0] if 251 in infer(facts,c,goals)[:2] else 0
        if i==19:
            f = best(mem) if mode==4 else 4 if mode==5 else 0
        choices = [m for m in range(1,4) if mask&(1<<(m-1))]
        m = decide(mem,(x,y,z),choices,need,mode,i<=18,f)
        requests.append(line(*src[:11],m))
        kind = src[10+m] if m else 0
        value = sum(src[12+2*kind:14+2*kind])%251 if kind else 251
        if m and i<=18:
            mem.append(((x,y,z),m,kind))
        if kind:
            old = facts.setdefault(kind,(value,i,"measured"))
            require(old[0]==value,"contradictory root")
        p,q,proof = infer(facts,c,goals)
        shared = (facts[1][0]+facts[2][0])%251 if not {1,2}-facts.keys() else 251
        origins = [facts.get(k,(None,0))[1] for k in (1,2,3)]
        reply = src[:11]+[m,kind,value]
        bills.append(reply)
        replies.append(line(i,kind,value))
        book.append(reply+[need,f,shared,p,q,*origins,proof,mode])
    return book,bills,requests,replies


def records(rows,start=0):
    return [f"{n:03}:"+bytes(row).hex().upper() for n,row in enumerate(rows,start)]


def wire(r,k,role,stdin,stdout):
    call = r["calls"][k]
    require((call["image"],call["stdin"],call["stdout"])==(r["images"][role],stdin,stdout),"wire "+k)


def verify_case(r,rows,mode,name,cuts=(48,)):
    book,bills,requests,replies = model(rows,mode)
    first = 0
    for end in cuts:
        tag = name+"-"+str(end)
        incoming = line(mode)+"".join(line(*row[:11]) for row in rows[first:end])
        handoff = "".join(requests[first:end])+line(100+end)
        wire(r,tag+"-client","client",incoming,handoff)
        wire(r,tag+"-worker","worker",handoff,"".join(replies[first:end])+line(end,7))
        expected = dict(source=records(rows),bill=records(bills[:end])+records([[i+1] for i in range(end)],48),
                        book=records(book[:end]))
        require(r["states"][tag]==expected,"replay "+tag)
        first = end
    return book


def score(book):
    def tally(rows):
        ready = sum(v<251 for r in rows for v in r[17:19])
        paid = sum(r[11]!=0 for r in rows)
        return dict(ready=ready,paid=paid,net=2*ready-paid)
    return dict(calibration=tally(book[:18]),strict=tally(book[18:30]),ties=tally(book[30:42]),
                transfer=tally(book[18:42]),partition=book[18][15])


def retrospective(book):
    """Post hoc witnesses, never supplied to the controller.
    Given a binary split and arbitrary deterministic outputs per instrument,
    four distinct (side, required kind) and six (side, instrument) cells
    are necessary. Show matching witnesses which also eliminate other splits.
    """
    from itertools import product
    f = book[18][15]
    samples = book[:18]
    require(f in (1,2,3),"split")
    def witness(full):
        groups = defaultdict(list)
        for row in samples:
            if full or row[12]:
                groups[key(row[2:5],f),row[11] if full else row[12]].append(row)
        require(len(groups)==(6 if full else 4),"coverage")
        for subset in product(*groups.values()):
            feasible = []
            for split in range(4):
                table = defaultdict(set)
                for r in subset:
                    table[key(r[2:5],split),r[11]].add(r[12])
                if all(len(c)==1 for c in table.values()):
                    feasible.append(split)
            if feasible==[f]:
                return [r[0] for r in subset]
        raise ValueError("duet witness")
    # Equality goes to either side without changing a single training consequence.
    a,b = PAIRS[f-1]
    table = {(key(r[2:5],f),r[11]):r[12] for r in samples}
    def response(r):
        return table[r[a+2]<=r[b+2],r[11]]
    require(all(response(r)==r[12] for r in samples),"twin calibration")
    changed = [r[0] for r in book[18:42] if response(r)!=r[14]]
    return dict(action_witness=witness(False),map_witness=witness(True),weak_twin_misses=changed)


def evaluate(runs,worlds):
    smoke = verify_case(runs["v01"],worlds["limits"],4,"smoke",(18,43,48))
    require([row[11] for row in smoke[42:]]==[0,0,0,2,3,0],"permissions")
    public = runs["v02"]
    comparison = {}
    witnesses = {}
    names = [f"w{i}" for i in range(6)]
    require(len({tuple(tuple(r[:11]) for r in worlds[w]) for w in names})==1,"public key")
    for m,label in enumerate(MODES):
        laws = {}
        for w in names:
            book = verify_case(public,worlds[w],m,w+"-"+str(m))
            laws[w] = score(book)
            if m==4:
                witnesses[w] = retrospective(book)
        calls = [v for k,v in public["calls"].items() if f"-{m}-48-" in k]
        totals = {stage:{k:sum(case[stage][k] for case in laws.values()) for k in ("paid","ready","net")}
                  for stage in ("calibration","strict","ties","transfer")}
        comparison[label] = dict(laws=laws,totals=totals,cpu_ms=sum(c["cpu_ms"] for c in calls),
                                 process_ms=sum(c["wall_ms"] for c in calls))
    controls = runs["v03"]
    a = verify_case(controls,worlds["w0"],4,"split",(18,43,48))
    b = verify_case(controls,worlds["blank"],4,"blank")
    c = verify_case(controls,worlds["changed"],4,"change")
    require(a[:18]==c[:18] and all(x[11]==y[11] for x,y in zip(a[18:42],c[18:42])),"fixed test rule")
    require(public["states"]["w0-4-48"]==controls["states"]["split-48"],"resume")
    wire(controls,"wrong","client",line(3),line(0,8))
    deny = worlds["limits"][42]
    wire(controls,"denied","worker",line(*deny[:11],1),line(0,8))
    require(controls["states"]["denied"]==dict(source=records([deny],42),book=[],bill=[]),"denial")
    return dict(public=comparison,diagnostic=dict(no_calibration=score(b),reversed=score(c),
                provenance=[row[16:23] for row in a[42:]],post_hoc=witnesses))


RUNS = ("b01","b02","v01","v02","v03","v04")
KIT = HERE+"v04/CCL-Duet-1.zip"
CLAIMS = dict(shared_calculation=True,experience_dependent_choice=True,conditional_transfer=True,
              beyond_ordinal_lookup=False,autonomous_representation=False,online_adaptation=False,
              authenticated=False,real_effects=False,independent_person=False)


def build(raw,runs):
    seed = unpack_zip(raw[PARENT+"CCL-Pulse-1.zip"])
    ref = json.loads(raw[PARENT+"result.json"])
    cold = runs["v04"]
    previous = unpack_zip(raw[HERE+"b01/inputs.zip"])
    require({p:sha(data) for p,data in previous.items()}==runs["b01"]["inputs"]
            and previous["worker.cclng"].replace(b"deliver(d:",b"deliver(mut d:")==raw["duet/worker.cclng"],
            "failed source")
    expected = {p:seed[p] for p in ("station.exe","source","prep/a","prep/plan")}
    expected["使用说明.txt"] = raw["duet/使用说明.txt"]
    for tag in ("b01","b02","v04"):
        run = runs[tag]
        def check_call(k,image,inp="",out=""):
            c = run["calls"][k]
            require((c["image"],c["stdin"],c["stdout"])==(image,inp,out),"build "+k)
        for flag,k in enumerate(("verify","build")):
            check_call(k,sha(seed["station.exe"]),lines(flag),lines(3,2,*range(4,13)))
        check_call("prep",ref["station"]["ccl.exe"])
        for role in ROLES:
            src = [raw[p+".cclng"] for p in ("pulse/events","pivot/program","pivot/loop")]
            if role=="client":
                src.append(raw["duet/learn.cclng"])
            src.extend([previous[role+".cclng"] if tag=="b01" else raw["duet/"+role+".cclng"],
                        raw["duet/end.cclng"]])
            plan = raw["duet/"+role+".plan"]
            grants = b"r bill 96\nw book 48\n" if role=="client" else b"r source 48\nw bill 96\n"
            require(plan.endswith(grants) and len(plan.splitlines())==len(src)+3,"grants")
            ids = range(28,28+len(src))
            outputs = lines(*map(len,src),len(plan))
            check_call(role+"-make",ref["loader"],lines(1,*ids),outputs)
            if tag!="v04":
                check_call(role+"-check",ref["loader"],lines(0,*ids),outputs)
            check_call(role+"-build",ref["station"]["ccl.exe"])
            if tag=="v04":
                expected[role+"/recipe"] = plan
                expected[role+"/make.ints"] = lines(1,*ids).encode()
                expected.update({role+f"/add/{i:03}":data for i,data in enumerate(src)})
    sample = runs["v02"]["states"]["w0-4-48"]
    disk = {folder+"/"+s[:3]:bytes.fromhex(s[4:]) for folder,files in sample.items() for s in files}
    expected.update({"demo/"+k:v for k,v in disk.items() if k.startswith("source/")})
    calls = runs["v02"]["calls"]
    expected["events"] = calls["w0-4-48-client"]["stdin"].encode()
    require(sha(raw[KIT])==cold["zip"]=="527156E64AC34F34A479BA0FE79C29F9210EE62452875BA6C4C9E5451D3C8FD3"
            and unpack_zip(raw[KIT])==expected and cold["files"]=={p:sha(v) for p,v in expected.items()}
            and cold["rebuilt"]==cold["images"] and cold["states"]["shell"]=={p:sha(v) for p,v in disk.items()},
            "cold reproduction")
    pipe = cold["pipe"]
    require(pipe["command"]==r"..\client\linked.exe < ..\events | ..\worker\linked.exe"
            and pipe["native"]==2 and pipe["exit"]==0 and not pipe["stderr"] and not pipe["timeout"]
            and 0<=pipe["wall_ms"]<=15000 and pipe["stdout"]==calls["w0-4-48-worker"]["stdout"],"pipe")


def usage(runs):
    u = costs(runs)
    u["metered_calls"] = u["calls"]
    u["calls"] += runs["v04"]["pipe"]["native"]
    u["cmd_pair_ms"] = runs["v04"]["pipe"]["wall_ms"]
    return u


def check(raw):
    idx = json.loads(raw[INDEX])
    contract = json.loads(raw[DATA+"contract.json"])
    runs = {n:json.loads(raw[HERE+n+"/result.json"]) for n in RUNS}
    require(idx["id"]==contract["id"]=="duet.win64@1" and idx["claims"]==CLAIMS
            and idx["platform"]=="Windows x64" and idx["failures"]=={"b01":"worker-build exit 2"},"identity")
    paths = {HERE+"b01/inputs.zip",KIT,*(HERE+n+"/result.json" for n in RUNS)}
    inputs = runs["v04"]["inputs"]
    for f,h in inputs.items():
        p = (DATA if f.endswith((".ps1",".py",".json")) else "duet/")+f
        paths.add(p)
        require(sha(raw[p])==h,"input "+p)
    require(inputs["contract.json"]=="0DD04A56B20D0EE53E9FB6A79122F3048A6503C19D8F35ED7C8596A2BFF2EF5F"
            and inputs["inputs.json"]=="FF04FE50174B10AED92D261764C16EEB0B8748236CFECC36E379BF6E4C7B5046","contract")
    require({p:sha(raw[p]).lower() for p in paths}==idx["sha256"],"inventory")
    current = {p:h for p,h in inputs.items() if p not in ("使用说明.txt","kit.ps1")}
    images = runs["b02"]["images"]
    require(set(images)==set(ROLES) and len(set(images.values()))==2,"programs")
    prior = 0
    for n,kind,num,frames in zip(RUNS,("build","build","test","public","controls","kit"),
                                 (9,9,6,84,12,7),(0,0,3,42,6,1),strict=True):
        r = runs[n]
        expected = dict(inputs if n=="v04" else current)
        if n=="b01":
            expected["worker.cclng"] = r["inputs"]["worker.cclng"]
        require(r["run"]==n and r["kind"]==kind and r["inputs"]==expected and r["path"]==""
                and r["os"].startswith("Microsoft Windows NT ") and r["prior"]==prior
                and r["ok"] is (n!="b01") and r.get("failure")==idx["failures"].get(n)
                and r["images"]==({"client":images["client"]} if n=="b01" else images)
                and (kind=="build" or r["owner"]=="b02") and r["wall_ms"]>0 and r["scratch_bytes"]>0
                and len(r["calls"])==num and len(r["states"])==frames,"batch "+n)
        for k,c in r["calls"].items():
            code = 2 if n=="b01" and k=="worker-build" else 0
            require(c["exit"]==code and not c["timeout"] and not c["stderr"] and 0<=c["wall_ms"]<=15000
                    and c["cpu_ms"]>=0 and sha(c["stdin"].encode())==c["stdin_sha"]
                    and sha(c["stdout"].encode())==c["stdout_sha"] and len(c["stdout"].encode())==c["size"],
                    "stream "+k)
        prior+=num
    u = usage(runs)
    caps = contract["limits"]
    require(idx["usage"]==u and u["metered_calls"]==prior and u["calls"]<=caps["calls"]==160
            and u["elapsed_ms"]<=caps["elapsed_ms"]==240000 and caps["timeout_ms"]==15000
            and u["scratch_snapshot_bytes"]<=64*2**20==caps["scratch_mib"]*2**20
            and sum(len(raw[k]) for k in paths|{INDEX})<8*2**20==caps["evidence_mib"]*2**20,"budget")
    build(raw,runs)
    worlds = json.loads(raw[DATA+"inputs.json"])["worlds"]
    analysis = evaluate(runs,worlds)
    require(analysis==idx["comparison"],"analysis")
