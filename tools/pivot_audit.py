"""Pivot 1. Owner-side oracle, no native executions. Rebuild every prefix, even skipped ones."""
import io
import json
import re
from zipfile import ZipFile

from pulse_audit import sha, digests, line
from splice_audit import costs, PARENT, lines
from tally_audit import unpack_zip
from batchlink_audit import cost

HERE = "docs/evidence/pivot/"
INDEX = HERE+"index.json"
KIT = "CCL-Pivot-1.zip"
RUNS = ("b01","b02","v01","v02","v03","v04","v05","v06","v07")
MODES = ("pivot","full","need")
FAIL = {"b01":"pivot-build exit 2","v03":"reply before next event"}
CLAIMS = dict(resident=True, dynamic_support=True, guarded_delivery=True, authenticated=False,
              retained_input_required=True, common_compiler=True, external_actions=False, learned=False)


def require(ok, msg):
    if not ok:
        raise ValueError("pivot "+msg)


def call(r, key, image, request="", reply=""):
    c = r["calls"][key]
    require((c["image"],c["stdin"],c["stdout"])==(image,request,reply),"wire "+key)


def frame(r, key, d):
    require(digests(d)==r["states"][key],"receipt "+key)


def build(raw, runs, versions):
    seed = unpack_zip(raw[PARENT+"CCL-Pulse-1.zip"])
    ref = json.loads(raw[PARENT+"result.json"])
    cc = ref["station"]["ccl.exe"]
    kit = {p:seed[p] for p in ("station.exe","source","prep/a","prep/plan")}
    kit["使用说明.txt"] = raw["pivot/使用说明.txt"]
    for name,roles in (("b01",["pivot"]),("b02",[*MODES,"review"]),("v07",["pivot","review"])):
        r = runs[name]
        for flag,tag in enumerate(("verify","build")):
            call(r,tag,sha(seed["station.exe"]),lines(flag),lines(3,2,*range(4,13)))
        call(r,"prep",cc)
        for k in roles:
            recipe = raw["pivot/"+("review" if k=="review" else "live")+".plan"]
            right = b"r" if k=="review" else b"w"
            require(recipe==b"3 6\n:- error\n"+b":- -\n"*5+b"r program 0\nr permit 0\n"+right+b" book 65\n","slots")
            parts = [raw["pulse/events.cclng"]]+[versions[r["inputs"][p+".cclng"]]
                                               for p in (k,"program","slice","dispatch","loop")]
            answer = lines(*map(len,parts),len(recipe))
            call(r,k+"-make",ref["loader"],lines(1,*range(28,34)),answer)
            if name!="v07":
                call(r,k+"-check",ref["loader"],lines(0,*range(28,34)),answer)
            else:
                kit[k+"/recipe"] = recipe
                kit[k+"/make.ints"] = lines(1,*range(28,34)).encode()
                for i,src in enumerate(parts):
                    kit[f"{k}/add/{i:03}"] = src
            call(r,k+"-build",cc)
    return kit


def solve(g, roots):
    """Symbolic evaluation carries (source,revision) sets and reached operator IDs."""
    _,r,n,sink = g[:4]
    vals = [(value,{(i,rev)},set()) for i,(rev,value) in enumerate(roots)]
    for i,(op,a,b,c) in enumerate(zip(*[iter(g[4:])]*4,strict=True),r):
        x,proof,used = vals[a]
        if op==4 and x is None:
            vals.append((None,proof,used|{i}))
            continue
        y,other,work = vals[c if op==4 and x==0 else b]
        result = None
        if x is not None and y is not None:
            result = {1:(x+y)%251,2:(x*y)%251,3:int(x<y),4:y}[op]
        vals.append((result,proof|other,used|work|{i}))
    require(len(vals)==n,"node count")
    return vals[sink]


def requests(t, start=1, end=64):
    return "".join("".join(s+"\n" for s in t["before"].get(str(i),[]))+line(t["program"][0],i,*ev)
                   for i,ev in enumerate(t["inputs"],1) if start<=i<=end)


