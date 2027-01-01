"""Crosscheck: reconstruct every observation and intervention without running CCL."""
import json
from collections import Counter
from functools import reduce
from operator import or_

from pulse_audit import digests, sha
from tally_audit import unpack_zip
from splice_audit import PARENT, costs, lines
from triage_audit import port
from footprint_audit import walk, versions, HERE as OLD

HERE = "docs/evidence/crosscheck/"
INDEX = HERE+"index.json"
RUNS = ("b01","v01","v02","v03","v04","v05","v06","v07")
CLAIMS = dict(wire=732, simulated=True, learned=False, authenticated=False,
              decision_only=True, fixed_routes=True)
VIEWS = ("prefix","suffix","path","masks")
STRATEGIES = ("first","ports","roots","origin","suffix_origin","path","masks")


def require(ok,why):
    if not ok:
        raise ValueError("crosscheck "+why)


def worlds(raw):
    source = json.loads(raw["experiments/footprint/worlds.json"])
    design = json.loads(raw["experiments/crosscheck/cases.json"])
    result = {}
    for name,rec in design["histories"].items():
        original = source[rec["base"]]
        old,_ = versions(original)
        old.update({i:(v,n) for i,v,n in rec.get("change",[])})
        result[name] = (original["path"][0],original["lane"],old)
    require(len(result)==8 and len(design["cases"])==16,"scope")
    return result,design["cases"]


def encode(world,m):
    root,lane,rows = world
    allrows = walk(rows,root,full=True)
    visited = walk(rows,root)
    if m==3:
        payload = bytes(sum(1<<i for i,s,_,_ in allrows if s&bit) for bit in (1,2))
    else:
        payload = bytes(4*n+s for _,s,n,_ in (allrows if m==2 else visited))
        if m==1 and len(visited)<len(allrows):
            payload += bytes([reduce(or_,(s for _,s,_,_ in allrows[len(visited):]))])
    return bytes([82,1,11,root,lane,m])+payload


def possible(world,m):
    # Construct compatible histories. Put the entire residual support on each
    # unobserved id in turn. If unrecorded, allow both empty and full support.
    # Require two different outcomes for each abstention under the same bytes.
    root,lane,rows = world
    memo = encode(world,m)
    yield rows
    trace = walk(rows,root)
    first = trace[-1][2]
    if m>=2 or first==16:
        return
    rest = [first]+sorted(set(range(8))-{k for k,*_ in trace}-{first})
    for vote in ([0,3] if m==0 else [memo[-1]]):
        for site in rest:
            variant = rows.copy()
            variant.update({k:(vote if k==site else 0,dest) for k,dest in zip(rest,rest[1:]+[16])})
            require(encode((root,lane,variant),m)==memo,"counterexample binding")
            yield variant


def call(r,k,image,req="",ans="",state=None):
    c = r["calls"][k]
    require((c["image"],c["stdin"],c["stdout"],c["exit"])==(image,req,ans,0),"wire "+k)
    if state is not None:
        require(c["verified"] is True and r["states"][k]==digests(state),"state "+k)
    return c


def capture(world,m):
    root,lane,rows = world
    d = dict(permit=bytes([82,1,11,root,lane,m]))
    for i,v in rows.items():
        d[port("old",i)] = bytes((0,16)+v if lane else v+(0,16))
    return d


def retained(raw,runs,states):
    ca,rev = runs["v02"],runs["v03"]
    old = json.loads(raw[OLD+"v01/result.json"])
    results,views = {},{}
    for m,title in enumerate(VIEWS):
        counts = Counter()
        for name,world in states.items():
            key = f"{name}-{m}"
            root,lane,rows = world
            data = capture(world,m)
            memo = encode(world,m)
            require(memo.hex().upper()==ca["memos"][key],"memo "+key)
            if name in ("tail","short","quiet","second") and m!=1:
                prev = bytes.fromhex(old["records"][name+"-"+str((2,None,3,6)[m])])
                require(prev[1:5]+prev[6:]==memo[1:5]+memo[6:],"legacy "+key)
            x = call(ca,key,ca["images"]["keep"],lines(730,11),lines(731,len(memo)),data)
            answers = []
            variants = list(possible(world,m))
            for mask in range(256):
                ids = [i for i in range(8) if mask&(1<<i)]
                options = {walk(v,root,ids)[-1][3] for v in variants}
                v = options.pop() if len(options)==1 else -2
                answers.append(v)
                if mask and v>=0:
                    counts["exact"] += 1
                    if len(ids) in (1,2):
                        counts["single" if len(ids)==1 else "pair"] += 1
            views[name,m] = answers
            state = dict(permit=data["permit"]+bytes([0,3,0,0,0,0]),memo=memo)
            y = call(rev,key,rev["images"]["decide"],lines(732,11,-1),lines(733,m,*answers),state)
            counts.update(stored=len(memo),payload=len(memo)-6,old_rows=len(walk(rows,root,full=m!=0)),
                          cpu_ms=x["cpu_ms"]+y["cpu_ms"],wall_ms=x["wall_ms"]+y["wall_ms"])
        require((not m or counts["single"]==64) and (m<2 or counts["exact"]==2040),"gate")
        results[title] = dict(counts)
    names = ("tail","short","both","minus")
    require(len({encode(states[x],0) for x in names})==1
            and len({(views[x,1][32],views[x,1][1]) for x in names})==4,"two bits")
    require(encode(states["tail"],1)==encode(states["shift"],1)
            and views["tail",2][160]!=views["shift",2][160],"pair")
    return results,views


