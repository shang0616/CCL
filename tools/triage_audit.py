"""Offline Triage review. No native calls. Rebuild source cuts and walk evidence independently."""
import json
import re
from fractions import Fraction
from functools import lru_cache
from itertools import combinations

from pulse_audit import digests, sha
from tally_audit import unpack_zip
from splice_audit import BUILDER, PARENT, costs, decode, lines

HERE = "docs/evidence/triage/"
INDEX = HERE+"index.json"
RUNS = ("b01","v01","b02","v02","v03","v04","v05","v06")
CLAIMS = dict(wire=690, simulated=True, learned=False, automatic_repair=False,
              independent_compiler=False, authenticated_roots=False)
PROFILES = ((0,1,2,3,4,6,7,8,9),(0,1,3,6,7,9,10),(0,1,2,3,4,5,7,8,11))
PLANS = ("tally/live.plan","tally/meter.plan","pulse/dialog.plan")
EDITS = [(0,"high>7",6),(1,"v>64",63),(2,"return 1",0),(3,"count<=320",319),
         (4,"words<=2644",2643),(5,"n<240",239),(6,"x<=1000000008",1000000007),
         (7,"i-start>=6",5),(8,"d[1]>8",7),(9,"size>=60",61),(10,"q<=8",7),
         (11,"n==240",239),(9,"lines<32",23)]


def require(ok,what):
    if not ok:
        raise ValueError("triage "+what)


def port(name,i):
    return f"{name}/{i:03}"


def call(r,k,image,req="",ans="",rc=0):
    c = r["calls"][k]
    require((c["image"],c["stdin"],c["stdout"],c["exit"])==(image,req,ans,rc),r["run"]+" "+k)
    return c


def projects(raw,units,gold,change=-1,reverse=False):
    current = list(units)
    if change>=0:
        u,pattern,repl = EDITS[change]
        old = pattern.encode()
        require(current[u].count(old)==1,"single literal")
        current[u] = current[u].replace(old,re.sub(rb"[0-9]+$",str(repl).encode(),old))
    order = list(reversed(range(12))) if reverse else list(range(12))
    d = {"permit":bytes([69,1,9,3,12,12]+[2]*12)}
    for i,k in enumerate(order):
        d[port("copy",k)],d[port("now",k)] = units[i],current[i]
    for j,ids in enumerate(PROFILES):
        d[port("job",j)] = bytes([len(ids),*(order[i] for i in ids)])+raw[PLANS[j]]
        d[port("gold",j)] = gold[j]
    return d


def trail(case):
    # Independent sparse description, absent entries mean no evidence and no successor.
    if case<4:
        edges = ({0:(0,4),1:(0,4),4:(0,6),6:(1,16)},
                 {2:(0,4),3:(0,5),4:(0,7),5:(1,7),7:(2,16)})
        queries = [(0,0),(1,0),(2,1),(3,1)]
    else:
        edges = ({0:(1,16),1:(2,0),2:(0,0),5:(1,1),6:(0,2)},
                 {3:(0,7),4:(0,1),6:(0,3),7:(1,16)})
        queries = [(5,0),(6,0),(6,1),(4,1)]
    changes = ({4:(1,16)},{7:(2,1)},{2:(3,5)},{0:(0,2),5:(2,0)},
               {1:(0,0)},{6:(3,1)},{0:(0,2),4:(2,1)},{3:(2,3)})[case]
    d = {"permit":bytes([69,1,9,4,8,8]+[2]*8)}
    for i in range(8):
        row = bytearray(sum((e.get(i,(0,16)) for e in edges),()))
        d[port("copy",i)] = bytes(row)
        if i in changes:
            p,value = changes[i]
            row[p] = value
        d[port("now",i)] = bytes(row)
    for j,(node,lane) in enumerate(queries):
        d[port("job",j)] = bytes([node,lane])
        bits = 0
        while node!=16:
            value,node = edges[lane].get(node,(0,16))
            bits |= value
        d[port("gold",j)] = bytes([bits&1,bits>>1])
    return d


@lru_cache(maxsize=256)
def cut(data,bounds):
    starts = {m[1]:m.start() for m in re.finditer(rb"^fn (\w+)\(",data,re.MULTILINE)}
    lo,hi = bounds[1:].split()
    return 0 if lo==b"-" else starts[lo],len(data) if hi==b"-" else starts[hi]


