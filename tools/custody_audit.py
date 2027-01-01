"""Custody 1. Offline reconstruction from permutations and the closed owner kit."""
import json

from pulse_audit import digests, sha
from tally_audit import unpack_zip
from splice_audit import PARENT, costs, lines
from rebind_audit import HERE as OLD, KIT as REFERENCE, trials, partition
from batchlink_audit import HERE as PRIOR, reconstruct, cost, altered

HERE = "docs/evidence/custody/"
INDEX = HERE+"index.json"
KIT = "CCL-Custody-1.zip"
RUNS = ("b01","b02","v01","v02","v03","v04","v05")
CLAIMS = dict(wire=760, read_only=True, external_execution=True, source_recalculation=True,
              owner_authentication=False, execution_proof=False, independent_backend=False, learned=False)


def require(ok, why):
    if not ok:
        raise ValueError("custody "+why)


def call(run, key, image, request="", answer=""):
    c = run["calls"][key]
    require((c["image"],c["stdin"],c["stdout"])==(image,request,answer),"wire "+key)
    return c


def gate(run, key, state, epoch, answer, op=760):
    require(run["states"][key]==digests(state),"state "+key)
    return call(run,key,run["images"]["gate"],lines(op,epoch),answer)


def build(raw, runs):
    seed = unpack_zip(raw[PARENT+"CCL-Pulse-1.zip"])
    prior = json.loads(raw[PARENT+"result.json"])
    cc = prior["station"]["ccl.exe"]
    kit = {p:seed[p] for p in ("source","station.exe","prep/a","prep/plan")}
    kit["使用说明.txt"] = raw["custody/使用说明.txt"]
    plan = raw["custody/gate.plan"]
    require(plan.splitlines()==[b"2 7",b":- bump",b":- generate",b":changes main",b":same locate",
            b":decimal judge",b":- -",b":- -",b"r policy 0",b"r bundle 0",b"r src 24",b"r image 24",
            b"r start 24",b"r done 24",b"r old 0",b"r probe 0"],"read grants")
    core = raw["custody/gate.cclng"]
    previous = core.replace(b"let prior = obs[rep]\n                set(mut obs,i,prior)",b"set(mut obs,i,obs[rep])")
    require(previous!=core and sha(previous)==runs["b01"]["inputs"]["gate.cclng"],"build fix")
    for tag in ("b01","b02","v05"):
        run = runs[tag]
        for flag,name in enumerate(("verify","build")):
            call(run,name,sha(seed["station.exe"]),lines(flag),lines(3,2,*range(4,13)))
        call(run,"prep",cc)
        chunks = [raw["rebind/search.cclng"],raw["batchlink/chain.cclng"],raw["custody/eval.cclng"],
                  previous if tag=="b01" else core]
        for i,data in enumerate(chunks):
            kit[f"gate/add/{i:03}"] = data
        ids = (0,28,28,29,29,30,31)
        kit["gate/recipe"] = plan
        kit["gate/make.ints"] = lines(1,*ids).encode()
        out = lines(int.from_bytes(seed["source"][4:7],"little"),len(chunks[0]),len(chunks[0]),
                    len(chunks[1]),len(chunks[1]),len(chunks[2]),len(chunks[3]),len(plan))
        call(run,"gate-make",prior["loader"],lines(1,*ids),out)
        if tag!="v05":
            call(run,"gate-check",prior["loader"],lines(0,*ids),out)
        call(run,"gate-build",cc)
    return kit


def checked(words,n,code=762):
    return lines(code,n,24-n,*map(int,words))+partition(words)[0]


def preflight(raw, r, base, frames):
    probes = json.loads(raw["experiments/custody/probes.json"])
    expected = dict(precedence=3+12*7+4,order=17*17+4*2+1,zero=2,unknown=None,collision=None,
                    leading=None,overflow=None,extra=None,negative=None)
    require({k:v for k,(_,v) in probes.items()}==expected,"probes")
    for key,(src,value) in probes.items():
        gate(r,key,dict(probe=src.encode()),0,lines(769,value) if value is not None else lines(764,6,-1),768)
    attacks = json.loads(raw[PRIOR+"v04/result.json"])["states"]
    for key,reason,i in (("one",10,0),("uniform",10,0),("shared",10,0),("alias",11,0),
                         ("short",11,8),("sameout",11,1)):
        name = "sum-0" if key=="sameout" else "digits-1" if key=="shared" else "digits-0"
        d = frames[name]
        original = altered(base,key)
        require(digests(original)==attacks[key],"old case "+key)
        gate(r,"old-"+key,dict(d,old=original["reply"]),d["policy"][2],lines(764,reason,i),763)


