"""Offline only. Compare replay to independent interventions on the OLD inputs.
No subject execution. Keep owner assertions distinct from verified observations."""
import json
from collections import Counter
from itertools import chain, combinations, product
from operator import or_
from functools import reduce

from pulse_audit import digests, sha
from tally_audit import unpack_zip
from splice_audit import PARENT, costs, lines
from triage_audit import port

HERE = "docs/evidence/footprint/"
INDEX = HERE+"index.json"
RUNS = ("b01","b02","v01","v02","v03","v04")
CLAIMS = dict(wire=722, immutable_routes_for_withdrawal=True, truth_verified=False,
              learned=False, simulated=True, authenticated=False)
MODES = ("final","cumulative","observed","reachable","lane","world","voters")
DROPS = list(chain(combinations(range(8),1),combinations(range(8),2)))


def require(ok, key):
    if not ok:
        raise ValueError("footprint "+key)


def versions(w):
    path = w["path"]
    old = dict.fromkeys(range(8),(0,16))
    old.update(zip(path,zip(w["sign"],path[1:]+[16]),strict=True))
    old.update({k:(v,t) for k,v,t in w.get("off",[])})
    now = {**old,**{k:(v,t) for k,v,t in w["edits"]}}
    return old,now


def files(w, mode, capture, limit=0):
    kind = "old" if capture else "now"
    root,lane = w["path"][0],w["lane"]
    rows = versions(w)[0 if capture else 1]
    d = dict(permit=bytes([81,1,11,root,lane,mode,limit,1 if capture else 2]))
    for i,row in rows.items():
        other = (w.get("other",0) if capture and i==root else 0,16)
        d[port(kind,i)] = bytes(other+row if lane else row+other)
    return d


def walk(rows, start, dropped=(), full=False):
    trace = []
    value = 0
    k = start
    while k!=16:
        require(len(trace)<8,"cycle")
        s,nxt = rows[k]
        value |= 0 if k in dropped else s
        trace.append((k,s,nxt,value))
        if value==3 and not full:
            break
        k = nxt
    return trace


def capture(w, m):
    old,_ = versions(w)
    root = w["path"][0]
    d = files(w,m,True)
    path = walk(old,root,full=m in (3,6))
    if m==0:
        payload = bytes([path[-1][3]])
    elif m<=3:
        payload = bytes(4*n+(v if m==1 else s) for _,s,n,v in path)
    elif m==4:
        payload = bytes(4*n+s for s,n in old.values())
    elif m==5:
        payload = b"".join(d[port("old",i)] for i in range(8))
    else:
        payload = bytes(sum(1<<k for k,s,_,_ in path if s&vote) for vote in (1,2))
    return d["permit"][:6]+payload,len(path) if m not in (4,5) else 8


def check_call(r,key,image,stdin,stdout,before=None,after=None,rc=0):
    c = r["calls"][key]
    require((c["image"],c["stdin"],c["stdout"],c["exit"])==(image,stdin,stdout,rc),key+" transcript")
    if before is not None:
        require(digests(before)==r["states"][key+"-in"] and
                digests(before if after is None else after)==r["states"][key+"-out"],key+" files")
    return c


def first(a,b,local):
    for left,right in zip(a,b):
        if (left[2],left[1 if local else 3])!=(right[2],right[1 if local else 3]):
            return left[0]
    require(len(a)==len(b),"path length")
    return -1


def alternatives(past,m):
    # Enumerate compatible local votes at a cumulative transition.
    # For an unobserved suffix use all possible OR outcomes as a conservative
    # outer set. A non-singleton here does not prove impossibility.
    prior = 0
    choices = []
    for k,s,n,v in past:
        choices.append([x for x in range(4) if (prior|x)==v] if m==1 else [s])
        prior = v
    return list(product(*choices))