def simulate(t, wire):
    g = t["program"]
    epoch,r,n,sink = g[:4]
    limit = t["permit"][2]
    files = {k:line(*t[k]).encode() for k in ("program","permit")}
    files["book/000"] = bytes([*g,limit])
    roots = [(0,None)]*r
    version = active = count = stamp = 0
    prior = last = None
    delivery = [0,251,0]
    work = {k:0 for k in MODES}
    out = []
    for msg in wire.splitlines():
        nums = [int(s) for s in msg.split()] if re.fullmatch(r"(?:0|[1-9][0-9]{0,5})(?: (?:0|[1-9][0-9]{0,5})){5}",msg) else []
        if nums and nums==last:
            out.append(line(count,2,*delivery))
            continue
        if nums:
            e,j,op,i,rev,x = nums
        if not (nums and e==epoch and j==count+1<=64 and rev<=255 and
                ((op==3 and not i and x<=1 and rev>version) or
                 (i<r and rev>roots[i][0] and ((op==1 and x<251) or (op==2 and not x))))):
            out.append(line(count,3,0,251,0))
            continue
        last = nums
        count += 1
        if op==3:
            version,active = rev,x
        else:
            roots[i] = (rev,x if op==1 else None)
        work["full"] += n-r
        mask = 0
        if count>limit or not active:
            status,value,stamp = (3 if count>limit else 0),251,0
            prior = None
        else:
            value,proof,reached = solve(g,roots)
            work["need"] += n-r
            mask = sum(2**i for i,_ in proof)
            identity = (version,proof)
            if prior!=identity:
                work["pivot"] += len(reached)
                stamp = j
            prior = identity
            status = 2
            if value is None:
                status,value,stamp = 1,251,0
        files[f"book/{j:03}"] = bytes([*nums,status,value,mask,stamp])
        delivery = [status,value,stamp]
        out.append(line(j,1,*delivery))
    return files,out,count,work


def replay(r, tag, t, wire, role="pivot", past="", drop=False):
    files,out,count,work = simulate(t,past+wire)
    skip = len(past.splitlines())
    restored = len(files)-3 if not wire else simulate(t,past)[2] if past else 0
    answer = "".join(out[skip:])+line(count,9,work[role],restored)
    call(r,tag,r["images"][role],wire,"" if drop else answer)
    frame(r,tag,files)
    return files


def readback(r, tag, wire, files, good=True):
    call(r,tag,r["images"]["review"],wire,line(len(files)-3,7) if good else line(0,8))
    frame(r,tag,files)


def boundary(name):
    r = 1 if name=="deep" else 8
    n = 8 if name=="root" else 32
    g = [255,r,n,n-1]
    for j in range(r,n):
        g.extend((4,j-1,j-1,0) if name=="deep" else (1,j-1,j%8,0))
    wire = line(255,1,3,0,255,1)
    for i in range(2,65):
        op,value = (1,(i*59)%251) if i%13 else (2,0)
        msg = line(255,i,op,(i-2)%r,i,value)
        wire += msg
    return dict(program=g,permit=[255,n-1,64]),wire+msg+line(255,65,1,0,65,1)


def workload(r, name, t, wire):
    files,out,count,work = simulate(t,wire)
    for role in MODES:
        replay(r,name+"-"+role,t,wire,role)
    readback(r,name+"-review",wire,files)
    return dict(events=count,attempts=len(out),work=work,issued=sum(row.split()[4]==row.split()[0]
                and row.split()[1]=="1" for row in out),stored=sum(map(len,files.values())))


def duplex(runs, t):
    wire = requests(t)
    r = runs["v03"]
    replay(r,"duplex",t,requests(t,1,2))
    require(r["arrivals"][:2]==[13,12] and len(r["arrivals"])==3,"failed observer")
    r = runs["v04"]
    replay(r,"duplex",t,wire)
    sent = visible = when = 0
    for req,reply,mark in zip(wire.splitlines(True),simulate(t,wire)[1],r["arrivals"],strict=True):
        sent += len(req)
        visible += len(reply)
        require(mark[:2]==[sent,visible] and when<=mark[2]<=r["calls"]["duplex"]["wall_ms"],"turn")
        when = mark[2]
    prior = requests(t,1,5)
    event = requests(t,6,6)
    replay(r,"prior",t,prior)
    replay(r,"lost",t,event,past=prior,drop=True)
    replay(r,"retry",t,event,past=prior+event)
    replay(r,"finish",t,requests(t,7),past=prior+event)

