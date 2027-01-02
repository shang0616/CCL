"""Fetch 1: owner-side Python reconstruction without running or reading the actors' decisions."""
import io
import json
from zipfile import ZipFile

from pulse_audit import line, sha, digests
from tally_audit import unpack_zip
from splice_audit import PARENT, lines, costs
from batchlink_audit import cost
from pivot_audit import solve

HERE = "docs/evidence/fetch/"
INDEX = HERE+"index.json"
KIT = "CCL-Fetch-1.zip"
ROLES = ("client","worker","review")


def require(ok, what):
    if not ok:
        raise ValueError("fetch "+what)


def request(t, start=1, end=32):
    return "".join(line(t["program"][0],i,*x) for i,x in enumerate(t["events"],1) if start<=i<=end)


def prepare(t, mode):
    g = t["program"]
    e = g[0]
    d = {"program":line(*g).encode(),"permit":line(e,g[3],t["last"]).encode(),
         "policy":line(e,mode,t["cap"],t["mask"]).encode()}
    d.update({f"source/{s[0]:03}":line(e,*s).encode() for s in t["sources"]})
    return d


def calculate(t, root, version):
    (record,) = [s for s in t["sources"] if s[0]==root]
    _,lo,hi,op,x,y,z = record
    if not lo<=version<=hi:
        return 251
    if op==3:
        return max(x,y,z)-min(x,y,z)
    return (x+y+z if op==1 else x*version**2+y*version+z)%251


def model(t, mode, stop=None):
    """Compare actual explanation identities before and after new information.
    A proof is a set of (input, revision) pairs and a subscription revision.
    Construct what should have been bought without consulting native tickets.
    """
    g = t["program"]
    d = prepare(t,mode)
    d["book/000"] = bytes([*g,t["last"],mode,t["cap"],t["mask"]])
    roots = [(0,None)]*g[1]
    last_outcome = {}
    misses = set()
    pending = prior = None
    subscribed = 0
    paid = ready = 0
    answers,issued,outcomes = [],[],[]
    for i,(op,j,v,x) in enumerate(t["events"][:stop],1):
        if op==3:
            subscribed = v if x else 0
        if op in (1,2):
            roots[j] = (v,x if op==1 else None)
        active = bool(subscribed and i<=t["last"])
        key = (subscribed,solve(g,roots)[1]) if active else None
        old_root = None
        lived = 0
        if prior is not None:
            old_key,old_root = prior
            lived = 2 if key==old_key else 1
            last_outcome[old_root] = lived
        disposition = 0
        if pending is not None:
            root,revision,value = pending
            if lived==1:
                disposition = 2
            elif value==251:
                misses.add((root,revision))
                disposition = 3
            else:
                roots[root] = revision,value
                disposition = 1
            outcomes.append([i,disposition])
        prior = pending = None
        value,proof,_ = solve(g,roots)
        state = 3 if i>t["last"] else 0 if not subscribed else 1 if value is None else 2
        shown = value if state==2 else 251
        ready += state==2
        used = sum(1<<k for k,_ in proof) if active else 0
        eligible = sorted(k for k,rev in proof if roots[k][1] is None
                          and t["mask"]&(1<<k) and (k,rev) not in misses)
        ticket = floor = gap = memory = 0
        if state==1 and i<t["last"] and eligible and paid<t["cap"]:
            root = eligible[0]
            gap = root+1
            memory = last_outcome.get(root,0)
            prior = (subscribed,proof),root
            waited = lived==2 and old_root==root
            if (False,True,waited,waited or memory!=1)[mode]:
                ticket = gap
                floor = roots[root][0]
                paid += 1
                pending = root,floor,calculate(t,root,floor)
                issued.append([i,root,floor])
        row = bytes([g[0],i,op,j,v,x,state,shown,used,disposition,ticket,floor,paid,gap,lived,memory])
        d[f"book/{i:03}"] = row
        if ticket:
            d[f"bill/{i-1:03}"] = row+bytes([pending[-1]])
        answers.append(line(i,state,shown))
    return d,answers,dict(ready=ready,paid=paid,net=3*ready-2*paid,issued=issued,outcomes=outcomes)


RUNS = ("b01","v01","v02","b02","v03","v04","v05")
FAIL = {"v02":"stop-retry client"}
CLAIMS = dict(native_choice=True, conditional_requests=True, separate_source_grants=True,
              one_step_memory=True, general_learning=False, better_strategy=False,
              independent_compiler=False, authenticated=False, authorized_external_effects=False)