def predict(w,m):
    old,now = versions(w)
    root = w["path"][0]
    a,b = walk(old,root),walk(now,root)
    visible = first(a,b,False) if 1<=m<=5 else -2
    where = first(a,b,True) if 2<=m<=5 else -2
    kind,trial,match = 0,-2,-2
    if where>=0:
        left,right = old[where],now[where]
        kind = (left[0]!=right[0])+2*(left[1]!=right[1])
        patched = walk({**now,where:left},root)
        trial,match = patched[-1][3],int(patched==a)
    answer = [724,m,a[-1][3],b[-1][3],visible,where,kind,trial,match,w.get("other",0) if m==5 else -2]
    possible = alternatives(a,m)
    for drop in DROPS:
        actual = walk(old,root,drop)[-1][3]
        if m==0:
            value = 0 if not a[-1][3] else -2
        elif m<3:
            values = {reduce(or_,(x for x,row in zip(v,a) if row[0] not in drop),0) for v in possible}
            if a[-1][2]!=16:
                values.add(3)
            value = values.pop() if len(values)==1 else -2
        else:
            value = actual
        require(value in (-2,actual),"wrong withdrawal")
        answer.append(value)
    return answer


def compare(worlds,runs):
    stats = {}
    samples = {}
    for mode,title in enumerate(MODES):
        agg = Counter()
        for name,w in worlds.items():
            key = f"{name}-{mode}"
            d = files(w,mode,True)
            record,reads = capture(w,mode)
            ca,re = runs["v01"],runs["v02"]
            require(record.hex().upper()==ca["records"][key],"record "+key)
            x = check_call(ca,key,ca["images"]["capture"],lines(720,11),lines(721,len(record)),d,dict(d,record=record))
            current = dict(files(w,mode,False),record=record)
            output = predict(w,mode)
            v = output[15]
            y = check_call(re,key,re["images"]["review"],lines(722,11,5),
                           lines(*output,726,int(v<0),v,0),current)
            samples[name,mode] = (current,output)
            agg.update(cases=1,payload=len(record)-6,stored=len(record),capture_reads=reads,
                       singles=8-output[10:18].count(-2),pairs=28-output[18:].count(-2),
                       visible=int(output[4]!=-2),local=int(output[5]!=-2),
                       trials=int(output[5]>=0),trial_match=int(output[8]==1),
                       other=int(output[9]!=-2),cpu_ms=x["cpu_ms"]+y["cpu_ms"],wall_ms=x["wall_ms"]+y["wall_ms"])
        stats[title] = dict(agg)
    # Same review bytes, different historical answer. Neither digest nor case
    # order is sent to the native diagnostic.
    for a,b,m,field in (("jump","inline",6,5),("jump","inline",0,4),
                        ("single","backup",1,12),("short","tail",2,15),
                        ("single","context",4,9)):
        require(samples[a,m][0]==samples[b,m][0] and samples[a,5][1][field]!=samples[b,5][1][field]
                and samples[a,m][1]==samples[b,m][1],"paired witness "+a)
    return stats


def follow(worlds,r):
    statuses = Counter()
    cases = "tail short none one reverse already missing stale lane id bad wrong epoch scope mix truncated"
    for key in cases.split():
        w = worlds["short" if key=="short" else "tail"]
        limit = {"none":0,"one":1}.get(key,2)
        q = {"already":2,"reverse":0}.get(key,5)
        d = files(w,1 if key=="scope" else 2,False,limit)
        d["record"] = capture(w,2)[0]
        old,_ = versions(w)
        for k,(s,n) in old.items():
            d[port("extra",k)] = bytes([11,0,k,s,n])
        if key=="mix":
            d["permit"] = d["permit"][:-1]+b"\x01"
        if key=="truncated":
            d["record"] = d["record"][:3]
        if key=="missing":
            del d["extra/007"]
        if key in ("stale","lane","id","bad","wrong"):
            d["extra/007"] = bytes(dict(stale=(10,0,7,1,6),lane=(11,1,7,1,6),id=(11,0,4,1,6),
                                       bad=(11,0,7,4,6),wrong=(11,0,7,0,16))[key])
        req = lines(722,10 if key=="epoch" else 11,q)
        if key in ("epoch","scope","mix","truncated"):
            ans = lines(727)
            statuses["refused"] += 1
        else:
            a = predict(w,2)
            # Intersect the complete counterfactual path with absent observations.
            # Only the falsified archive can redirect this particular path.
            seen = {x[0] for x in walk(old,5)}
            actual = walk(old,5,[q])
            needed = [x[0] for x in actual if x[0] not in seen]
            asked = needed[:limit]
            code,v = 0,actual[-1][3]
            if key=="wrong":
                v = 2
            elif key=="missing":
                code,v = 2,-2
            elif key in ("stale","lane","id","bad"):
                code,v = 3,-2
            elif len(asked)<len(needed):
                code,v = 1,-2
            statuses["requests"] += len(asked)
            statuses[("correct" if v==actual[-1][3] else "incorrect") if not code else
                     {1:"incomplete",2:"missing",3:"invalid"}[code]] += 1
            ans = lines(*a,*(i for k in asked for i in (725,k)),726,code,v,len(asked))
        check_call(r,key,r["images"]["review"],req,ans,d)
    require(statuses["incorrect"]==1,"shared error")
    return dict(statuses)


