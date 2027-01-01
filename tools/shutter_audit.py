"""Shutter 1. Check the actual four process boundaries against the original tapes."""
import json

from pulse_audit import sha, digests
from tally_audit import unpack_zip
from splice_audit import PARENT, costs, lines
from pairstep_audit import HERE as PAIR, KIT as PREVIOUS, MODELS, view, table, trace

HERE = "docs/evidence/shutter/"
INDEX = HERE+"index.json"
KIT = "CCL-Shutter-1.zip"
RUNS = ("b01","v01","v02","v03")
CLAIMS = dict(replay=True, ccl_disclosure=True, authenticated=False, isolation_by_os=False,
              live_execution_of_subjects=False, learned=False)


def require(ok, why):
    if not ok:
        raise ValueError("shutter "+why)


def call(run,key,image,request="",answer=""):
    c = run["calls"][key]
    require((c["image"],c["stdin"],c["stdout"])==(image,request,answer),"wire "+key)


def build(raw, runs, peer):
    old = json.loads(raw[PARENT+"result.json"])
    seed = unpack_zip(raw[PARENT+"CCL-Pulse-1.zip"])
    cc = old["station"]["ccl.exe"]
    kit = {p:seed[p] for p in ("source","station.exe","prep/a","prep/plan")}
    kit["使用说明.txt"] = raw["shutter/使用说明.txt"]
    parts = [peer["choose/add/000"],peer["choose/add/001"],raw["shutter/guard.cclng"]]
    plan = raw["shutter/guard.plan"]
    require(plan==b"2 3\n:- policy\n:- score\n:- -\nr model 6\nr permit 0\nr tape 0\n"
            and peer["choose/recipe"]==b"2 2\n:- policy\n:- -\nr model 6\n","grants")
    for name in ("b01","v03"):
        r = runs[name]
        for flag,tag in enumerate(("verify","build")):
            call(r,tag,sha(seed["station.exe"]),lines(flag),lines(3,2,*range(4,13)))
        call(r,"prep",cc)
        for role,n,recipe in (("guard",3,plan),("choose",2,peer["choose/recipe"])):
            ids = range(28,28+n)
            kit[role+"/recipe"] = recipe
            kit[role+"/make.ints"] = lines(1,*ids).encode()
            for i,part in enumerate(parts[:n]):
                kit[f"{role}/add/{i:03}"] = part
            out = lines(*map(len,parts[:n]),len(recipe))
            call(r,role+"-make",old["loader"],lines(1,*ids),out)
            if name=="b01":
                call(r,role+"-check",old["loader"],lines(0,*ids),out)
            call(r,role+"-build",cc)
    return kit


def fixture(prior, models, name):
    key = "roots" if name in ("mixed","joint","limited") else name
    event = prior[key+"-live"]
    permit = bytes([79,1,41,7])
    seq = event["stdin"].encode()
    tape = event["stdout"].encode()
    if name in ("mixed","joint"):
        other = prior["swap-live"]["stdout"].encode()
        tape = other[:1]+tape[1:] if name=="mixed" else other
    return dict(models,permit=permit+bytes([name!="limited"])+seq,tape=permit+seq+tape)


def transcript(d):
    allow = d["permit"][4]
    head,*events = map(int,d["permit"][5:].split())
    require(head==1 and len(events)==4,"history")
    values = list(map(int,d["tape"][14:].split()))
    states,answers = values[::2],values[1::2]
    if list(map(view,states))!=answers:
        return [lines(799,4),lines(785)]*2
    candidates = {k:trace(k,events)[0] for k in MODELS if trace(k,events)[1]==answers}

    def decision(names):
        return lines(784,len({table(k) for k in names}),*(int(k in names) for k in MODELS))

    public = lines(781,allow,*events,*answers)
    stop = decision(candidates)
    if not allow or len({table(k) for k in candidates})<=1:
        return [public,stop]*2
    # Every observed value must identify a single distinct transition function.
    for j in range(len(events)):
        groups = {}
        for k,path in candidates.items():
            groups.setdefault(path[j],set()).add(table(k))
        if all(len(bucket)==1 for bucket in groups.values()):
            more = lines(783,j)+stop.split("\n",1)[1]
            keep = [k for k,path in candidates.items() if path[j]==states[j]]
            return [public,more,public+lines(j,states[j]),decision(keep)]
    raise ValueError("shutter no single distinguishing position")


def chain(r,name,d):
    require(digests(d)==r["states"][name],"frame "+name)
    steps = transcript(d)
    msg = lines(790)
    for i,answer in enumerate(steps):
        call(r,f"{name}-{i}",r["images"][("guard","choose")[i%2]],msg,answer)
        msg = answer
    return steps


