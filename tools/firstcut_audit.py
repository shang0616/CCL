"""FirstCut offline audit. No executable launches. Use actual independent emission
runs, not diagnostic maps, to find the visited PE ranges. This checks one backend."""
import json
import re
from collections import Counter
from itertools import accumulate

from pulse_audit import digests, sha
from tally_audit import unpack_zip
from splice_audit import BUILDER, PARENT, costs, decode, lines
from triage_audit import cut, port

HERE = "docs/evidence/firstcut/"
INDEX = HERE+"index.json"
RUNS = ("b01","v01","v02","v03","v04","v05","v06")
CLAIMS = dict(wire=701, simulated=True, learned=False, automatic_repair=False,
              independent_compiler=False, authenticated_roots=False, blind=False)
POLICY = ("order","fixed","adaptive","offset","all")
CHAIN = (4,1,7,3,0,6,5,2)
EDITS = [(0,b"5-i",b"4-i"), (1,b"epoch<=s[0]",b"epoch<s[0]"),
         (2,b"size<=3524",b"size<=3520"), (3,b"value*256",b"value*255"),
         (4,b"buf[i]==45",b"buf[i]==46"), (5,b"length==size+28",b"length==size+24"),
         (6,b"fields==14",b"fields==13"), (1,b"a+b<2",b"a+b<1"),
         (2,b"12*f*f/n",b"10*f*f/n"), (2,b"return total",b"return total+1")]


def require(ok, label):
    if not ok:
        raise ValueError("firstcut "+label)


def call(r, key, image, req="", ans=""):
    c = r["calls"][key]
    require((c["image"],c["stdin"],c["stdout"],c["exit"])==(image,req,ans,0),r["run"]+" "+key)
    return c


def permit(n, disclosure=2):
    return bytes([71,1,11,n,2+3*n,disclosure,2]+[2]*n)


def project(raw, parts, variant, gold):
    if variant in (7,8,10):
        ids = (2,0,1)
        units = [parts[0],raw["triage/trail.cclng"],raw["triage/choose.cclng"]]
        plan = raw["triage/trail.plan"]
    else:
        ids = (5,2,6,0,4,1,3)
        units = [parts[i] for i in (7,8,11)]
        units += [raw[k+".cclng"] for k in ("tally/offset","pulse/events","tally/main","tally/meter")]
        plan = raw["tally/meter.plan"]
    d = dict(permit=permit(len(ids)),job=bytes([len(ids),*ids])+plan,gold=gold)
    d.update({port("copy",i):v for i,v in zip(ids,units)})
    if 0<=variant<10:
        j,a,b = EDITS[variant]
        require(units[j].count(a)==1,"edit")
        units[j] = units[j].replace(a,b)
    d.update({port("now",i):v for i,v in zip(ids,units)})
    return d,dict({chr(97+i):v for i,v in enumerate(units)},plan=plan)


def layout(d, pe, use):
    # Locate the guarded prologues and binding table independently in the PE.
    n = d["job"][0]
    plan = d["job"][1+n:].splitlines()
    names = []
    for row in plan[1+n:]:
        _,name,k = row.split()
        names.extend([name] if k==b"0" else [name+b"\\"+f"{i:03}".encode() for i in range(int(k))])
    table = b"".join(s.ljust(16,b"\0") for s in names)
    require(pe.count(table)==1,"table")
    ids = d["job"][1:1+n]
    counts = []
    for i,bounds in zip(ids,plan[1:]):
        src = d[port("copy" if i in use else "now",i)]
        a,b = cut(src,bounds)
        counts.append(len(re.findall(rb"^fn \w+\(",src[a:b],re.M)))
    pattern = rb"\x49\xff\xcc\x0f\x88.{4}\x49\xff\xcd\x0f\x88.{4}\x55\x48\x89\xe5\x41\x57"
    entries = [m.start() for m in re.finditer(pattern,pe,re.S)]
    require(sum(counts)==len(entries) and min(counts)>0,"functions")
    edges = [entries[i] for i in accumulate(counts[:-1],initial=0)]+[pe.index(table)]
    return pe,list(zip(ids,edges,edges[1:]))


def walk(d, use=()):
    k,context,links = d["job"]
    seen,trace,tape = set(),[],bytearray()
    bits = 0
    while k!=16 and bits!=3:
        require(k not in seen,"cycle")
        seen.add(k)
        row = d[port("copy" if k in use else "now",k)]
        bits |= row[2*context]
        dest = row[2*context+1]
        trace.append((k,len(tape),len(tape)+1+links))
        tape.extend((bits,dest) if links else (bits,))
        k = dest
    return bytes(tape),trace


