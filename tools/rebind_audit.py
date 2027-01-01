"""Read-only reconstruction of Rebind from sources, binary bytes and real outputs."""
import json
from itertools import combinations, permutations

from pulse_audit import digests, sha
from tally_audit import unpack_zip
from splice_audit import PARENT, costs, lines

HERE = "docs/evidence/rebind/"
INDEX = HERE+"index.json"
RUNS = ("b01","v01","v02","v03","v04","v05")
CLAIMS = dict(wire=740, exhaustive_permutations=6, automatic_witness=True,
              generated_grammar=False, learned=False, independent_backend=False)
KIT = "CCL-Rebind-1.zip"


def require(ok, item):
    if not ok:
        raise ValueError("rebind "+item)


def call(r,tag,image,stdin="",stdout="",exit_code=0):
    c = r["calls"][tag]
    require((c["image"],c["stdin"],c["stdout"],c["exit"])==(image,stdin,stdout,exit_code),"call "+tag)


def trials(family):
    names = "xyz" if family=="digits" else "skp"
    original = [1,2,3] if family=="digits" else [2,2,2]
    for perm in permutations(names):
        expr = ("100*{}()+10*{}()+{}()" if family=="digits" else "{}()+{}()+{}()").format(*perm)
        for edit in [None,*names]:
            vals = original.copy()
            if edit:
                vals[perm.index(edit)] = 9
            src = "".join(f"fn {symbol}() -> I64:\n    return {v}\n" for symbol,v in zip(perm,vals,strict=True))
            src += f"fn main():\n    print({expr})\n"
            result = int("".join(map(str,vals))) if family=="digits" else sum(vals)
            yield src.encode(),lines(result).encode()


def partition(values,n=6):
    """Independently group by the visible information, then count disagreeing pairs."""
    perms = list(permutations(range(3)))[:n]
    observations = values[:n*4]
    ids = [observations.index(x) for x in observations]
    stream = [744,n,*ids]
    stats = {}
    for q,kind in enumerate(("first","second","third","any","ordinal")):
        outcomes = []
        for h,p in enumerate(perms):
            after = observations[4*h+1:4*h+4]
            outcomes.append(after[q] if q<3 else after if q==3 else after[p[0]])
        conflicts = []
        for mask in range(8):
            groups = {}
            for h,p in enumerate(perms):
                visible = tuple(p.index(k) for k in range(3) if (1<<k)&mask)
                groups.setdefault((observations[4*h],visible),[]).append(h)
            conflicts.append(sorted((a,b) for group in groups.values() for a,b in combinations(group,2)
                                    if outcomes[a]!=outcomes[b]))
        best = min((m for m,x in enumerate(conflicts) if not x),key=lambda m:(m.bit_count(),m)) if n==6 else -1
        left,right = conflicts[0][0] if conflicts[0] else (-1,-1)
        flag = 1 if left>=0 else 0 if n==6 else -1
        counts = list(map(len,conflicts))
        stream.extend((flag,left,right,*counts,best))
        stats[kind] = [flag,left,right,counts[0],best]
    return lines(*stream),stats


