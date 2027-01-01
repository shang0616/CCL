"""BatchLink 1. Reconstruct all records without running the subject or its driver."""
import json
from itertools import permutations

from pulse_audit import digests, sha
from tally_audit import unpack_zip
from splice_audit import PARENT, costs, lines
from rebind_audit import HERE as OLD, KIT as REFERENCE, trials, partition

HERE = "docs/evidence/batchlink/"
INDEX = HERE+"index.json"
KIT = "CCL-BatchLink-1.zip"
RUNS = ("b01","v01","v02","v03","v04","v05","v06")
CLAIMS = dict(wire=750, internal_compilation=True, external_execution=True,
              owner_authentication=False, independent_backend=False, learned=False)


def require(ok, why):
    if not ok:
        raise ValueError("batchlink "+why)


def call(run,key,image,request="",answer=""):
    c = run["calls"][key]
    require((c["image"],c["stdin"],c["stdout"])==(image,request,answer),"wire "+key)
    return c


def build(raw,b,k):
    seed = unpack_zip(raw[PARENT+"CCL-Pulse-1.zip"])
    prior = json.loads(raw[PARENT+"result.json"])
    cc = prior["station"]["ccl.exe"]
    src = seed["source"]
    lengths = [int.from_bytes(src[4+i*3:7+i*3],"little") for i in range(2)]
    kit = {p:seed[p] for p in ("source","station.exe","prep/a","prep/plan")}
    kit["使用说明.txt"] = raw["batchlink/使用说明.txt"]
    for run in (b,k):
        for flag,tag in enumerate(("verify","build")):
            call(run,tag,sha(seed["station.exe"]),lines(flag),lines(3,2,*range(4,13)))
        call(run,"prep",cc)
        for role in ("draft","check"):
            plan = raw["batchlink/"+role+".plan"]
            grant = [b"w bundle 0"] if role=="draft" else [b"r bundle 0",b"r reply 0"]
            require(plan.splitlines()==[b"2 7",b":- finish",b":start main",b":- -",
                    b":- generate",b":changes main",b":- -",b":- -",b"r order 0",*grant],"grants")
            chunks = [raw["rebind/search.cclng"],raw["batchlink/chain.cclng"],raw["batchlink/"+role+".cclng"]]
            for i,data in enumerate(chunks):
                kit[f"{role}/add/{i:03}"] = data
            ids = (0,0,1,28,28,29,30)
            kit[role+"/recipe"] = plan
            kit[role+"/make.ints"] = lines(1,*ids).encode()
            out = lines(lengths[0],*lengths,len(chunks[0]),*map(len,chunks),len(plan))
            call(run,role+"-make",prior["loader"],lines(1,*ids),out)
            if run is b:
                call(run,role+"-check",prior["loader"],lines(0,*ids),out)
            call(run,role+"-build",cc)
    return kit