def call(r, key, image, inp="", out=""):
    c = r["calls"][key]
    require((c["image"],c["stdin"],c["stdout"])==(image,inp,out),"wire "+key)


def build(raw, runs, versions):
    seed = unpack_zip(raw[PARENT+"CCL-Pulse-1.zip"])
    ref = json.loads(raw[PARENT+"result.json"])
    kit = {p:seed[p] for p in ("station.exe","source","prep/a","prep/plan")}
    kit["使用说明.txt"] = raw["fetch/使用说明.txt"]
    for name in ("b01","b02","v05"):
        r = runs[name]
        for flag,tag in enumerate(("verify","build")):
            call(r,tag,sha(seed["station.exe"]),lines(flag),lines(3,2,*range(4,13)))
        call(r,"prep",ref["station"]["ccl.exe"])
        for role in ROLES:
            plan = versions[r["inputs"][role+".plan"]]
            head = "3 8\n:- error\n:- -\n:- -\n:- commit\n:- countrows\n:- -\n:- -\n:- -\nr program 0\nr permit 0\nr policy 0\n"
            capacity = 32 if name=="b01" else 64
            rights = {"client":f"r bill {capacity}\nw book 33\n",
                      "worker":f"r source 8\nr book 33\nw bill {capacity}\n",
                      "review":f"r source 8\nr book 33\nr bill {capacity}\n"}
            require(plan==(head+rights[role]).encode(),"grants")
            parts = [raw["pulse/events.cclng"],versions[r["inputs"][role+".cclng"]],
                     raw["pivot/program.cclng"],raw["pivot/dispatch.cclng"],raw["pivot/loop.cclng"]]
            parts.extend(versions[r["inputs"][p+".cclng"]] for p in ("choice","delivery","main"))
            answer = lines(*map(len,parts),len(plan))
            call(r,role+"-make",ref["loader"],lines(1,*range(28,36)),answer)
            if name!="v05":
                call(r,role+"-check",ref["loader"],lines(0,*range(28,36)),answer)
            else:
                kit[role+"/recipe"] = plan
                kit[role+"/make.ints"] = lines(1,*range(28,36)).encode()
                for i,src in enumerate(parts):
                    kit[f"{role}/add/{i:03}"] = src
            call(r,role+"-build",ref["station"]["ccl.exe"])
    return kit


def frame(r, key, d):
    require(digests(d)==r["states"][key],"record "+key)


def marked(d):
    return {**d,**{f"bill/{int(p[5:])+32:03}":bytes([v[1]]) for p,v in d.items() if p.startswith("bill/")}}


def pair(r, key, t, mode, first=1, end=None, retry=False, orphan=False, stopped=False):
    d,answers,stats = model(t,mode,end)
    n = len(answers)
    inp = request(t,first-int(retry)) if stopped else request(t,first-int(retry),n)
    notifications = ([42] if orphan else [])+list(range(first,n+1))
    msg = lines(*notifications) if stopped else lines(*notifications,n+100)
    reply = "".join(answers[first-1:])+(line(0,8) if stopped else line(n,7))
    call(r,key+"-client",r["images"]["client"],inp,msg)
    call(r,key+"-worker",r["images"]["worker"],msg,reply)
    if r["owner"]=="b02":
        d = marked(d)
    frame(r,key,d)
    return d,stats


def review(r, key, d, text, ok=True):
    bills = sum(p.startswith("bill/") and int(p[5:])<32 for p in d)
    n = sum(p.startswith("book/") for p in d)-1
    call(r,key,r["images"]["review"],text,line(n,9,bills) if ok else line(0,8))
    frame(r,key,d)


def compare(r, tasks):
    groups = {}
    for mode in range(4):
        cases = {}
        charges = []
        for name,t in tasks.items():
            tag = f"{name}-{mode}"
            d,cases[name] = pair(r,tag,t,mode)
            review(r,tag+"-review",d,request(t))
            charges.extend(r["calls"][tag+"-"+k] for k in ("client","worker"))
        totals = {k:sum(v[k] for v in cases.values()) for k in ("ready","paid","net")}
        totals["dispositions"] = [sum(kind==x for v in cases.values() for _,kind in v["outcomes"])
                                  for x in (1,2,3)]
        groups[str(mode)] = dict(cases=cases,totals=totals,execution=cost(charges))
    return groups