def history(name):
    signs = {"link":{5:1},"mask":{1:1,3:1},"double":{2:1,6:2}}
    values = {int(name[4:]):1} if name.startswith("past") else signs[name]
    d = dict(permit=permit(8,3),job=bytes([4,0,int(name=="link")]))
    for j,(k,dest) in enumerate(zip(CHAIN,CHAIN[1:]+(16,))):
        d[port("now",k)] = bytes([values.get(j,0),dest,0,16])
    return d


def present(name):
    d = history("past5" if name in ("jump","stop") else name)
    d.update(permit=permit(8),gold=walk(d)[0])
    for k in CHAIN:
        path = port("now",k)
        old = d[path]
        d[port("copy",k)] = old
        if name in ("jump","link","stop"):
            if k==1:
                d[path] = bytes([0,16 if name=="stop" else 6,0,16])
        elif name!="mask" or k==1:
            d[path] = bytes([0])+old[1:]
    return d


def limits(name):
    d = present("stop" if name=="stop" else "past5")
    policy = bytearray(d["permit"])
    if name in ("scope","finalonly","bits"):
        policy[5] = int(name!="finalonly")
    if name=="shared":
        policy[6] = 1
    if name in ("same","denied"):
        policy[13] = int(name=="same")
    d["permit"] = bytes(policy)
    if name=="unknown":
        del d["gold"]
    if name=="absent":
        del d["copy/006"]
    if name=="blind":
        d["gold"] = bytes(8)
    if name=="badref":
        d["copy/006"] = d["now/006"]
    return d