def reconstruct(peer,family,mode,epoch):
    header = bytes((75,1,epoch,mode,1))
    ticket = header+peer[family+"/sample"]
    text,images,outputs,records,returns = [],[],[],[],[]
    names = "xyz" if family=="digits" else "skp"
    histories = list(permutations(names))
    for i,(unit,result) in enumerate(trials(family)):
        require(unit==peer[f"{family}/units/{i:03}/a"] and result==peer[f"{family}/reply/item/{i:03}"],"fixture")
        text.append(unit)
        image = peer[f"{family}/binary/item/{i:03}"]
        images.append(image)
        outputs.append(result)
        first = images.index(image)
        issued = mode==0 or first==i
        op = i%4
        name = names[op-1] if op else ""
        place = histories[i//4].index(name)+1 if op else 0
        control = bytes([i,op,place,ord(name) if name else 0,first,issued,len(unit)])
        stored = image if issued else b""
        rec = control+unit+len(stored).to_bytes(2,"little")+stored
        records.append(rec)
        if issued:
            returns.append(rec+bytes([0,len(result)])+result)
        else:
            require(outputs[first]==result,"invalid reuse")
    state = dict(order=ticket,bundle=header+b"".join(records),reply=header+b"".join(returns))
    return state,images,outputs,records,returns


def cost(calls):
    return dict(processes=len(calls),cpu_ms=sum(c["cpu_ms"] for c in calls),
                native_ms=sum(c["wall_ms"] for c in calls))


def business(raw,runs,kit):
    b,g,e,v,_,k,_ = (runs[x] for x in RUNS)
    actors = b["images"]
    peer = unpack_zip(raw[OLD+"v05/"+REFERENCE])
    before,old,observed = (json.loads(raw[OLD+x+"/result.json"])["calls"] for x in ("v02","v03","v04"))
    results,canonical = {},{}
    history = []
    for mode,title in enumerate(("full","shared")):
        group = []
        req_bytes = res_bytes = launched = 0
        for j,family in enumerate(("digits","sum")):
            key = f"{family}-{mode}"
            epoch = 31+2*j+mode
            vals = reconstruct(peer,family,mode,epoch)
            state,images,outputs,records,returns = canonical[key] = vals
            left = partition(images)[0]
            right = partition(outputs)[0]
            require(left==old[family]["stdout"] and right==observed[family]["stdout"],"prior decision")
            draft = lines(752,len(state["bundle"]))+left
            check = lines(753,len(returns),24-len(returns))+right
            group.append(call(g,key,actors["draft"],lines(750,epoch),draft))
            require(g["states"][key]==dict(order=sha(state["order"])) and
                    g["states"][key+"-after"]==digests({s:state[s] for s in ("order","bundle")})
                    and e["states"][key]==v["states"][key]==digests(state),"handoff "+key)
            if not mode:
                history += [before[family],old[family],observed[family]]
            for i,rec in enumerate(records):
                if rec[5]:
                    group.append(call(e,f"{key}-{i:03}",sha(images[i]),answer=outputs[i].decode()))
                    if not mode:
                        history.extend([old[f"{family}-{i:03}"],observed[f"{family}-{i:03}"]])
            group.append(call(v,key,actors["check"],lines(751,epoch),check))
            cold = dict(order=state["order"],reply=state["reply"])
            cold.update({"draft.ints":lines(750,epoch).encode(),"check.ints":lines(751,epoch).encode()})
            kit.update({key+"/"+f:data for f,data in cold.items()})
            for role,out in (("draft",draft),("check",check)):
                call(k,key+"-"+role,actors[role],cold[role+".ints"].decode(),out)
                require(k["states"][key+"-"+role]==digests({**cold,**state}),"cold "+key)
            req_bytes += len(state["bundle"])
            res_bytes += len(state["reply"])
            launched += len(returns)
        results[title] = dict(**cost(group),issued=launched,inferred=48-launched,
                              bundle_bytes=req_bytes,reply_bytes=res_bytes)
    results["historical_rebind"] = cost(history)
    blob = raw[HERE+"v05/"+KIT]
    require(unpack_zip(blob)==kit and digests(kit)==k["files"] and sha(blob)==k["zip"],"cold archive")
    return results,canonical


def altered(base,key):
    # Derive the actual byte intervention from the independent Rebind units.
    subject = "sum-0" if key=="sameout" else "digits-1" if key=="shared" else "digits-0"
    orig,images,words,records,returns = base[subject]
    p,b,r = (orig[f] for f in ("order","bundle","reply"))
    first = returns[0]
    if key in ("reserve","missing"):
        return dict(order=p,bundle=b)
    if key=="purity":
        p = p[:4]+b"\0"+p[5:]
    if key=="mode":
        p = p[:3]+b"\1"+p[4:]
    if key=="other":
        b = base["sum-0"][0]["bundle"]
    if key=="truncpack":
        b = b[:-1]
    if key=="edit":
        # The original script used a reply offset in the request. It hit
        # byte 1 of source, not the position. Keep the mistake testable.
        at = 5+len(records[0])+7+1
        require(b[at]==ord("n"),"v04 misaddress")
        b = b[:at]+b"\2"+b[at+1:]
    if key=="short":
        r = r[:5]+b"".join(returns[:8])
    if key=="stale":
        r = r[:2]+bytes([30])+r[3:]
    seq = returns.copy()
    if key=="order":
        seq[0] = seq[1]
    if key=="alias":
        seq[0],seq[4] = seq[4],seq[0]
    if key=="source":
        seq[0] = first[:7]+seq[4][7:]
    if key=="image":
        seq[0] = first.replace(images[0],images[1])
    if key=="sameout":
        seq[1] = seq[1].replace(images[1],images[2])
    if key=="failed":
        seq[0] = records[0]+bytes([9,len(words[0])])+words[0]
    if key=="word":
        seq[0] = first[:-4]+b"023\n"
    if key=="more":
        r += b"\0"
    if key in ("one","shared","uniform"):
        for i in (range(0,24,4) if key=="uniform" else [0]):
            seq[i] = seq[i][:-4]+words[1]
    if seq!=returns:
        r = r[:5]+b"".join(seq)
    return dict(order=p,bundle=b,reply=r)


def challenges(d,base):
    reject = dict(reserve=(2,-1),epoch=(1,-1),purity=(1,-1),mode=(3,-1),other=(3,-1),
                  truncpack=(3,-1),edit=(3,-1),missing=(4,-1),short=(4,8),stale=(5,-1),
                  order=(5,0),alias=(5,0),source=(5,0),image=(5,0),sameout=(5,1),
                  failed=(6,0),word=(6,0),more=(8,-1),one=(7,4))
    reported = {}
    original = base["digits-0"][2]
    for key in (*reject,"shared","uniform","restore"):
        state = altered(base,key)
        require(digests(state)==d["states"][key],"intervention "+key)
        issue = key=="reserve"
        if key in reject:
            out = lines(754,*reject[key])
        else:
            issued = 4 if key=="shared" else 24
            values = original.copy()
            if key!="restore":
                for i in range(0,24,4):
                    values[i] = original[1]
            report,questions = partition(values)
            out = lines(753,issued,24-issued)+report
            original_report,original_questions = partition(original)
            reported[key] = dict(changed_logical_answers=sum(x!=y for x,y in zip(original,values)),
                                 same_five_reviews=questions==original_questions,
                                 same_partition=report==original_report,
                                 changed_in_issued=0 if key=="restore" else issued//4,questions=questions)
        call(d,key,d["images"]["draft" if issue else "check"],
             lines(750 if issue else 751,32 if key=="epoch" else state["order"][2]),out)
    for key in ("uniform","shared"):
        require(reported[key]["same_five_reviews"] and not reported[key]["same_partition"],"silent error")
    require(d["states"]["restore"]==digests(base["digits-0"][0]),"restore")
    return dict(rejected=len(reject),conditional=reported)


def evaluate(raw,runs):
    kit = build(raw,runs["b01"],runs["v05"])
    comparison,base = business(raw,runs,kit)
    comparison["challenges"] = challenges(runs["v04"],base)
    fields = runs["v06"]
    for tag,mode,i,column,new in (("position",0,1,2,2),("representative",1,4,4,1),("launch",1,4,5,1)):
        state,_,_,records,_ = base["digits-"+str(mode)]
        b = bytearray(state["bundle"])
        offset = 5+sum(map(len,records[:i]))+column
        require(b[offset]!=new,"field intervention")
        b[offset] = new
        require(fields["states"][tag]==digests({**state,"bundle":bytes(b)}),"field "+tag)
        call(fields,tag,fields["images"]["check"],lines(751,31+mode),lines(754,3,-1))
    comparison["field_rejections"] = list(fields["calls"])
    comparison["erratum"] = "v04/edit changed source offset 2707, not the intended declaration position at 2701. v06/position covers the missing case."
    return comparison


def check(raw):
    idx = json.loads(raw[INDEX])
    meta = raw["experiments/batchlink/contract.json"]
    runs = {n:json.loads(raw[HERE+n+"/result.json"]) for n in RUNS}
    require(idx["id"]==json.loads(meta)["id"]=="batchlink.win64@1" and idx["claims"]==CLAIMS
            and idx["platform"]=="Windows x64" and idx["failures"]=={},"identity")
    expected = {HERE+"inputs.zip",HERE+"records.zip",HERE+"v05/"+KIT,*(HERE+x+"/result.json" for x in RUNS)}
    for f,h in runs["v06"]["inputs"].items():
        path = ("experiments/batchlink/" if f.endswith((".ps1",".json")) else "batchlink/")+f
        expected.add(path)
        require(sha(raw[path])==h,"latest "+f)
    require(set(idx["sha256"])==expected and all(sha(raw[p]).lower()==v for p,v in idx["sha256"].items()),"inventory")
    snapshots = unpack_zip(raw[HERE+"inputs.zip"])
    require(set(snapshots)=={h+"/"+f for r in runs.values() for f,h in r["inputs"].items()}
            and all(sha(data)==p.split("/")[0] for p,data in snapshots.items()),"snapshots")
    records = unpack_zip(raw[HERE+"records.zip"])
    require(set(records)=={h for n in ("v03","v04","v06") for state in runs[n]["states"].values() for h in state.values()}
            and all(sha(v)==k for k,v in records.items()),"archive entries")
    prior = 0
    for name,num in zip(RUNS,(9,4,56,4,22,15,3),strict=True):
        r = runs[name]
        require(r["run"]==name and r["path"]=="" and r["priorCalls"]==prior and len(r["calls"])==num
                and r["ok"] is True and "failure" not in r and r["scratch_bytes"]>0,"batch "+name)
        require(r["images"]==({} if name=="v02" else runs["b01"]["images"])
                and len(set(runs["b01"]["images"].values()))==2,"images")
        require(all(runs["v06"]["inputs"][f]==h for f,h in r["inputs"].items())
                and runs["b01"]["inputs"].items()<=r["inputs"].items(),"changed")
        for c in r["calls"].values():
            require(c["exit"]==0 and not c["timeout"] and not c["stderr"] and 0<=c["wall_ms"]<=15000
                    and c["cpu_ms"]>=0 and sha(c["stdin"].encode())==c["stdin_sha"]
                    and sha(c["stdout"].encode())==c["stdout_sha"] and len(c["stdout"].encode())==c["size"],"stream")
        prior += num
    caps = json.loads(meta)["limits"]
    u = costs(runs)
    require(idx["usage"]==u and prior==u["calls"]<=caps["calls"]==124
            and u["elapsed_ms"]<=caps["elapsed_ms"]==180000 and caps["timeout_ms"]==15000
            and u["scratch_snapshot_bytes"]<=64*2**20==caps["scratch_mib"]*2**20
            and sum(len(raw[k]) for k in expected)<8*2**20==caps["evidence_mib"]*2**20,"budget")
    require(idx["comparison"]==evaluate(raw,runs),"analysis")