def builds(raw,runs,worlds):
    seed = unpack_zip(raw[PARENT+"CCL-Pulse-1.zip"])
    base = json.loads(raw[PARENT+"result.json"])
    part = seed["source"][88:88+int.from_bytes(seed["source"][4:7],"little")]
    snapshots = unpack_zip(raw[HERE+"inputs.zip"])
    require(set(snapshots)=={h+"/"+f for r in runs.values() for f,h in r["inputs"].items()}
            and all(sha(v)==k.split("/")[0] for k,v in snapshots.items()),"snapshots")
    for key,h in runs["v04"]["inputs"].items():
        require(any(sha(raw[k])==h for k in ("footprint/"+key,"experiments/footprint/"+key) if k in raw),"latest")
    archive = {k:seed[k] for k in ("station.exe","source","prep/a","prep/plan")}
    archive["使用说明.txt"] = raw["footprint/使用说明.txt"]
    for batch in ("b01","b02","v04"):
        r = runs[batch]
        def source(key):
            return snapshots[r["inputs"][key]+"/"+key]
        for flag,tag in enumerate(("verify","build")):
            check_call(r,tag,sha(seed["station.exe"]),lines(flag),lines(3,2,*range(4,13)))
        cc = base["station"]["ccl.exe"]
        check_call(r,"prep",cc,"","")
        for role in ("capture","review"):
            common,body,plan = source("common.cclng"),source(role+".cclng"),source(role+".plan")
            ports = [b"r permit 0",b"r record 0",b"r now 8",b"r extra 8"]
            if role=="capture":
                ports = [b"r permit 0",b"r old 8",b"w record 0"]
                if batch=="b01":
                    ports[1:] = ports[1:][::-1]
            require(plan.splitlines()==[b"2 3",b":- bump",b":- -",b":- -"]+ports,"ports")
            out = lines(len(part),len(common),len(body),len(plan))
            make = lines(1,0,28,29)
            check_call(r,role+"-make",base["loader"],make,out)
            if batch!="v04":
                check_call(r,role+"-check",base["loader"],lines(0,0,28,29),out)
            check_call(r,role+"-build",cc,"","",rc=2 if batch=="b01" else 0)
            if batch=="b01":
                break
            if batch=="v04":
                for k,v in {"recipe":plan,"add/000":common,"add/001":body,"make.ints":make.encode()}.items():
                    archive[role+"/"+k] = v
    r = runs["v04"]
    for folder,batch,key,role in (("capture","v01","tail-2","capture"),("review","v03","tail","review"),
                                  ("reroute/before","v01","jump-2","capture"),("reroute/after","v02","jump-2","review")):
        w = worlds[key.split("-")[0]]
        past = role=="capture"
        d = files(w,2,past,2 if folder=="review" else 0)
        c = runs[batch]["calls"][key]
        d["query.ints"] = c["stdin"].encode()
        if folder=="review":
            for i,(s,n) in versions(w)[0].items():
                d[port("extra",i)] = bytes([11,0,i,s,n])
        if folder==role:
            d.update({k.split("/",1)[1]:v for k,v in archive.items() if k.startswith(folder+"/")})
        archive.update({folder+"/"+k:v for k,v in d.items()})
        record = capture(w,2)[0]
        if not past:
            d["record"] = record
        if folder==role:
            d.update(source=seed["source"],plan=d["recipe"],a=part,b=d["add/000"],c=d["add/001"])
        before = digests(d)
        if folder==role:
            before["linked.exe"] = r["images"][role]
        require(before==r["states"][folder+"-before"] and
                dict(before,record=sha(record))==r["states"][folder+"-after"],"cold state")
        check_call(r,folder+"-demo",r["images"][role],c["stdin"],c["stdout"])
    blob = raw[HERE+"v04/CCL-Footprint-1.zip"]
    require(unpack_zip(blob)==archive and digests(archive)==r["files"] and sha(blob)==r["zip"],"cold kit")