def observe(d,kind,swaps=()):
    def source(i):
        return d[port("copy" if i in swaps else "now",i)]
    failures,spans,trace = set(),[],[]
    for j in range(d["permit"][3]):
        q,g = d[port("job",j)],d[port("gold",j)]
        used = {}
        if kind=="build":
            # All interventions change a single integer literal. The native backend
            # emits constants even in uncalled functions. Predict a mismatch from
            # selected text only in this family, never for arbitrary source changes.
            bad = False
            for i,b in zip(q[1:q[0]+1],q[q[0]+1:].splitlines()[1:]):
                v,ref = source(i),d[port("copy",i)]
                lo,hi = used[i] = cut(v,b)
                a,z = cut(ref,b)
                bad |= v[lo:hi]!=ref[a:z]
            trace.append(len(g))
        else:
            node,lane = q
            sign = 0
            while node<16 and sign!=3:
                require(node not in used,"cycle")
                p = 2*lane
                used[node] = (p,p+2)
                value,node = source(node)[p:p+2]
                sign |= value
            actual = bytes((sign&1,sign>>1))
            bad = actual!=g
            trace.extend([2,*actual])
        if bad:
            failures.add(j)
        spans.append(used)
        trace.append(int(bad))
        for i in range(16):
            trace.extend(used.get(i,(0,0)))
    return failures,spans,trace


def ranks(d,spans,fail,policy):
    scores = {}
    for i,root in enumerate(d["permit"][6:]):
        if root!=2 or not fail:
            continue
        cover = {j:row[i] for j,row in enumerate(spans) if i in row}
        if policy<2:
            s = int(policy==0 or bool(fail.intersection(cover)))
        else:
            groups = [set(cover)]
            if policy==3:
                # Split intervals into disjoint cells instead of testing CCL's endpoints.
                knots = sorted({p for v in cover.values() for p in v})
                groups = [{j for j,(a,b) in cover.items() if a<=l and h<=b}
                          for l,h in zip(knots,knots[1:])]
            s = max((Fraction(len(fail&group)**2,len(group)) for group in groups if group),default=0)
        if s:
            scores[i] = s
    return scores


def expected(d,kind,policy,quota,epoch=9):
    if d["permit"][2]!=epoch or quota>d["permit"][5]:
        return "693\n",None
    fail,spans,trace = observe(d,kind)
    scores = ranks(d,spans,fail,policy)
    picks = sorted(scores,key=lambda i:(-scores[i],i))[:quota]
    swaps = set()
    ref_bytes = 0
    for i in picks:
        src,ref = d[port("now",i)],d.get(port("copy",i))
        if ref and ref!=src:
            swaps.add(i)
        ref_bytes += len(ref or b"")
        trace.extend([i,len(src),len(ref) if ref else -1,0 if not ref else 1+(i in swaps)])
    trace.extend([-1,int(bool(swaps))])
    residual = fail
    reread = 0
    if swaps:
        residual,reads,updated = observe(d,kind,swaps)
        reread = sum(len(d[port("copy",i)]) for row in reads for i in row if i in swaps)
        trace.extend([*updated,len(residual)])
    # Exact uniform tie average over the last partially selected group.
    alternatives = [picks]
    if picks and policy>=2:
        cutoff = scores[picks[-1]]
        top = [i for i,s in scores.items() if s>cutoff]
        ties = [i for i,s in scores.items() if s==cutoff]
        alternatives = [top+list(t) for t in combinations(ties,len(picks)-len(top))]
    good = sum(not observe(d,kind,[i for i in x if port("copy",i) in d])[0] for x in alternatives)
    metrics = dict(n=1,restored=int(not residual),left=len(residual),new_errors=len(residual-fail),
                   reads=len(picks),unchanged=len(picks)-len(swaps),ref_bytes=ref_bytes,reread_bytes=reread,
                   tie_expected=Fraction(good,len(alternatives)))
    return lines(691,epoch,policy,quota,*trace),metrics


def check_cases(r,kind,worlds):
    require(set(r["states"])==set(worlds),"scenarios")
    table = {}
    for name,(d,modes) in worlds.items():
        require(digests(d)==r["states"][name],"fixtures "+name)
        for m in modes:
            policy = m%4
            quota = d["permit"][4] if m==4 else 9 if name=="over" else 2
            epoch = 8 if name=="stale" else 9
            ans,row = expected(d,kind,policy,quota,epoch)
            c = call(r,name+"-"+str(m),r["images"][kind],lines(690,epoch,policy,quota),ans)
            require(c["unchanged"] is True,"writes")
            if r["run"] in ("v03","v04"):
                row.update(cpu_ms=c["cpu_ms"],wall_ms=c["wall_ms"])
                acc = table.setdefault(str(m),{})
                for key,v in row.items():
                    acc[key] = acc.get(key,0)+v
    for acc in table.values():
        acc["tie_expected"] = str(acc["tie_expected"])
    return table