def restarts(r,tasks):
    failed = not r["ok"]
    for name,mode,cut in (("early",3,4),("late",3,4),("branch",1,7),("stop",1,3)):
        t = tasks[name]
        pair(r,name+"-start",t,mode,end=cut)
        if name=="stop" and failed:
            pair(r,"stop-retry",t,mode,first=4,end=5,retry=True,stopped=True)
            return
        d,_ = pair(r,name+"-retry",t,mode,first=cut+1,retry=True)
        review(r,name+"-check",d,request(t))
    t = tasks["branch"]
    d = model(t,1,2)[0]
    del d["bill/001"]
    call(r,"orphan",r["images"]["client"],request(t,1,2),lines(1,2,102))
    frame(r,"orphan",d)
    review(r,"unfilled",d,request(t,1,2),False)
    complete,_ = pair(r,"resume",t,1,first=3,retry=True,orphan=True)
    review(r,"filled",complete,request(t))


def challenges(r,tasks):
    def change(d,path,offset,value):
        row = bytearray(d[path])
        require(row[offset]!=value,"ineffective mutation")
        row[offset] = value
        return {**d,path:bytes(row)}

    base = marked(model(tasks["branch"],1)[0])
    stop = marked(model(tasks["stop"],1)[0])
    start = marked(model(tasks["branch"],1,7)[0])
    early = marked(model(tasks["early"],3)[0])
    edits = dict(same=change(early,"book/003",9,1),budget=change(base,"book/004",12,0),
                 shift=change(base,"bill/006",1,6),future=change(base,"bill/001",16,0),
                 stale=change(base,"book/008",9,1),cancel=change(stop,"book/004",9,1),
                 late=change(stop,"book/010",6,2),
                 source={**base,"source/001":line(81,1,0,0,1,2,3,3).encode()},
                 aligned={**base,"source/001":line(81,1,0,0,1,3,2,2).encode()},
                 hole={k:v for k,v in base.items() if k!="book/006"},
                 trailing={**base,"bill/031":base["bill/001"]},absent=base,
                 marker={k:v for k,v in start.items() if k!="bill/038"},
                 unknown=change(base,"book/011",9,1))
    for k,d in edits.items():
        t = tasks[{"same":"early","cancel":"stop","late":"stop"}.get(k,"branch")]
        inp = "" if k=="absent" else request(t,1,7 if k=="marker" else 32)
        review(r,k,d,inp,k=="aligned")
    call(r,"incomplete",r["images"]["client"],"",line(0,8))
    return dict(rejected=sorted(set(edits)-{"aligned"}),accepted=["aligned"])


def cold(raw,r,kit,t):
    wire = request(t)
    kit["events"] = wire.encode()
    kit.update({"demo/"+k:v for k,v in prepare(t,1).items()})
    blob = raw[HERE+"v05/"+KIT]
    with ZipFile(io.BytesIO(blob)) as z:
        require({"bin/","demo/book/","demo/bill/"}<=set(z.namelist()),"directories")
    require(sha(blob)==r["zip"] and r["files"]==digests(kit) and unpack_zip(blob)==kit
            and r["rebuilt"]==r["images"],"kit")
    d,_ = pair(r,"cold",t,1)
    p = r["pipe"]
    require(p["command"]==r"..\client\linked.exe < ..\events | ..\worker\linked.exe" and p["native"]==2
            and p["exit"]==0 and not p["timeout"] and not p["stderr"] and 0<=p["wall_ms"]<=15000
            and p["stdout"]==r["calls"]["cold-worker"]["stdout"],"cmd")
    frame(r,"shell",d)
    for key in ("shellcheck","checked"):
        review(r,key,d,wire)


def evaluate(raw,runs):
    versions = unpack_zip(raw[HERE+"records.zip"])
    kit = build(raw,runs,versions)
    tasks = json.loads(raw["experiments/fetch/tasks.json"])
    groups = compare(runs["v01"],tasks)
    for name in ("v02","v03"):
        restarts(runs[name],tasks)
    probe = challenges(runs["v04"],tasks)
    cold(raw,runs["v05"],kit,tasks["branch"])
    # Paired prefix: same graph, same floor, same outstanding credit, same natural values.
    histories = []
    for name in ("early","late"):
        d,_,_ = model(tasks[name],3)
        histories.append(list(d["book/005"]))
    a,b = histories
    require(a[:10]==b[:10] and a[10]==0 and b[10]==1 and a[15]==1 and b[15]==2,"matched histories")
    return dict(public=groups,retained_input=probe,matched_tick5=histories,
                active_ticks=sum(sum(i<=t["last"] and watch for i,watch in enumerate(watches(t),1))
                                 for t in tasks.values()))