def challenges(r, prior, models):
    reasons = dict(epoch=2,slot=2,events=2,short=1,trailing=3,revoked=6,index=6,count=5,seat=5,extra=5)
    for key,reason in reasons.items():
        d = fixture(prior,models,"limited" if key=="revoked" else "roots")
        tape = bytearray(d["tape"])
        q = list(map(int,prior["roots"]["stdout"].split()))
        if key=="epoch":
            tape[2] -= 1
        if key=="slot":
            tape[3] -= 1
        if key=="events":
            tape[6] = ord("2")
        if key=="short":
            tape.pop()
        if key=="trailing":
            tape.append(10)
        if key=="index":
            q[1] = 1
        if key=="count":
            q[2] = 1
        if key=="seat":
            q[5] = 0
        if key=="extra":
            q.append(0)
        d["tape"] = bytes(tape)
        require(digests(d)==r["states"][key],"intervention "+key)
        call(r,key,r["images"]["guard"],lines(*q),lines(799,reason))
    return reasons


def evaluate(raw, runs):
    peer = unpack_zip(raw[PAIR+"v04/"+PREVIOUS])
    old = json.loads(raw[PAIR+"v03/result.json"])
    prior = old["calls"]
    kit = build(raw,runs,peer)
    models = {p[4:]:v for p,v in peer.items() if p.startswith("lab/model/")}
    require(digests(models)==old["states"]["normal"] and runs["b01"]["images"]["choose"]==old["images"]["choose"],
            "original models and chooser")
    replay,cold = runs["v01"],runs["v03"]
    released = []
    outcomes = {}
    for name in (*MODELS,"observer","limited","mixed","joint"):
        d = fixture(prior,models,name)
        steps = chain(replay,name,d)
        if steps[1].startswith("783\n"):
            released.append(name)
        if name in MODELS:
            original = prior.get(name+"-audit",prior[name])
            require(steps[3]==original["stdout"],"baseline "+name)
        outcomes[name] = list(map(int,steps[3].split()))
        if name in ("roots","limited"):
            d["begin"] = lines(790).encode()
            kit.update({name+"/"+p:v for p,v in d.items()})
            require(chain(cold,name,d)==steps,"replay")
    require(outcomes["joint"]==outcomes["mixed"]==outcomes["swap"]!=outcomes["roots"],"false acceptance")
    blob = raw[HERE+"v03/"+KIT]
    require(sha(blob)==cold["zip"] and unpack_zip(blob)==kit and digests(kit)==cold["files"],"archive")
    return dict(released=released,outcomes=outcomes,refusals=challenges(runs["v02"],prior,models),
                original_subjects=7,new_subject_calls=0,
                wire_bytes=sum(c["size"] for c in replay["calls"].values()))


def check(raw):
    idx = json.loads(raw[INDEX])
    meta = json.loads(raw["experiments/shutter/contract.json"])
    runs = {n:json.loads(raw[HERE+n+"/result.json"]) for n in RUNS}
    require(idx["id"]==meta["id"]=="shutter.win64@1" and idx["claims"]==CLAIMS
            and idx["platform"]=="Windows x64" and idx["failures"]=={},"claims")
    expected = {HERE+"records.zip",HERE+"v03/"+KIT,*(HERE+n+"/result.json" for n in RUNS)}
    current = runs["v03"]["inputs"]
    for f,h in current.items():
        path = ("experiments/shutter/" if f.endswith((".ps1",".json")) else "shutter/")+f
        expected.add(path)
        require(sha(raw[path])==h,"input "+f)
    require(set(idx["sha256"])==expected and all(sha(raw[p]).lower()==v for p,v in idx["sha256"].items()),"inventory")
    archive = unpack_zip(raw[HERE+"records.zip"])
    members = {h for r in runs.values() for d in r["states"].values() for h in d.values()}
    require(set(archive)==members|set(current.values()) and all(sha(v)==h for h,v in archive.items()),"records")
    prior = 0
    actors = runs["b01"]["images"]
    require(set(actors)=={"guard","choose"} and len(set(actors.values()))==2,"actors")
    for name,num,frames in zip(RUNS,(9,40,10,15),(0,10,10,2),strict=True):
        r = runs[name]
        require(r["run"]==name and r["path"]=="" and r["os"].startswith("Microsoft Windows NT ")
                and r["ok"] is True and "failure" not in r and r["images"]==actors and r["priorCalls"]==prior
                and len(r["calls"])==num and len(r["states"])==frames and r["scratch_bytes"]>0
                and r["wall_ms"]>0 and "contract.json" in r["inputs"] and r["inputs"].items()<=current.items(),"batch "+name)
        for key,c in r["calls"].items():
            require(c["exit"]==0 and not c["timeout"] and not c["stderr"] and 0<=c["wall_ms"]<=15000
                    and c["cpu_ms"]>=0 and sha(c["stdin"].encode())==c["stdin_sha"]
                    and sha(c["stdout"].encode())==c["stdout_sha"] and len(c["stdout"].encode())==c["size"],"stream "+key)
        prior += num
    caps = meta["limits"]
    u = costs(runs)
    require(idx["usage"]==u and prior==u["calls"]<=caps["calls"]==80
            and u["elapsed_ms"]<=caps["elapsed_ms"]==120000 and caps["timeout_ms"]==15000
            and u["scratch_snapshot_bytes"]<=32*2**20==caps["scratch_mib"]*2**20
            and sum(len(raw[k]) for k in expected)<4*2**20==caps["evidence_mib"]*2**20,"budget")
    require(idx["comparison"]==evaluate(raw,runs),"analysis")