def build(raw,snapshots,r,seed,base,parts):
    for flag,key in enumerate(("verify","build")):
        call(r,key,sha(seed["station.exe"]),lines(flag),lines(3,2,*range(4,13)))
    cc = base["station"]["ccl.exe"]
    call(r,"prep",cc)
    for kind,ids in (("build",BUILDER),("trail",(0,28,29))):
        def src(file):
            return snapshots[r["inputs"][file]+"/"+file]
        more = [src(kind+".cclng"),src("choose.cclng")]
        recipe = src(kind+".plan")
        require(recipe.splitlines()[len(ids)+1:]==[b"r permit 0",b"r job 4",b"r gold 4",b"r now 16",b"r copy 16"],"ports")
        selected = [parts[x] if x<28 else more[x-28] for x in ids]
        answer = lines(*map(len,selected),len(recipe))
        call(r,kind+"-make",base["loader"],lines(1,*ids),answer)
        if r["run"]!="v06":
            call(r,kind+"-check",base["loader"],lines(0,*ids),answer)
        call(r,kind+"-build",cc)


def control(r,base,raw,units,gold):
    require(list(map(decode,r["gold"]))==gold,"gold")
    for j,ids in enumerate(PROFILES):
        files = {chr(97+k):units[u] for k,u in enumerate(ids)}
        files["plan"] = raw[PLANS[j]]
        name = "stock"+str(j)
        require(digests(files)==r["states"][name+"-before"],"stock inputs")
        call(r,name,base["station"]["ccl.exe"])
        files["linked.exe"] = gold[j]
        require(digests(files)==r["states"][name],"stock results")
    d = projects(raw,units,gold)
    require(r["states"]["original"]==digests(d),"clean")
    failed = r["run"]=="v01"
    c = call(r,"original-3",r["images"]["build"],lines(690,9,3,2),
             "" if failed else expected(d,"build",3,2)[0],2 if failed else 0)
    require(failed or c["unchanged"],"baseline state")


def cold(raw,r,seed,parts,worlds):
    blob = raw[HERE+"v06/CCL-Triage-1.zip"]
    files = {p:seed[p] for p in ("station.exe","source","prep/a","prep/plan")}
    files["使用说明.txt"] = raw["triage/使用说明.txt"]
    for kind,d in worlds.items():
        ids = BUILDER if kind=="build" else (0,28,29)
        pkg = {**d,"add/000":raw["triage/"+kind+".cclng"],"add/001":raw["triage/choose.cclng"],
               "recipe":raw["triage/"+kind+".plan"],"make.ints":lines(1,*ids).encode(),
               "query.ints":lines(690,9,3,2).encode()}
        files.update({kind+"/"+k:v for k,v in pkg.items()})
        state = {**pkg,"source":seed["source"],"plan":pkg["recipe"]}
        for i,k in enumerate(ids):
            state[chr(97+i)] = parts[k] if k<28 else pkg[port("add",k-28)]
        hashes = {**digests(state),"linked.exe":r["images"][kind]}
        require(hashes==r["states"][kind+"-before"]==r["states"][kind+"-after"],"demo")
        call(r,kind+"-demo",r["images"][kind],lines(690,9,3,2),expected(d,kind,3,2)[0])
    require(sha(blob)==r["zip"] and unpack_zip(blob)==files and r["files"]==digests(files),"kit")