def expected(d, mode, tag, pe=None):
    # Predict every response from the single offset computed offline. Never
    # take an offset, index or visit from the subject's diagnostic output.
    policy = d["permit"]
    credit = {"under":4,"over":27}.get(tag,policy[4] if mode==4 else 8)
    epoch = 10 if tag=="stale" else 11
    req = lines(701,epoch,mode,credit)
    if epoch!=policy[2] or not 5<=credit<=policy[4] or policy[5]<(0,1,1,2,0)[mode]:
        return req,lines(703),{}
    if policy[6]!=2 or "gold" not in d:
        return req,lines(706),{}
    ref = d["gold"]
    def compute(use):
        if pe is None:
            return walk(d,use)
        return layout(d,ref if use else pe,use)
    def describe(data,visits):
        return [len(data),len(visits),*(x for row in visits for x in row)]
    data,visits = compute(())
    ans = [702,epoch,mode,credit,len(ref),*describe(data,visits)]
    if data==ref:
        return req,lines(*ans,-1,1),{}
    ans.append(0)
    diff = next((i for i,(a,b) in enumerate(zip(data,ref)) if a!=b),min(len(data),len(ref)))
    eligible = list(range(len(visits)))
    fee = 1
    probed = 0
    if mode==3:
        ans.extend([711,diff])
        fee += 1
        eligible = [i for i,(_,lo,hi) in enumerate(visits) if lo<=diff<hi]
    if mode in (1,2):
        cuts = sorted({len(visits)*j//4 for j in range(1,4)}-{0})
        for _ in range(3):
            if fee+5>credit or (not cuts if mode==1 else len(eligible)<2):
                break
            mid = cuts.pop(0) if mode==1 else eligible[len(eligible)//2]
            end = visits[mid][1]
            equal = end<=diff
            ans.extend((710,mid,end,-int(equal)))
            fee += 1
            probed += end
            eligible = [j for j in eligible if (j>=mid)==equal]
    order = range(policy[3]) if mode==4 else [visits[i][0] for i in eligible]
    copies = [k for k in order if policy[k+7]==2][:(credit-fee-1)//3]
    swaps = set()
    volume = 0
    for k in copies:
        src,alt = d[port("now",k)],d.get(port("copy",k))
        size = len(alt) if alt else -1
        volume += max(0,size)
        ans.extend((712,k,len(src),size,0 if not alt else 1+int(alt!=src)))
        if alt and alt!=src:
            swaps.add(k)
    extra = fee-1
    fee += 3*len(copies)+bool(swaps)
    ans.extend((713,int(bool(swaps))))
    restored = False
    if swaps:
        after,trace = compute(swaps)
        ans.extend(describe(after,trace))
        restored = after==ref
    stats = dict(recovered=int(restored),fee=fee,extra_tests=extra,prefix_span_bytes=probed,
                 copies=len(copies),copy_bytes=volume,reference_bytes=len(ref))
    return req,lines(*ans,-int(restored),fee),stats


def compile_roles(raw, seed, base, parts, r, demos=None):
    for flag,key in enumerate(("verify","build")):
        call(r,key,sha(seed["station.exe"]),lines(flag),lines(3,2,*range(4,13)))
    cc = base["station"]["ccl.exe"]
    call(r,"prep",cc)
    files = {p:seed[p] for p in ("station.exe","source","prep/a","prep/plan")}
    files["使用说明.txt"] = raw["firstcut/使用说明.txt"]
    for kind in ("build","capture","trail"):
        ids = BUILDER if kind=="build" else (0,28,29)
        a,b = ("build" if kind=="build" else "trail"),("capture" if kind=="capture" else "kernel")
        recipe = raw["firstcut/"+kind+".plan"]
        ports = [b"r permit 0",b"r job 0",b"r gold 0",b"r now 16",b"r copy 16"]
        if kind=="capture":
            ports[2],ports[4] = b"r spare 0",b"w gold 0"
        require(recipe.splitlines()[len(ids)+1:]==ports,"grants")
        pkg = {"add/000":raw["firstcut/"+a+".cclng"],"add/001":raw["firstcut/"+b+".cclng"],
               "recipe":recipe,"make.ints":lines(1,*ids).encode()}
        selected = [parts[k] if k<28 else pkg[port("add",k-28)] for k in ids]
        answer = lines(*map(len,selected),len(recipe))
        call(r,kind+"-make",base["loader"],lines(1,*ids),answer)
        call(r,kind+"-build",cc)
        if demos is None:
            call(r,kind+"-check",base["loader"],lines(0,*ids),answer)
            continue
        req,ans,d = demos[kind]
        pkg.update(d)
        pkg["query.ints"] = req.encode()
        files.update({kind+"/"+k:v for k,v in pkg.items() if (kind,k)!=("trail","gold")})
        state = {**pkg,"source":seed["source"],"plan":recipe}
        state.update({chr(97+i):v for i,v in enumerate(selected)})
        hashes = {**digests(state),"linked.exe":r["images"][kind]}
        require(hashes==r["states"][kind+"-before"],"before demo")
        call(r,kind+"-demo",r["images"][kind],req,ans)
        if kind=="capture":
            hashes["gold"] = sha(walk(d)[0])
        require(hashes==r["states"][kind+"-after"],"after demo")
    if demos:
        blob = raw[HERE+"v06/CCL-FirstCut-1.zip"]
        require(sha(blob)==r["zip"] and unpack_zip(blob)==files and r["files"]==digests(files),"kit")


def fixed_groups(pairs):
    # Post hoc falsifier only. Give an alternative observer three fixed equality
    # queries over arbitrary unions of visits. Count distinct signatures, not
    # successful repairs. Every tag is a distinct desired choice in these sets.
    # Encode visit indices starting at zero, including the empty signature.
    signatures = set()
    span = 0
    for current,original,trace in pairs:
        require(trace==pairs[0][2] and len(original)==len(current),"comparable layout")
        bits = []
        for bit in (1,2,4):
            intervals = [(a,b) for i,(_,a,b) in enumerate(trace) if bit&i]
            span += sum(b-a for a,b in intervals)
            bits.append(any(current[a:b]!=original[a:b] for a,b in intervals))
        signatures.add(tuple(bits))
    return dict(cases=len(pairs),signatures=len(signatures),span_bytes=span)


def evaluate(raw,runs):
    seed = unpack_zip(raw[PARENT+"CCL-Pulse-1.zip"])
    base = json.loads(raw[PARENT+"result.json"])
    parts = []
    start = 88
    for i in range(4,88,3):
        end = start+int.from_bytes(seed["source"][i:i+3],"little")
        parts.append(seed["source"][start:end])
        start = end
    snapshots = unpack_zip(raw[HERE+"inputs.zip"])
    require(set(snapshots)=={h+"/"+f for r in runs.values() for f,h in r["inputs"].items()}
            and all(sha(v)==k.split("/")[0] for k,v in snapshots.items()),"inputs")
    for key,h in runs["v06"]["inputs"].items():
        require(any(sha(raw[k])==h for k in ("firstcut/"+key,"experiments/firstcut/"+key) if k in raw),"latest snapshot")
    compile_roles(raw,seed,base,parts,runs["b01"])
    control = runs["v01"]["pe"]
    require(control["meter"]==json.loads(raw["docs/evidence/triage/v02/result.json"])["gold"][1]
            and sha(decode(control["reader"]))==json.loads(raw["docs/evidence/triage/b02/result.json"])["images"]["trail"],
            "prior outputs")
    summary,demos = {},{}
    meter,support = [],[]

    def review(r, tag, d, modes, group=None, pe=None):
        require(r["states"][tag]==digests(d),"state "+tag)
        role = "trail" if pe is None else "build"
        for mode in modes:
            req,ans,row = expected(d,mode,tag,pe)
            c = call(r,f"{tag}-{mode}",r["images"][role],req,ans)
            require(c["unchanged"] is True,"read only")
            if mode==2 and tag in ("site5","link"):
                demos[role] = req,ans,d
            if group:
                row.update(cases=1,cpu_ms=c["cpu_ms"],wall_ms=c["wall_ms"])
                summary.setdefault(group,{}).setdefault(POLICY[mode],Counter()).update(row)

    for i in range(-1,11):
        clean = i in (-1,10)
        r = runs["v01" if clean else "v02"]
        stock = "reader" if i in (7,8,10) else "meter"
        tag = stock if clean else f"site{i}"
        d,inputs = project(raw,parts,i,decode(control[stock]))
        key = "stock-"+tag
        pe = decode(r["pe"][tag])
        call(r,key,base["station"]["ccl.exe"])
        require(r["states"][key+"-before"]==digests(inputs) and (d["gold"]==pe)==clean
                and r["states"][key]==digests({**inputs,"linked.exe":pe}),"compiler "+tag)
        group = None if clean else "meter" if i<7 else "reader" if i<9 else "layout"
        if group=="meter":
            meter.append((pe,d["gold"],layout(d,pe,())[1]))
        review(r,tag,d,[2] if clean else range(5),group,pe)
    r = runs["v03"]
    history_keys = [f"past{i}" for i in range(8)]+["link","mask","double"]
    for tag in history_keys:
        d = history(tag)
        tape = walk(d)[0]
        require(r["states"][tag+"-before"]==digests(d) and r["states"][tag]==digests(dict(d,gold=tape))
                and r["tapes"][tag]==tape.hex().upper(),"capture "+tag)
        q,a = lines(704,11),lines(705,len(tape))
        call(r,tag,r["images"]["capture"],q,a)
        if tag=="link":
            demos["capture"] = q,a,d
    for tag in history_keys+["jump"]:
        d = present(tag)
        if tag.startswith("past"):
            tape,visits = walk(d)
            support.append((tape,d["gold"],visits))
        review(runs["v04"],tag,d,range(5),"support" if tag.startswith("past") else tag)
    summary["posthoc_fixed_unions"] = dict(meter=fixed_groups(meter),support=fixed_groups(support))
    for name in "scope finalonly bits shared unknown same denied absent stale under over blind stop badref".split():
        review(runs["v05"],name,limits(name),[3 if name=="scope" else 2])
    compile_roles(raw,seed,base,parts,runs["v06"],demos)
    return summary


def check(raw):
    idx = json.loads(raw[INDEX])
    meta = raw["experiments/firstcut/contract.json"]
    runs = {k:json.loads(raw[HERE+k+"/result.json"]) for k in RUNS}
    require(idx["id"]==json.loads(meta)["id"]=="firstcut.win64@1" and idx["claims"]==CLAIMS
            and idx["platform"]=="Windows x64" and idx["failures"]=={}
            and all(sha(raw[k]).lower()==v for k,v in idx["sha256"].items()),"index")
    anchor = runs["b01"]
    for label,count in zip(RUNS,(12,4,60,11,60,14,12)):
        r = runs[label]
        require(r["ok"] and not r.get("failure") and r["run"]==label and r["path"]==""
                and len(r["calls"])==count and r["images"]==anchor["images"]
                and len(set(r["images"].values()))==3 and r["inputs"]["contract.json"]==sha(meta),"batch "+label)
        for f in ("build.cclng","trail.cclng","kernel.cclng","capture.cclng","build.plan","trail.plan","capture.plan"):
            require(r["inputs"][f]==anchor["inputs"][f],"version")
        for tag,c in r["calls"].items():
            require(not c["timeout"] and not c["stderr"] and 0<=c["wall_ms"]<=15000 and c["cpu_ms"]>=0
                    and sha(c["stdin"].encode())==c["stdin_sha"] and sha(c["stdout"].encode())==c["stdout_sha"]
                    and len(c["stdout"].encode())==c["size"],"call "+tag)
    usage = costs(runs)
    caps = json.loads(meta)["limits"]
    require(idx["usage"]==usage and usage["calls"]<=caps["calls"]==174
            and usage["elapsed_ms"]<=caps["elapsed_ms"]==195000 and caps["timeout_ms"]==15000
            and usage["scratch_snapshot_bytes"]<=80*2**20==caps["scratch_mib"]*2**20
            and sum(len(raw[k]) for k in idx["sha256"])<12*2**20==caps["evidence_mib"]*2**20,"budget")
    require(idx["comparison"]==evaluate(raw,runs),"analysis")