def challenge(r, t):
    wire = requests(t)
    original = simulate(t,wire)[0]
    def change(key,index,value):
        data = bytearray(original[key])
        require(data[index]!=value,"no change")
        data[index] = value
        return {**original,key:bytes(data)}

    shorter = requests(t,1,15)
    altered = wire.replace("71 16 1 3 2 3","71 16 1 3 2 4")
    trials = dict(hole={k:v for k,v in original.items() if k!="book/007"},
                  program={**original,"program":original["program"].replace(b"2 5 5 0",b"1 5 5 0")},
                  permit={**original,"permit":line(71,6,16).encode()},
                  missing={k:v for k,v in original.items() if k!="permit"},
                  partial={**original,"book/016":bytes((71,16))},
                  late=change("book/009",4,1),mask=change("book/006",8,11),
                  receipt=change("book/005",7,80),serial=change("book/006",9,5),
                  rollback=simulate(t,shorter)[0],fork=simulate(t,altered)[0])
    for tag,files in trials.items():
        if tag in ("rollback","fork"):
            replay(r,tag,t,"",past=shorter if tag=="rollback" else altered)
        else:
            call(r,tag,r["images"]["pivot"],"",line(0,8))
            frame(r,tag,files)
        readback(r,tag+"-original",wire,files,False)
    require(simulate(t,altered)[1]==simulate(t,wire)[1] and trials["fork"]!=original,"silent edit")
    readback(r,"aligned",altered,trials["fork"])
    readback(r,"none","",trials["fork"],False)
    readback(r,"shorter",shorter,trials["rollback"])
    return dict(local_rejections=len(trials)-2,retained_input_rejections=len(trials),
                jointly_accepted=["fork","rollback"])


def cold(raw, r, kit, t):
    first,later = requests(t,1,6),requests(t,7)
    replay(r,"first",t,first)
    files = replay(r,"later",t,later,past=first)
    readback(r,"original",first+later,files)
    kit.update(first=first.encode(),later=later.encode(),original=(first+later).encode())
    for k in ("program","permit"):
        kit["demo/"+k] = files[k]
    custom = "71 1 3 0 1 1\r\n71 2 1 0 1 1\r\n71 3 1 1 1 7\r\n71 4 1 3 1 2\r\n71 5 2 1 2 0\r\n"
    readback(r,"checked",custom,replay(r,"custom",t,custom))
    blob = raw[HERE+"v07/"+KIT]
    with ZipFile(io.BytesIO(blob)) as z:
        require({"bin/","demo/book/"}<=set(z.namelist()),"directories")
    require(r["rebuilt"]=={k:r["images"][k] for k in ("pivot","review")} and sha(blob)==r["zip"]
            and digests(kit)==r["files"] and unpack_zip(blob)==kit,"kit")


def evaluate(raw,runs):
    kit = build(raw,runs,unpack_zip(raw[HERE+"records.zip"]))
    tasks = json.loads(raw["experiments/pivot/tasks.json"])
    live = runs["v01"]
    results = {}
    for name,t in tasks.items():
        wire = requests(t)
        results[name] = workload(live,name,t,wire)
        parts = wire.splitlines(True) if name=="switch" else [requests(t,1,t["interrupt"]),requests(t,t["interrupt"]+1)]
        past = ""
        for i,part in enumerate(parts):
            replay(runs["v02"],f"{name}-{i}",t,part,past=past)
            past += part
    t = tasks["switch"]
    duplex(runs,t)
    cold(raw,runs["v07"],kit,t)
    probes = challenge(runs["v05"],t)
    boundary_results = {}
    for name in ("all","deep","root"):
        b,wire = boundary(name)
        boundary_results[name] = workload(runs["v06"],name,b,wire)
        replay(runs["v06"],name+"-restart",b,"",past=wire)
    separate = [v for k,v in runs["v02"]["calls"].items() if k.startswith("switch-")]
    return dict(live=results,boundaries=boundary_results,challenge=probes,
                roles={k:cost([live["calls"][name+"-"+k] for name in tasks]) for k in (*MODES,"review")},
                switch_resident=cost([live["calls"]["switch-pivot"]]),switch_restarts=cost(separate),
                switch_work_with_restarts=sum(int(x["stdout"].splitlines()[-1].split()[2]) for x in separate),
                turns_before_eof=len(runs["v04"]["arrivals"]))