def watches(t):
    on = False
    for op,_,_,x in t["events"]:
        if op==3:
            on = bool(x)
        yield on


def usage(runs):
    u = costs(runs)
    p = runs["v05"]["pipe"]
    u["cmd_pair_ms"] = p["wall_ms"]
    u["metered_calls"] = u.pop("calls")
    u["calls"] = u["metered_calls"]+p["native"]
    return u


def check(raw):
    idx = json.loads(raw[INDEX])
    meta = json.loads(raw["experiments/fetch/contract.json"])
    runs = {n:json.loads(raw[HERE+n+"/result.json"]) for n in RUNS}
    require(idx["id"]==meta["id"]=="fetch.win64@1" and idx["claims"]==CLAIMS
            and idx["platform"]=="Windows x64" and idx["failures"]==FAIL,"claims")
    expected = {HERE+"records.zip",HERE+"v05/"+KIT,*(HERE+n+"/result.json" for n in RUNS)}
    current = runs["v05"]["inputs"]
    for f,h in current.items():
        path = ("experiments/fetch/" if f.endswith((".ps1",".json")) else "fetch/")+f
        expected.add(path)
        require(sha(raw[path])==h,"input "+f)
    require(current["contract.json"]=="7612E1F624B69CC56D8F58D406935FEE808D5A4BBB11A2F038D0A021542FCAFE"
            and current["tasks.json"]=="113486551AA3DBD5D53C344FD7162F0C14149F91B1EB0661CB1D858FFF5395B3","contract")
    require(set(idx["sha256"])==expected and all(sha(raw[p]).lower()==v for p,v in idx["sha256"].items()),"inventory")
    require(sha(raw[HERE+"records.zip"])=="5CE18D0764E5F022E112BE681AD48F85AE7BD5943AE5F9A8B6679BD9CEB58797","archive")
    archive = unpack_zip(raw[HERE+"records.zip"])
    members = {h for r in runs.values() for d in r["states"].values() for h in d.values()}
    members.update(h for r in runs.values() for h in r["inputs"].values())
    require(set(archive)==members and all(sha(v)==h for h,v in archive.items()),"records")
    prior = 0
    for n,num,states in zip(RUNS,(12,60,19,12,25,15,13),(0,40,11,0,16,14,4),strict=True):
        r = runs[n]
        base = "b01" if n in RUNS[:3] else "b02"
        actors = runs[base]["images"]
        changes = {"client.cclng","client.plan","delivery.cclng","main.cclng","review.plan","worker.plan"} if base=="b01" else set()
        if n in ("v02","b02"):
            changes.add("resume.ps1")
        require({k for k,h in r["inputs"].items() if current.get(k)!=h}==changes
                and runs["b01"]["inputs"].keys()<=r["inputs"].keys()
                and all(r["inputs"][k]==v for k,v in runs[base]["inputs"].items() if k!="resume.ps1")
                and set(actors)==set(ROLES) and len(set(actors.values()))==3,"revision "+n)
        require(r["run"]==n and r["path"]=="" and r["os"].startswith("Microsoft Windows NT ")
                and r["ok"] is (n not in FAIL) and r.get("failure")==FAIL.get(n)
                and r["images"]==actors and r.get("owner",n)==base and len(r["calls"])==num
                and len(r["states"])==states and r["priorCalls"]==prior
                and r["wall_ms"]>0 and r["scratch_bytes"]>0,"batch "+n)
        for key,c in r["calls"].items():
            code = 9 if n=="v02" and key=="stop-retry-client" else 0
            require(c["exit"]==code and not c["timeout"] and not c["stderr"] and 0<=c["wall_ms"]<=15000
                    and c["cpu_ms"]>=0 and sha(c["stdin"].encode())==c["stdin_sha"]
                    and sha(c["stdout"].encode())==c["stdout_sha"] and len(c["stdout"].encode())==c["size"],"stream "+key)
        prior += num
    caps = meta["limits"]
    u = usage(runs)
    require(idx["usage"]==u and prior==u["metered_calls"] and u["calls"]<=caps["calls"]==160
            and u["elapsed_ms"]<=caps["elapsed_ms"]==220000 and caps["timeout_ms"]==15000
            and u["scratch_snapshot_bytes"]<=64*2**20==caps["scratch_mib"]*2**20
            and sum(len(raw[k]) for k in expected|{INDEX})<8*2**20==caps["evidence_mib"]*2**20,"budget")
    require(idx["comparison"]==evaluate(raw,runs),"analysis")