def evaluate(raw,runs):
    seed = unpack_zip(raw[PARENT+"CCL-Pulse-1.zip"])
    base = json.loads(raw[PARENT+"result.json"])
    parts = []
    p = 88
    for i in range(4,88,3):
        end = p+int.from_bytes(seed["source"][i:i+3],"little")
        parts.append(seed["source"][p:end])
        p = end
    units = [parts[k] for k in (7,8,10,11,13,14)]
    units.extend(raw[f+".cclng"] for f in ("tally/offset","pulse/events","pulse/loop","tally/main","tally/meter","pulse/dialog"))
    refs = json.loads(raw["docs/evidence/tally/v06/result.json"])["images"]
    gold = list(map(decode,runs["v02"]["gold"]))
    require(list(map(sha,gold))==[refs["live"],refs["meter"],base["dialog"]],"known products")
    snapshots = unpack_zip(raw[HERE+"inputs.zip"])
    require(set(snapshots)=={h+"/"+f for r in runs.values() for f,h in r["inputs"].items()}
            and all(sha(v)==k.split("/")[0] for k,v in snapshots.items()),"inputs")
    for key,h in runs["v06"]["inputs"].items():
        require(any(sha(raw[k])==h for k in ("triage/"+key,"experiments/triage/"+key) if k in raw),"latest snapshot")
    for label in ("b01","b02","v06"):
        build(raw,snapshots,runs[label],seed,base,parts)
    for label in ("v01","v02"):
        control(runs[label],base,raw,units,gold)
    pairs = {f"unit{i}-r{v}":(projects(raw,units,gold,i,v),range(5-v)) for i in range(13) for v in (0,1)}
    stories = {"trail"+str(i):(trail(i),range(5)) for i in range(8)}
    edge = {n:(trail(3 if n=="blocked" else 0),[4 if n=="blocked" else 2])
            for n in ("missing","blocked","wrong","stale","over","silent")}
    edge["missing"][0].pop("copy/004")
    edge["blocked"][0]["permit"] = bytes([69,1,9,4,8,8,0,2,2,2,2,1,2,2])
    edge["wrong"][0]["copy/004"] = edge["wrong"][0]["now/004"]
    edge["silent"][0].update({"gold/000":bytes(2),"gold/001":bytes(2)})
    check_cases(runs["v05"],"trail",edge)
    cold(raw,runs["v06"],seed,parts,{"build":pairs["unit12-r0"][0],"trail":stories["trail6"][0]})
    # Retrospective upper bound only for selectors with the same observation.
    # The subscript of a changed source is hidden. Count how many cases each
    # possible pair of checks resolves within a group, without using source bytes
    # in the grouping. The result does not bound strategies with new tests.
    buckets = {}
    for name,(d,_) in pairs.items():
        bad,spans,trace = observe(d,"build")
        buckets.setdefault((name[-1],tuple(trace)),[]).append(d)
    ceiling = sum(max(sum(not observe(d,"build",choice)[0] for d in bucket)
                      for choice in combinations(range(12),2)) for bucket in buckets.values())
    return {"build":check_cases(runs["v03"],"build",pairs),"trail":check_cases(runs["v04"],"trail",stories),
            "posthoc_build":{"presentations":len(pairs),"groups":len(buckets),"best_fixed_pair_per_group":ceiling}}


def check(raw):
    idx = json.loads(raw[INDEX])
    meta = raw["experiments/triage/contract.json"]
    runs = {k:json.loads(raw[HERE+k+"/result.json"]) for k in RUNS}
    require(idx["id"]==json.loads(meta)["id"]=="triage.win64@1" and idx["claims"]==CLAIMS
            and idx["platform"]=="Windows x64" and idx["failures"]=={"v01":"original-3 exit 2"}
            and all(sha(raw[k]).lower()==v for k,v in idx["sha256"].items()),"index")
    for label,count in zip(RUNS,(9,4,9,4,117,40,6,9)):
        r = runs[label]
        anchor = runs["b01" if label in ("b01","v01") else "b02"]
        require(r["ok"]==(label!="v01") and r.get("failure")==idx["failures"].get(label)
                and r["run"]==label and r["path"]=="" and len(r["calls"])==count
                and r["images"]==anchor["images"] and len(set(r["images"].values()))==2
                and r["inputs"]["contract.json"]==sha(meta),"batch "+label)
        for f in ("build.cclng","trail.cclng","choose.cclng","build.plan","trail.plan"):
            require(r["inputs"][f]==anchor["inputs"][f],"version")
        for tag,c in r["calls"].items():
            require(not c["timeout"] and not c["stderr"] and 0<=c["wall_ms"]<=15000 and c["cpu_ms"]>=0
                    and sha(c["stdin"].encode())==c["stdin_sha"] and sha(c["stdout"].encode())==c["stdout_sha"]
                    and len(c["stdout"].encode())==c["size"],"call "+tag)
    usage = costs(runs)
    caps = json.loads(meta)["limits"]
    require(idx["usage"]==usage and usage["calls"]<=caps["calls"]==198
            and usage["elapsed_ms"]<=caps["elapsed_ms"]==210000 and caps["timeout_ms"]==15000
            and usage["scratch_snapshot_bytes"]<=96*2**20==caps["scratch_mib"]*2**20
            and sum(len(raw[k]) for k in idx["sha256"])<12*2**20==caps["evidence_mib"]*2**20,"budget")
    require(idx["comparison"]==evaluate(raw,runs),"analysis")