def refusals(r, frame, base):
    faults = dict(late=(1,-1),purity=(1,-1),denied=(2,23),budget=(2,-1),truncate=(4,23),
                  source=(4,4),image=(5,23),target=(4,0),alias=(5,4),launch=(5,4),orphan=(7,0),
                  unresolved=(8,2),stale=(7,1),badexit=(9,0),malformed=(9,0),duplicate=(7,4))
    for key,reason in faults.items():
        d = frame.copy()
        p,b = bytearray(d["policy"]),bytearray(d["bundle"])
        if key=="purity":
            p[4] = 0
        if key=="denied":
            p[-1] = 0
        if key=="budget":
            p[5] = 3
        if key=="truncate":
            b.pop()
        if key=="source":
            d["src/004"] = d["src/000"]
        if key=="image":
            d["image/023"] = next(d[k] for k in ("image/001","image/000") if d[k]!=d["image/023"])
        if key=="target":
            b[7] = 1
        if key in ("alias","launch"):
            offset = 5+sum(map(len,base["digits-1"][3][:4]))
            b[offset+(4 if key=="alias" else 5)] = 1
        if key in ("badexit","malformed"):
            d["start/000"] = bytes([32,0])
        if key in ("badexit","malformed","orphan"):
            d["done/000"] = bytes([32,0,9 if key=="badexit" else 0])+(b"0123\n" if key=="malformed" else b"123\n")
        if key in ("unresolved","stale","duplicate"):
            i = dict(unresolved=2,stale=1,duplicate=4)[key]
            d[f"start/{i:03}"] = bytes([31 if key=="stale" else 32,i])
        d.update(policy=bytes(p),bundle=bytes(b))
        require(d!=frame or key=="late","empty intervention")
        gate(r,key,d,31 if key=="late" else 32,lines(764,*reason))


def changes(r, base, final):
    faults = dict(single=(10,0),uniform=(10,0),shared=(10,0),swapped=(7,0),
                  duplicate=(7,4),held=(8,1),changed=(5,4))
    for key in (*faults,"synthetic","coherent"):
        mode = int(key not in ("single","uniform","swapped"))
        name = "digits-"+str(mode)
        d = final[name].copy()
        _,_,values,records,_ = base[name]
        words = values.copy()
        rows = records.copy()
        if key in ("single","shared","changed","coherent","uniform"):
            for i in range(0,24,4) if key=="uniform" else (0,):
                d[f"done/{i:03}"] = bytes([31+mode,i,0])+b"923\n"
        if key=="swapped":
            d["done/000"] = d["done/004"]
        if key=="duplicate":
            d["start/004"] = bytes([32,4])
        if key=="held":
            del d["done/001"]
        if key in ("changed","coherent"):
            for i in range(0,24,4) if key=="coherent" else (0,):
                path = f"src/{i:03}"
                src = d[path] = d[path].replace(b"100*",b"900*")
                rows[i] = rows[i][:7]+src+rows[i][7+len(src):]
                words[i] = b"923\n"
            d["bundle"] = d["bundle"][:5]+b"".join(rows)
        answer = lines(764,*faults[key]) if key in faults else checked(words,4)
        gate(r,key,d,31+mode,answer)
    return dict(rejected=list(faults),synthetic_matches_live=True,
                coherent_wrong=sum(a!=b for a,b in zip(words,values,strict=True)))


def cold(raw, runs, kit):
    k = runs["v05"]
    archive = unpack_zip(raw[HERE+"records.zip"])
    for key,stage,tag in (("derived","v01","digits-1-eval"),("ready","v03","digits-1-plan"),
                          ("blocked","v04","held"),("checked","v03","digits-1-end"),
                          ("wrong","v01","old-shared"),("coherent","v04","coherent")):
        prev = runs[stage]
        c = prev["calls"][tag]
        files = {path:archive[h] for path,h in prev["states"][tag].items()}
        files["read.ints"] = c["stdin"].encode()
        kit.update({key+"/"+f:v for f,v in files.items()})
        require(digests(files)==k["states"][key],"cold state "+key)
        call(k,key,k["images"]["gate"],c["stdin"],c["stdout"])
    blob = raw[HERE+"v05/"+KIT]
    require(unpack_zip(blob)==kit and digests(kit)==k["files"] and sha(blob)==k["zip"],"cold kit")