def evaluate(raw,runs):
    b,failed,g,c,e,k = (runs[x] for x in RUNS)
    old = json.loads(raw[PARENT+"result.json"])
    seed = unpack_zip(raw[PARENT+"CCL-Pulse-1.zip"])
    cc = old["station"]["ccl.exe"]
    actor = b["images"]["lab"]
    package = unpack_zip(raw[HERE+"v05/"+KIT])
    expected = {p:seed[p] for p in ("station.exe","source","prep/a","prep/plan")}
    expected["使用说明.txt"] = raw["rebind/使用说明.txt"]
    expected["lab/add/000"] = raw["rebind/search.cclng"]
    expected["lab/recipe"] = raw["rebind/lab.plan"]
    expected["lab/make.ints"] = lines(1,0,28).encode()
    require(expected["lab/recipe"].splitlines()==[b"2 2",b":- bump",b":- -",b"r sample 0",b"r item 24"],"read grants")
    for r in (b,k):
        for flag,tag in enumerate(("verify","build")):
            call(r,tag,sha(seed["station.exe"]),lines(flag),lines(3,2,*range(4,13)))
        call(r,"prep",cc)
        out = lines(int.from_bytes(seed["source"][4:7],"little"),len(expected["lab/add/000"]),len(expected["lab/recipe"]))
        call(r,"lab-make",old["loader"],lines(1,0,28),out)
        if r is b:
            call(r,"lab-check",old["loader"],lines(0,0,28),out)
        call(r,"lab-build",cc)
    require(b["images"]==k["images"],"cold image")
    call(failed,"absent",actor,lines(741,6),exit_code=9)
    call(g,"absent",actor,lines(741,6),lines(745))
    call(g,"invalid",actor,lines(742,7),lines(745))

    totals = {}
    for family in ("digits","sum"):
        start = family+"/"
        expected[start+"sample"] = raw["rebind/"+family+".cclng"]
        for sub,op in (("generate",740),("binary/read",741),("reply/read",742)):
            expected[start+sub+".ints"] = lines(op,6).encode()
        wire = [743]
        units,artifacts,outputs = {},{},{}
        for i,(source,answer) in enumerate(trials(family)):
            f = f"{i:03d}"
            tag = family+"-"+f
            units[f+"/a"] = source
            wire.extend([len(source),*source])
            expected[start+"units/"+f+"/a"] = source
            expected[start+"units/"+f+"/plan"] = b"0?1\n"
            name = "item/"+f
            path = start+"binary/"+name
            image = package[path]
            expected[path] = artifacts[name] = image
            expected[start+"reply/"+name] = outputs[name] = answer
            call(c,tag,cc)
            call(e,tag,sha(image),stdout=answer.decode())
        require(units["000/a"]==expected[start+"sample"] and digests(units)==g["states"][family]
                and digests(artifacts)==c["states"][family] and digests(outputs)==e["states"][family],"handoff "+family)
        call(g,family,actor,lines(740,6),lines(*wire))
        images = list(artifacts.values())
        cut,partial = partition(images,2)
        require(partial["first"][0]==-1 and partial["any"][0]==1,"cut")
        call(c,family+"-cut",actor,lines(741,2),cut)
        row = {}
        for r,op,items,kind in ((c,741,images,"binary"),(e,742,list(outputs.values()),"reply")):
            require(len(set(items[::4]))==1,"original equality")
            report,summary = partition(items)
            call(r,family,actor,lines(op,6),report)
            require(summary["ordinal"]==[0,-1,-1,0,0],"ordinal")
            row[kind] = dict(classes=len(set(items)),questions=summary)
        first = row["binary"]["questions"]["first"]
        require(first[0]==1 and row["binary"]["questions"]["any"][3:]==[15,3],"image witness")
        for h in first[1:3]:
            for op in (0,1):
                call(k,f"{family}-{4*h+op:03d}",cc)
        row["first_pair_outputs"] = [[int(outputs[f"item/{4*h+op:03d}"]) for op in (0,1)] for h in first[1:3]]
        totals[family] = row
    require(expected==package and digests(expected)==k["files"] and sha(raw[HERE+"v05/"+KIT])==k["zip"],"archive")
    return totals


def usage(runs):
    # The first failed batch has an empty scratch directory (PowerShell sum = null).
    return costs({k:{**v,"scratch_bytes":v["scratch_bytes"] or 0} for k,v in runs.items()})


def check(raw):
    idx = json.loads(raw[INDEX])
    meta = raw["experiments/rebind/contract.json"]
    runs = {x:json.loads(raw[HERE+x+"/result.json"]) for x in RUNS}
    require(idx["id"]==json.loads(meta)["id"]=="rebind.win64@1" and idx["claims"]==CLAIMS
            and idx["platform"]=="Windows x64" and idx["failures"]=={"v01":"absent exit 9"},"index")
    snapshots = unpack_zip(raw[HERE+"inputs.zip"])
    expected = {HERE+"inputs.zip",HERE+"v05/"+KIT,*(HERE+x+"/result.json" for x in RUNS)}
    for f,h in runs["v05"]["inputs"].items():
        path = ("experiments/rebind/" if f.endswith((".ps1",".json")) else "rebind/")+f
        expected.add(path)
        require(sha(raw[path])==h,"latest "+f)
    require(set(idx["sha256"])==expected and all(sha(raw[p]).lower()==v for p,v in idx["sha256"].items()),"inventory")
    require(set(snapshots)=={h+"/"+f for r in runs.values() for f,h in r["inputs"].items()}
            and all(sha(data)==p.split("/")[0] for p,data in snapshots.items()),"snapshots")
    prior = 0
    for name,num in zip(RUNS,(6,1,4,52,50,13),strict=True):
        r = runs[name]
        require(r["run"]==name and r["path"]=="" and r["priorCalls"]==prior and len(r["calls"])==num
                and r["ok"]==(name!="v01") and r.get("failure")==idx["failures"].get(name)
                and (r["scratch_bytes"] is None)==(name=="v01"),"batch "+name)
        for f,h in runs["b01"]["inputs"].items():
            require(r["inputs"][f]==h,"native or contract change")
        for c in r["calls"].values():
            require(not c["timeout"] and not c["stderr"] and 0<=c["wall_ms"]<=15000 and c["cpu_ms"]>=0
                    and sha(c["stdin"].encode())==c["stdin_sha"] and sha(c["stdout"].encode())==c["stdout_sha"]
                    and len(c["stdout"].encode())==c["size"],"wire")
        prior += num
    caps = json.loads(meta)["limits"]
    u = usage(runs)
    require(idx["usage"]==u and prior==u["calls"]<=caps["calls"]==138
            and u["elapsed_ms"]<=caps["elapsed_ms"]==150000 and caps["timeout_ms"]==15000
            and u["scratch_snapshot_bytes"]<=48*2**20==caps["scratch_mib"]*2**20
            and sum(len(raw[k]) for k in expected)<6*2**20==caps["evidence_mib"]*2**20,"budget")
    require(idx["comparison"]==evaluate(raw,runs),"analysis")