def evaluate(raw,runs):
    worlds = json.loads(raw["experiments/footprint/worlds.json"])
    require(len(worlds)==10,"worlds")
    builds(raw,runs,worlds)
    # Bind both sets of eight physical rows to the earlier rerouting case.
    prior = json.loads(raw["docs/evidence/firstcut/v04/result.json"])["states"]["jump"]
    for past in (True,False):
        for name,value in files(worlds["jump"],2,past).items():
            if name!="permit":
                require(sha(value)==prior[name.replace("old/","copy/")],"prior example")
    result = compare(worlds,runs)
    result["followup"] = follow(worlds,runs["v03"])
    # Outside the native withdrawal contract. A cut at 7 blocks 6 on one
    # historical route only. The same two masks cannot answer both.
    cuts = {}
    for name in ("jump","inline"):
        old,_ = versions(worlds[name])
        cuts[name] = walk({**old,7:(0,16)},4)[-1][3]
    require(cuts=={"jump":0,"inline":1},"route intervention")
    result["offline_cut7"] = cuts
    return result


def check(raw):
    idx = json.loads(raw[INDEX])
    meta = raw["experiments/footprint/contract.json"]
    runs = {k:json.loads(raw[HERE+k+"/result.json"]) for k in RUNS}
    require(idx["id"]==json.loads(meta)["id"]=="footprint.win64@1" and idx["claims"]==CLAIMS
            and idx["platform"]=="Windows x64" and idx["failures"]=={"b01":"capture-build exit 2"}
            and all(sha(raw[k]).lower()==v for k,v in idx["sha256"].items()),"index")
    anchor = runs["b02"]
    for label,count in zip(RUNS,(6,9,70,70,16,11)):
        r = runs[label]
        require(r["ok"]==(label!="b01") and r.get("failure")==idx["failures"].get(label)
                and r["run"]==label and r["path"]=="" and len(r["calls"])==count
                and (r["images"]=={} if label=="b01" else r["images"]==anchor["images"])
                and len(set(anchor["images"].values()))==2 and r["inputs"]["contract.json"]==sha(meta)
                and r["inputs"]["worlds.json"]==sha(raw["experiments/footprint/worlds.json"]),"batch "+label)
        for f in ("common.cclng","capture.cclng","review.cclng","capture.plan","review.plan"):
            if label!="b01" or f not in ("capture.plan","capture.cclng"):
                require(r["inputs"][f]==anchor["inputs"][f],"version")
        for tag,c in r["calls"].items():
            require(not c["timeout"] and not c["stderr"] and 0<=c["wall_ms"]<=15000 and c["cpu_ms"]>=0
                    and sha(c["stdin"].encode())==c["stdin_sha"] and sha(c["stdout"].encode())==c["stdout_sha"]
                    and len(c["stdout"].encode())==c["size"],"call "+tag)
    usage = costs(runs)
    caps = json.loads(meta)["limits"]
    require(idx["usage"]==usage and usage["calls"]<=caps["calls"]==194
            and usage["elapsed_ms"]<=caps["elapsed_ms"]==180000 and caps["timeout_ms"]==15000
            and usage["scratch_snapshot_bytes"]<=64*2**20==caps["scratch_mib"]*2**20
            and sum(len(raw[k]) for k in idx["sha256"])<10*2**20==caps["evidence_mib"]*2**20,"budget")
    require(idx["comparison"]==evaluate(raw,runs),"analysis")