def check(raw):
    idx = json.loads(raw[INDEX])
    meta = json.loads(raw["experiments/pivot/contract.json"])
    runs = {k:json.loads(raw[HERE+k+"/result.json"]) for k in RUNS}
    require(idx["id"]==meta["id"]=="pivot.win64@1" and idx["claims"]==CLAIMS
            and idx["platform"]=="Windows x64" and idx["failures"]==FAIL,"claims")
    expected = {HERE+"records.zip",HERE+"v07/"+KIT,*(HERE+n+"/result.json" for n in RUNS)}
    current = runs["v07"]["inputs"]
    for f,h in current.items():
        path = ("experiments/pivot/" if f.endswith((".ps1",".json")) else "pivot/")+f
        expected.add(path)
        require(sha(raw[path])==h,"input "+f)
    require(current["contract.json"]=="B33728AA4F0697B1B97DA4E88149855B1020A5699F2966AF4AD9FB804AD7DD6D"
            and current["tasks.json"]=="07C1F974C7745C0723DC776C10C431139C9E7F3FE7AB3F4F34222EB45FD5CF14","contract")
    require(set(idx["sha256"])==expected and all(sha(raw[k]).lower()==v for k,v in idx["sha256"].items()),"inventory")
    require(sha(raw[HERE+"records.zip"])=="416CA2D85E32542644AFA90DCF87B15B4D9CF6581C1A5390B4F06A5959AE3AFE","archive")
    archive = unpack_zip(raw[HERE+"records.zip"])
    members = {h for r in runs.values() for d in r["states"].values() for h in d.values()}
    members.update(h for r in runs.values() for h in r["inputs"].values())
    require(set(archive)==members and all(sha(v)==h for h,v in archive.items()),"records")
    prior = 0
    actors = runs["b02"]["images"]
    require(set(actors)=={*MODES,"review"} and len(set(actors.values()))==4,"images")
    for n,num,count in zip(RUNS,(6,15,12,31,1,5,25,15,12),(0,0,12,31,1,5,25,15,5),strict=True):
        r = runs[n]
        changed = {f for f,h in r["inputs"].items() if current.get(f)!=h}
        require(changed=={"b01":{"slice.cclng"},"v02":{"stream.ps1"},"v03":{"stream.ps1"}}.get(n,set())
                and runs["b02"]["inputs"].keys()<=r["inputs"].keys(),"version "+n)
        require(r["run"]==n and r["path"]=="" and r["os"].startswith("Microsoft Windows NT ")
                and r["ok"] is (n not in FAIL) and r.get("failure")==FAIL.get(n)
                and r["images"]==({} if n=="b01" else actors) and (n.startswith("b") or r["owner"]=="b02")
                and len(r["calls"])==num and len(r["states"])==count and r["priorCalls"]==prior
                and r["wall_ms"]>0 and r["scratch_bytes"]>0,"batch "+n)
        for k,c in r["calls"].items():
            code = {("b01","pivot-build"):2,("v04","lost"):9}.get((n,k),0)
            require(c["exit"]==code and not c["timeout"] and not c["stderr"] and 0<=c["wall_ms"]<=15000
                    and c["cpu_ms"]>=0 and sha(c["stdin"].encode())==c["stdin_sha"]
                    and sha(c["stdout"].encode())==c["stdout_sha"] and len(c["stdout"].encode())==c["size"],"stream "+k)
        prior += num
    caps = meta["limits"]
    u = costs(runs)
    require(idx["usage"]==u and prior==u["calls"]<=caps["calls"]==128 and caps["timeout_ms"]==15000
            and u["elapsed_ms"]<=caps["elapsed_ms"]==180000
            and u["scratch_snapshot_bytes"]<=64*2**20==caps["scratch_mib"]*2**20
            and sum(len(raw[k]) for k in expected|{INDEX})<8*2**20==caps["evidence_mib"]*2**20,"budget")
    require(idx["comparison"]==evaluate(raw,runs),"analysis")