def fixture(states,spec,strategy):
    name,mask,credit,labels,offers,archive = spec
    m = max(0,strategy-3)
    memo = encode(states[name],m)
    p = memo[:6]+bytes([credit,min(3,strategy),*labels,int(archive!="-")])
    d = dict(permit=p,memo=memo)
    for j,src in enumerate(offers+[archive]):
        if src=="-":
            continue
        ref = {"partial":"short","wrong":"tail","live":"short","new":"short"}.get(src,src)
        for i,(s,k) in states[ref][2].items():
            if src=="partial" and i==7:
                continue
            if src=="wrong" and i==7:
                s,k = 0,16
            f = port("origin",i) if j==3 else port("late",j*8+i)
            d[f] = bytes([12 if src in ("new","live") else 11,p[4],i,s,k])
    return d


def replay(d,mask,known,world):
    """Use a set of agreeing origins per value, then walk the accepted rows."""
    if known>=0:
        return [735,0,known,0]
    p = d["permit"]
    m,budget,policy = p[5:8]
    sources = [[0],[0,1,2],[0,1,2],[3]][policy]
    need = 2 if policy in (1,2) else 1
    trace = walk(world[2],world[0])
    seen = {x[0] for x in trace}
    k = trace[-1][2]
    z = reduce(or_,(s for i,s,_,_ in trace if not mask&(1<<i)),0)
    receipt,log = 0,[]
    while z!=3 and k!=16:
        bucket = {}
        for j in sources:
            if not 0<p[8+j]<255 or len(log)//4>=budget:
                continue
            row = d.get(port("origin",k) if j==3 else port("late",8*j+k))
            valid = (row and row[:3]==bytes([11,p[4],k]) and row[3]<4 and row[4] in (*range(8),16))
            v = row[3]+4*row[4] if valid else -1 if row is None else -2
            log.extend((734,j,k,v))
            if valid:
                bucket.setdefault(v,set()).add(p[8+j] if policy==2 else j)
                if len(bucket[v])==need:
                    break
        else:
            return log+[735,2,-2,len(log)//4]
        seen.add(k)
        receipt |= row[3]
        if not mask&(1<<k):
            z |= row[3]
        k = row[4]
        limit = d["memo"][-1]
        if k in seen or m==1 and (receipt & ~limit or k==16 and receipt!=limit):
            return log+[735,3,-2,len(log)//4]
    return log+[735,1,z,len(log)//4]


def feedback(raw,runs,states,cases,views):
    r = runs["v04"]
    previous = json.loads(raw[OLD+"v03/result.json"])["states"]["wrong-in"]
    totals = {}
    for j,title in enumerate(STRATEGIES):
        m = max(0,j-3)
        count = Counter(dict(correct=0,wrong=0,incomplete=0,inconsistent=0,local=0))
        failures = []
        for key,spec in cases.items():
            name,mask = spec[:2]
            d = fixture(states,spec,j)
            if key=="wrong":
                require(all(sha(d[port("late",i)])==previous[port("extra",i)] for i in range(8)),"Footprint failure")
            data = replay(d,mask,views[name,m][mask],states[name])
            c = call(r,f"{key}-{j}",r["images"]["decide"],lines(732,11,mask),lines(*data),d)
            status,value,reads = data[-3:]
            if status<2:
                correct = value==views[name,2][mask]
                count["correct" if correct else "wrong"] += 1
                if not correct:
                    failures.append(key)
            else:
                count["incomplete" if status==2 else "inconsistent"] += 1
            count.update(local=int(status==0),reads=reads,read_bytes=sum(5 for x in data[3:-4:4] if x!=-1),
                         memo_bytes=len(d["memo"]),cpu_ms=c["cpu_ms"],wall_ms=c["wall_ms"])
        totals[title] = dict(count,errors=failures)
    require(r["states"]["lostA-4"]==r["states"]["lostB-4"] and
            r["calls"]["lostA-4"]["stdout"]==r["calls"]["lostB-4"]["stdout"],"same projection")
    return totals


def challenge(r,states,cases,views):
    edits = dict(memoepoch=("memo",2,10),root=("permit",3,3),context=("permit",4,1),mode=("permit",5,2),
                 cost=("permit",6,10),denied=("permit",11,0),loop=("origin/007",4,5),
                 rowid=("origin/007",2,1),version=("origin/007",0,12),bad=("origin/007",3,4))
    result = {}
    for k in [*edits,"epoch","live","truncated","substitute","copied"]:
        d = fixture(states,cases["wrong"],4 if k=="substitute" else 3)
        if k in edits:
            name,i,value = edits[k]
            d[name] = d[name][:i]+bytes([value])+d[name][i+1:]
        if k=="live":
            d["permit"] = d["permit"][:7]+bytes([0,255,0,0,1])
        if k=="truncated":
            d["memo"] = d["memo"][:2]
        if k=="substitute":
            d["memo"] = encode(states["short"],1)
        if k=="copied":
            d["origin/007"] = d["late/007"]
        if k in ("epoch","memoepoch","root","context","mode","cost","truncated"):
            body = [736]
        else:
            known = views["short",1][32] if k=="substitute" else views["tail",0][32]
            body = replay(d,32,known,states["tail"])
        call(r,k,r["images"]["decide"],lines(732,12 if k=="epoch" else 11,32),lines(*body),d)
        result[k] = body[-4:]
    require(result["substitute"]==[735,0,2,0] and result["copied"]==[735,1,2,2],"wrong trusts")
    return result


def builds(raw,runs,states,cases):
    seed = unpack_zip(raw[PARENT+"CCL-Pulse-1.zip"])
    base = json.loads(raw[PARENT+"result.json"])
    part = seed["source"][88:88+int.from_bytes(seed["source"][4:7],"little")]
    snapshots = unpack_zip(raw[HERE+"inputs.zip"])
    require(set(snapshots)=={h+"/"+f for r in runs.values() for f,h in r["inputs"].items()}
            and all(sha(v)==k.split("/")[0] for k,v in snapshots.items()),"snapshots")
    for key,h in runs["v07"]["inputs"].items():
        require(any(sha(raw[k])==h for k in ("crosscheck/"+key,"experiments/crosscheck/"+key) if k in raw),"latest")
    archive = {k:seed[k] for k in ("station.exe","source","prep/a","prep/plan")}
    archive["使用说明.txt"] = raw["crosscheck/使用说明.txt"]
    for batch in ("b01","v07"):
        r = runs[batch]
        for flag,tag in enumerate(("verify","build")):
            call(r,tag,sha(seed["station.exe"]),lines(flag),lines(3,2,*range(4,13)))
        cc = base["station"]["ccl.exe"]
        call(r,"prep",cc)
        for role in ("keep","decide"):
            plan = raw["crosscheck/"+role+".plan"]
            chunks = [raw["footprint/common.cclng"]]
            if role=="keep":
                chunks.append(raw["footprint/capture.cclng"])
                ports = [b"2 4",b":- bump",b":- -",b":- main",b":- -",b"r permit 0",b"r old 8",b"w memo 0"]
            else:
                ports = [b"2 3",b":- bump",b":- -",b":- -",b"r permit 0",b"r memo 0",b"r late 24",b"r origin 8"]
            require(plan.splitlines()==ports,"grants")
            chunks.append(raw["crosscheck/"+role+".cclng"])
            ids = [0,*range(28,28+len(chunks))]
            out = lines(len(part),*map(len,chunks),len(plan))
            call(r,role+"-make",base["loader"],lines(1,*ids),out)
            if batch=="b01":
                call(r,role+"-check",base["loader"],lines(0,*ids),out)
            call(r,role+"-build",cc)
            archive[role+"/recipe"] = plan
            archive[role+"/make.ints"] = lines(1,*ids).encode()
            for i,chunk in enumerate(chunks):
                archive[role+"/"+port("add",i)] = chunk
    for name,mask,scenario,mode in (("prefix",0,None,0),("first",32,"wrong",0),("archive",32,"wrong",3),
                                    ("extra",0,None,1),("single",32,"wrong",4),("reject",160,"veto",4),
                                    ("ambig",160,"sameor",4)):
        if scenario:
            role = "decide"
            req = lines(732,11,mask)
            d = fixture(states,cases[scenario],mode)
            require(d["memo"]==stored,"handoff")
            ans = runs["v04"]["calls"][f"{scenario}-{mode}"]["stdout"]
        else:
            role = "keep"
            req = lines(730,11)
            d = capture(states["tail"],mode)
            stored = encode(states["tail"],mode)
            ans = lines(731,len(stored))
        d["query.ints"] = req.encode()
        archive.update({name+"/"+k:v for k,v in d.items() if k!="memo"})
        require(digests(d)==r["states"][name+"-before"] and
                digests(dict(d,memo=stored))==r["states"][name+"-after"],"cold state")
        call(r,name+"-demo",r["images"][role],req,ans)
    blob = raw[HERE+"v06/CCL-Crosscheck-1.zip"]
    require(unpack_zip(blob)==archive and digests(archive)==r["files"]==runs["v06"]["files"]
            and sha(blob)==r["zip"]==runs["v06"]["zip"],"cold kit")


def evaluate(raw,runs):
    states,cases = worlds(raw)
    local,views = retained(raw,runs,states)
    late = feedback(raw,runs,states,cases,views)
    adverse = challenge(runs["v05"],states,cases,views)
    builds(raw,runs,states,cases)
    return dict(local=local,feedback=late,challenge=adverse)


def check(raw):
    idx = json.loads(raw[INDEX])
    meta = raw["experiments/crosscheck/contract.json"]
    runs = {k:json.loads(raw[HERE+k+"/result.json"]) for k in RUNS}
    require(idx["id"]==json.loads(meta)["id"]=="crosscheck.win64@1" and idx["claims"]==CLAIMS
            and idx["platform"]=="Windows x64" and set(idx["failures"])=={"v01","v06"}
            and "OrderedHashtable" in idx["failures"]["v01"] and idx["failures"]["v06"]=="budget"
            and all(sha(raw[k]).lower()==v for k,v in idx["sha256"].items()),"index")
    expected = {HERE+"inputs.zip",HERE+"v06/CCL-Crosscheck-1.zip"}
    expected.update(HERE+k+"/result.json" for k in RUNS)
    for f in runs["v07"]["inputs"]:
        expected.add(("experiments/crosscheck/" if f.endswith((".ps1",".json")) else "crosscheck/")+f)
    require(set(idx["sha256"])==expected,"inventory")
    anchor = runs["b01"]
    for label,count in zip(RUNS,(9,0,32,32,112,15,0,14),strict=True):
        r = runs[label]
        require(r["ok"]==(count>0) and r.get("failure")==idx["failures"].get(label)
                and r["run"]==label and r["path"]=="" and len(r["calls"])==count
                and (r["images"]=={} if label=="v06" else r["images"]==anchor["images"])
                and len(set(anchor["images"].values()))==2 and r["inputs"]["contract.json"]==sha(meta)
                and r["inputs"]["cases.json"]==sha(raw["experiments/crosscheck/cases.json"]),"batch "+label)
        for f in ("keep.cclng","keep.plan","decide.cclng","decide.plan"):
            require(r["inputs"][f]==anchor["inputs"][f],"native inputs")
        for tag,c in r["calls"].items():
            require(not c["timeout"] and not c["stderr"] and 0<=c["wall_ms"]<=15000 and c["cpu_ms"]>=0
                    and sha(c["stdin"].encode())==c["stdin_sha"] and sha(c["stdout"].encode())==c["stdout_sha"]
                    and len(c["stdout"].encode())==c["size"],"call "+tag)
    usage = costs(runs)
    caps = json.loads(meta)["limits"]
    require(idx["usage"]==usage and runs["v07"]["priorCalls"]==usage["calls"]-14==200
            and usage["calls"]<=caps["calls"]==224 and usage["elapsed_ms"]<=caps["elapsed_ms"]==180000
            and caps["timeout_ms"]==15000 and usage["scratch_snapshot_bytes"]<=64*2**20==caps["scratch_mib"]*2**20
            and sum(len(raw[k]) for k in idx["sha256"])<12*2**20==caps["evidence_mib"]*2**20,"budget")
    require(idx["comparison"]==evaluate(raw,runs),"analysis")