def evaluate(raw, runs):
    kit = build(raw,runs)
    peer = unpack_zip(raw[OLD+"v05/"+REFERENCE])
    history = json.loads(raw[PRIOR+"v03/result.json"])
    v,live = runs["v01"],runs["v03"]
    result,base,frames,final = {},{},{},{}
    for mode,title in enumerate(("full","shared")):
        group,derived = [],[]
        size = prior = launched = 0
        for j,family in enumerate(("digits","sum")):
            key = f"{family}-{mode}"
            epoch = 31+2*j+mode
            state,images,outputs,rows,returns = base[key] = reconstruct(peer,family,mode,epoch)
            require(digests(state)==history["states"][key],"parent "+key)
            n = len(returns)
            require(n==(4 if mode else 24),"count "+key)
            d = dict(policy=bytes([76,1,epoch,mode,1,n]+[1]*24),bundle=state["bundle"])
            for i,(src,word) in enumerate(trials(family)):
                d[f"src/{i:03}"] = src
                d[f"image/{i:03}"] = images[i]
                require(word==outputs[i],"calculation")
            frames[key] = d.copy()
            derived.append(gate(v,key+"-eval",d,epoch,lines(767,*map(int,outputs)),766))
            gate(v,key+"-replay",dict(d,old=state["reply"]),epoch,checked(outputs,n,765),763)
            ids = [i for i,row in enumerate(rows) if row[5]]
            group.append(gate(live,key+"-plan",d,epoch,lines(761,n,*ids)))
            for i in ids:
                tag = f"{i:03}"
                group.append(call(live,key+"-"+tag,sha(images[i]),answer=outputs[i].decode()))
                d["start/"+tag] = bytes([epoch,i])
                if key=="digits-1" and i==1:
                    gate(live,"blocked",d,epoch,lines(764,8,1))
                d["done/"+tag] = bytes([epoch,i,0])+outputs[i]
                if key=="digits-1" and i<2:
                    gate(live,"partial" if not i else "resumed",d,epoch,lines(761,3-i,*ids[i+1:]))
                size += 5+len(outputs[i])
            group.append(gate(live,key+"-end",d,epoch,checked(outputs,n)))
            final[key] = d
            launched += n
            prior += len(state["reply"])
        result[title] = dict(**cost(group),issued=launched,reused=48-launched,record_bytes=size,
                             historical_reply_bytes=prior,source_only=cost(derived))
    require(live["duplicateRejected"] is True,"reservation")
    result["restart_checks"] = cost([live["calls"][k] for k in ("partial","blocked","resumed")])
    preflight(raw,v,base,frames)
    refusals(runs["v02"],frames["digits-1"],base)
    result["challenges"] = changes(runs["v04"],base,final)
    cold(raw,runs,kit)
    return result


def check(raw):
    idx = json.loads(raw[INDEX])
    meta = json.loads(raw["experiments/custody/contract.json"])
    runs = {n:json.loads(raw[HERE+n+"/result.json"]) for n in RUNS}
    require(idx["id"]==meta["id"]=="custody.win64@1" and idx["claims"]==CLAIMS
            and idx["platform"]=="Windows x64" and idx["failures"]=={"b01":"gate-build exit 2"},"identity")
    expected = {HERE+"inputs.zip",HERE+"records.zip",HERE+"v05/"+KIT,*(HERE+x+"/result.json" for x in RUNS)}
    current = runs["v05"]["inputs"]
    for f,h in current.items():
        path = ("experiments/custody/" if f.endswith((".ps1",".json")) else "custody/")+f
        expected.add(path)
        require(sha(raw[path])==h,"latest "+f)
    require(set(idx["sha256"])==expected and all(sha(raw[p]).lower()==v for p,v in idx["sha256"].items()),"inventory")
    snapshots = unpack_zip(raw[HERE+"inputs.zip"])
    require(set(snapshots)=={h+"/"+f for r in runs.values() for f,h in r["inputs"].items()}
            and all(sha(data)==p.split("/")[0] for p,data in snapshots.items()),"snapshots")
    records = unpack_zip(raw[HERE+"records.zip"])
    require(set(records)=={h for n in RUNS[:-1] for d in runs[n]["states"].values() for h in d.values()}
            and all(sha(v)==k for k,v in records.items()),"archive entries")
    prior = 0
    actor = runs["b02"]["images"]
    require(set(actor)=={"gate"} and len(actor["gate"])==64,"actor")
    for tag,count,num in zip(RUNS,(6,6,23,16,67,9,11),(0,0,23,16,11,9,6),strict=True):
        r = runs[tag]
        failed = tag=="b01"
        require(r["run"]==tag and r["path"]=="" and r["os"].startswith("Microsoft Windows NT ")
                and r["priorCalls"]==prior and len(r["calls"])==count and len(r["states"])==num
                and r["ok"] is (not failed) and r.get("failure")==idx["failures"].get(tag)
                and r["scratch_bytes"]>0 and r["wall_ms"]>0,"batch "+tag)
        require(r["images"]==({} if failed else actor) and "contract.json" in r["inputs"]
                and all(current[f]==h or (failed and f=="gate.cclng") for f,h in r["inputs"].items()),"version")
        for key,c in r["calls"].items():
            require(c["exit"]==(2 if failed and key=="gate-build" else 0) and not c["timeout"]
                    and not c["stderr"] and 0<=c["wall_ms"]<=15000 and c["cpu_ms"]>=0
                    and sha(c["stdin"].encode())==c["stdin_sha"] and sha(c["stdout"].encode())==c["stdout_sha"]
                    and len(c["stdout"].encode())==c["size"],"stream "+key)
        prior += count
    caps = meta["limits"]
    u = costs(runs)
    require(idx["usage"]==u and prior==u["calls"]<=caps["calls"]==146
            and u["elapsed_ms"]<=caps["elapsed_ms"]==180000 and caps["timeout_ms"]==15000
            and u["scratch_snapshot_bytes"]<=64*2**20==caps["scratch_mib"]*2**20
            and sum(len(raw[k]) for k in expected)<8*2**20==caps["evidence_mib"]*2**20,"budget")
    require(idx["comparison"]==evaluate(raw,runs),"analysis")
