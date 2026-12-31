"""ProofPath: offline all-pairs oracle, independent byte segmentation and execution audit."""
import json
import struct

from pulse_audit import digests, line, rolling, sha
from tally_audit import as_bytes, pack, sealed, unpack_zip

HERE = "docs/evidence/proofpath/"
INDEX = HERE + "index.json"
RUNS = ("b01", "b02", *(f"v{i:02}" for i in range(1, 12)))
ROLES = ("agent", "meter", "judge", "codec")
LIBS = ("pulse/loop", "tally/meter", "stride/main", "weave/main")
RESTORE = ("literal","absent","swap","denied","short","ungated")
NEG = ("removed","stale","shortcut","lower","missing","permission","changed","damage")
INF = 3000


def require(ok, why):
    if not ok:
        raise ValueError("proofpath " + why)


def words(buf):
    require(len(buf)%4==0 and 8<=len(buf)<=1600, "length")
    x = [i-1 for i, in struct.iter_unpack("<I",buf)]
    require(x == sealed(x[:-1]), "seal")
    return x


def distances(n, edges, src):
    # All pairs, no route selection code shared with the native solver.
    d = [[0 if u==v else INF for v in range(n)] for u in range(n)]
    for u,v,w,_ in edges.values():
        d[u][v] = min(d[u][v], w)
    for k in range(n):
        for row in d:
            if row[k]<INF:
                for j,y in enumerate(d[k]):
                    row[j] = min(row[j],row[k]+y)
    return d[src]


def walk(path, edges, src, dst, best):
    pos, cost, bits = src,0,0
    seen = {src}
    if best==INF:
        return (not path,0,0)
    for j,key in enumerate(path,1):
        if key not in edges:
            return False,j,0
        u,v,w,r = edges[key]
        if u!=pos or v in seen:
            return False,j,0
        pos,cost,bits = v,cost+w,bits | (1<<r)
        seen.add(v)
    return pos==dst and cost==best,len(path),bits


def workload(prior, edges, s, t, n, total, search):
    route, checks, steps, visits = 1,0,0,0
    if prior:
        h,path = prior
        fail = next((j for j,(u,v,w,_) in edges.items() if h[v]>h[u]+w),None)
        checks = total if fail is None else fail+1
        route = 4
        if fail is None:
            valid,steps,_ = walk(path,edges,s,t,h[t])
            route = 2 if valid else 5
            if not valid and search:
                queue = [s]
                for vertex in queue:
                    for u,v,w,_ in edges.values():
                        if vertex!=u:
                            continue
                        visits += 1
                        if h[u]+w==h[v] and v not in queue:
                            queue.append(v)
                            if v==t:
                                route = 3
                                break
                    if route==3:
                        break
    built = 0 if route==2 else total
    # Replay only the measured extract order, independently of the truth oracle.
    scanned = relaxed = 0
    if route not in (2,3):
        candidates = {s:0}
        visited = set()
        while True:
            scanned += n
            if not candidates:
                break
            cur = min(candidates,key=lambda u:(candidates[u],u))
            if cur==t:
                break
            dist = candidates.pop(cur)
            visited.add(cur)
            for u,v,w,_ in edges.values():
                if u==cur:
                    relaxed += 1
                    if v not in visited:
                        candidates[v] = min(candidates.get(v,INF),dist+w)
    return [route,built,scanned,relaxed,checks,steps,visits]


def certify(obs, draft, cache):
    s,t,mask,n = obs[5],obs[6],obs[8],obs[19]
    graph = obs[17:-1]
    require(graph[:2]==obs[3:5] and 2<=n<=24 and max(s,t)<n and
            len(graph)<=227 and len(graph)%4==3, "graph")
    all_edges = list(zip(*[iter(graph[3:])]*4))
    require(all(0<=u<n and 0<=v<n and 0<=w<=99 and 0<=r<8 for u,v,w,r in all_edges),"arc")
    edges = {k:e for k,e in enumerate(all_edges) if not mask & 1<<e[3]}
    distances_s = distances(n,edges,s)
    best = distances_s[t]
    h, path = draft[9:9+n], draft[9+n:]
    require(draft[7:9]==[n,len(path)] and len(h)==n and len(path)<n and
            h[s]==0 and h[t]==best and all(0<=y<=best for y in h) and
            all(h[v]-h[u]<=w for u,v,w,_ in edges.values()), "bound")
    valid,_,bits = walk(path,edges,s,t,best)
    require(valid,"path")
    prior = None
    if obs[2] and obs[12] and obs[13] in (2,3) and cache:
        base,old = cache
        if base[1:6:2]==obs[1:6:2] and base[6]==t and base[19]==n:
            prior = (old[9:9+n],old[9+n:])
    work = workload(prior,edges,s,t,n,len(all_edges),obs[13]==3)
    require(draft[:7]==work,"work")
    if work[0] in (2,3):
        require(h==prior[0] and (work[0]!=2 or path==prior[1]),"reuse")
    else:
        require(h==[min(v,best) for v in distances_s],"fresh")
    return [-1 if best==INF else best,bits,len(edges)]


def observation(files, e, mode):
    slot = f"/{e:03}"
    p = list(map(int,files["permit"+slot].split()))
    require(len(p)==13 and p[0]==661 and p[2]==e and 0<=e<12 and 1<=mode<=4 and
            min(p[1],p[3],p[4])>0 and p[5]!=p[6] and min(p[5:7])>=0 and max(p[5:7])<24
            and 0<=p[8]<=255 and (e or p[7]) and set(p[7:8]+p[9:])<={0,1},"permit")
    fresh = p[7] or mode==4
    r,c,_,u = p[9:]
    reason = 1 if not c else 2 if not p[7] and not u else 3 if fresh and not r else 0
    charge = int(not reason and fresh)
    g = []
    if charge:
        if "data"+slot not in files:
            reason = 4
        else:
            g = list(map(int,files["data"+slot].split()))
            require(g[:2]==p[3:5],"identity")
    if not p[7] and reason in (0,4):
        ref = words(files["obs/000"])
        require(ref[1]==p[1] and ref[2]==0 and ref[3:5]==p[3:5] and ref[14:16]==[0,1],"anchor")
        if not fresh:
            g = ref[17:-1]
        elif g and g!=ref[17:-1]:
            reason = 5
    return sealed(p+[mode,reason,charge,len(g)]+g)


def series(r, label, previous=None):
    files = as_bytes(r[label])
    c, states = r["calls"],r["states"]
    wire = c[label+"-meter"]["stdin"]
    req = [tuple(map(int,s.split())) for s in wire.splitlines()]
    require(0<len(req)<=12 and wire=="".join(line(*x) for x in req) and
            len({e for e,m in req})==len(req),"wire")
    expected = {k:v for k,v in files.items() if k.startswith(("permit/","data/","lib/")) or k=="block"}
    if previous:
        require(all(files[k]==v for k,v in previous.items()),"immutable")
        expected.update(previous)
    out = ""
    cache = None
    for e,mode in req:
        slot = f"/{e:03}"
        obs = observation(files,e,mode)
        expected["obs"+slot] = pack(obs)
        if label=="noCache" and r["run"]=="v02":
            continue
        draft = words(files["draft"+slot])[len(obs):-1]
        expected["draft"+slot] = pack(sealed(obs+draft))
        reason = obs[14]
        result = [-1,0,0]
        if reason:
            require(draft==[0]*9,"refused")
        else:
            hint = None if previous and "draft"+slot in previous and label=="later" else cache
            result = certify(obs,draft,hint)
            if not e:
                cache = obs,draft
            if not obs[11]:
                reason = 6
                result[:2] = [-1,0]
            else:
                expected["end"+slot] = pack(sealed(sealed(obs+draft)+result))
        out += line(662,e,mode,reason,obs[15],*result,*draft[:7])
    require(expected==files,"records "+label)
    for role in ("meter","agent","judge"):
        tag = label+"-"+role
        if not r["ok"] and label=="noCache" and role!="meter":
            continue
        omit = {"meter":("draft/","end/"),"agent":("end/",),"judge":()}[role]
        snap = {k:v for k,v in files.items() if not k.startswith(omit) or (previous and k in previous)}
        require(states[tag]==digests(snap) and c[tag]["stdin"]==wire and
                c[tag]["stdout"]==(out if role=="judge" else wire),"transition "+tag)
    return files


def trials(runs):
    for build in ("b01","b02"):
        series(runs[build],"first")
    answers = {}
    for label,panel,count in (("v01","mode",10),("v04","mode",10),("v05","fork",12),("v05","chain",12)):
        for m in range(1,5):
            tag = panel+str(m)
            r = runs[label]
            files = series(r,tag)
            require(r["calls"][tag+"-meter"]["stdin"]=="".join(line(i,m) for i in range(count)), "cohort")
            pair = ({k:v for k,v in files.items() if k.startswith(("permit/","data/"))},
                    [words(files[f"end/{e:03}"])[-4] for e in range(count)])
            require(answers.setdefault(panel,pair)==pair,"pairing")
    for label in ("v02","v03"):
        r = runs[label]
        rights = series(r,"rights")
        require(series(r,"replay",rights)==rights and
                [int(x.split()[3]) for x in r["calls"]["rights-judge"]["stdout"].splitlines()]
                ==[0,3,1,6,0,2,0,4,5,3,0,0],"rights")
        miss = series(r,"noCache")
        if r["ok"]:
            series(r,"later",miss)
        else:
            require("draft/001" not in miss and r["calls"]["noCache-agent"]["stdin"]==line(1,3),"optional hint")
    r = runs["v06"]
    before = as_bytes(r["beforeCheck"])
    wire = "".join(line(i,3) for i in range(5))
    require(r["calls"]["stopped"]["alive"] and not any(k.startswith("end/") for k in before)
            and all(r["calls"][k]["stdin"]==wire==r["calls"][k]["stdout"] for k in ("captured","stopped"))
            and r["states"]["captured"]==digests({k:v for k,v in before.items() if not k.startswith("draft/")}),"cut")
    series(r,"resumed",before)
    for tag,epoch in zip(NEG,(1,1,2,4,3,1,1,1)):
        files = as_bytes(r[tag])
        call = r["calls"][tag]
        slot = f"/{epoch:03}"
        require(r["states"][tag+"-start"]==r["states"][tag]==digests(files)
                and call["stdin"]==line(epoch,1 if tag=="changed" else 3) and not call["stdout"],"reject")
        changed = {k for k in before.keys()|files.keys() if before.get(k)!=files.get(k)}
        if tag=="changed":
            require(not changed and words(files["obs"+slot])[13]==3,"mode")
        elif tag=="damage":
            require(changed=={"obs/000"} and len(files["obs/000"])==4,"damage")
        elif tag=="permission":
            require(changed=={"permit"+slot} and files["permit"+slot].split()[11]==b"0","permission")
        else:
            require(changed=={"draft"+slot},"target")
            row = words(files["draft"+slot])
            obs = observation(files,epoch,3)
            if tag=="stale":
                require(files["draft"+slot]==before["draft/000"] and row[:len(obs)]!=obs,"stale")
                continue
            require(row[:len(obs)]==obs,"forged prefix")
            try:
                certify(obs,row[len(obs):-1],None)
            except ValueError as err:
                require(str(err) in ("proofpath path","proofpath bound"),"not a semantic counterexample")
            else:
                require(False,"valid forgery")


def blocks(raw, runs):
    r = runs["v07"]
    source = raw["tally/main.cclng"]
    block = source[source.index(b"fn main()"):]
    libs = [raw[p+".cclng"] for p in LIBS]
    cuts = [0]+[i+1 for i,b in enumerate(block) if b==10]
    require(len(block)==379 and len(cuts)==16 and cuts[-1]==len(block),"block size")
    parts = {(i,i+1,7):(bytes([b-a])+block[a:b]) for i,(a,b) in enumerate(zip(cuts,cuts[1:]))}
    for root,lib in enumerate(libs):
        for i,a in enumerate(cuts[:-1]):
            for j in range(15,i,-1):
                pos = lib.find(block[a:cuts[j]])
                if pos>=0:
                    parts[i,j,root] = struct.pack("<BHH",128+root,pos,cuts[j]-a)
                    break
    graph = [37,1,16]+[x for (i,j,z),v in parts.items() for x in (i,j,len(v),z)]
    require(len(parts)==42,"options")
    initial = {"block":block, **{f"lib/{i:03}":b for i,b in enumerate(libs)}}
    answers = []
    for e,mask in enumerate((0,1,2,4,8,12,15)):
        initial[f"permit/{e:03}"] = line(661,19,e,37,1,0,15,int(e==0),mask,1,1,1,1).encode()
        # Minimize bytes by prefix decomposition, never using the supplied graph or potentials.
        dp = [0]
        for k in range(1,16):
            dp.append(min(dp[i]+len(v) for (i,j,z),v in parts.items() if j==k and not (1<<z)&mask))
        answers.append(dp[-1])
    require(answers==[123,138,123,159,123,290,394],"lengths")
    for m in range(1,4):
        tag = f"block{m}"
        files = series(r,tag)
        layout = {**initial,"data/000":line(*graph).encode()}
        wire = "".join(line(i,m) for i in range(7))
        require(r["states"][tag+"-layout"]==digests(layout) and all(files[k]==v for k,v in layout.items())
                and r["calls"][tag+"-layout"]["stdout"]==line(663,16,42)
                and r["calls"][tag+"-layout"]["stdin"]==line(0)
                and r["calls"][tag+"-meter"]["stdin"]==wire,"layout")
        for e,size in enumerate(answers):
            end = words(files[f"end/{e:03}"])
            start = 18+end[16]+9+16
            encoded = b"".join(list(parts.values())[k] for k in end[start:-5])
            require(len(encoded)==size==end[-4],"payload")
            files[f"packed/{e:03}"] = encoded
            decoded = bytearray()
            while encoded:
                code = encoded[0]
                if code<128:
                    decoded.extend(encoded[1:code+1])
                    encoded = encoded[code+1:]
                else:
                    _,pos,n = struct.unpack("<BHH",encoded[:5])
                    decoded.extend(libs[code-128][pos:pos+n])
                    encoded = encoded[5:]
            require(decoded==block,"restore")
        require(r["states"][tag+"-encode"]==digests(files) and files==as_bytes(r[tag+"-packed"])
                and r["calls"][tag+"-encode"]["stdout"]=="".join(line(664,i,x,379) for i,x in enumerate(answers))
                and r["calls"][tag+"-encode"]["stdin"]==wire,"encode")
    return initial


def kit(raw, runs, initial):
    r,trial = runs["v08"],runs["v07"]
    data = raw[HERE+"v08/CCL-ProofPath-1.zip"]
    parent = unpack_zip(raw["docs/evidence/pulse/v06/CCL-Pulse-1.zip"])
    files = {k:parent[k] for k in ("source","station.exe","prep/a","prep/plan")}
    files.update({"使用说明.txt":raw["proofpath/使用说明.txt"],"layout.txt":b"0\n",
                  "go.txt":"".join(line(e,3) for e in range(7)).encode()})
    files.update({"work/"+k:v for k,v in initial.items()})
    grants = ("r obs 12,w draft 12","r data 12,w obs 12","r obs 12,r draft 12,w end 12",
              "r end 12,r block 0,r lib 4,w data 12,w packed 12")
    for role,ports in zip(ROLES,grants):
        recipe = raw[f"proofpath/{role}.plan"]
        require(recipe.decode().splitlines()[9:]==["r permit 12",*ports.split(",")],"caps "+role)
        files[role+"/source"] = parent["source"]
        files[role+"/recipe"] = recipe
        for j,src in enumerate(("pulse/events","stride/offset","stride/main","proofpath/common","proofpath/"+role)):
            files[f"{role}/add/{j:03}"] = raw[src+".cclng"]
        for op,name in enumerate(("check","make")):
            inp = "".join(line(i) for i in (op,7,11,28,29,30,30,31,32))
            files[role+"/"+name+".ints"] = inp.encode()
            require(r["calls"][role+"-"+name]["stdin"]==inp,"compiler input")
    require(unpack_zip(data)==files and sha(data)==r["zip"] and digests(files)==r["files"],"package")
    for op in ("layout","encode"):
        expect = trial["calls"]["block3-"+op]
        require(r["states"][op]==trial["states"]["block3-"+op] and
                all(r["calls"][op][k]==expect[k] for k in ("stdin","stdout")),"rebuild")
    pipe = r["pipe"]
    require(pipe["command"]==r"..\meter\linked.exe < ..\go.txt | ..\agent\linked.exe | ..\judge\linked.exe"
            and pipe["native"]==3 and not pipe["exit"] and not pipe["timeout"] and not pipe["stderr"]
            and pipe["stdout"]==trial["calls"]["block3-judge"]["stdout"] and 0<=pipe["wall_ms"]<=15000
            and r["state-pipe"]==trial["block3"] and r["final"]==trial["block3-packed"],"cold")


def greedy_report(runs):
    # Retrospective, over all dictionary masks. Include every legal shorter copy.
    cold = as_bytes(runs["v08"]["final"])
    text = cold["block"]
    lib = [cold[f"lib/{i:03}"] for i in range(4)]
    lines = text.splitlines(keepends=True)
    choices = []
    for i,one in enumerate(lines):
        spans = [(i+1,len(one)+1,0)]
        for k,source in enumerate(lib):
            for j in range(i+1,len(lines)+1):
                if b"".join(lines[i:j]) in source:
                    spans.append((j,5,1<<k))
        choices.append(spans)
    results = []
    for mask in range(16):
        best = [0]*(len(lines)+1)
        greedy = best.copy()
        for i in reversed(range(len(lines))):
            allowed = [(j,w) for j,w,m in choices[i] if not m&mask]
            best[i] = min(w+best[j] for j,w in allowed)
            stop,price = min(allowed,key=lambda p:(-p[0],p[1]))
            greedy[i] = price+greedy[stop]
        results.append([best[0],greedy[0]])
    return dict(all_spans_dp_vs_greedy=results,dictionary_bytes=sum(map(len,lib)))


def recovery(raw,runs):
    r = runs["v11"]
    full = raw["tally/main.cclng"]
    cold = as_bytes(runs["v08"]["final"])
    require(sha(full)=="9FEE0C10B2E4089C84244B0C746D8918B6B09D4CD6311C8F8C091A97B14A5794"
            and raw["proofpath/recover.plan"].decode().splitlines()[9:]==
            ["r gate 0","r head 0","r packet 0","r lib 4","w add 4"],"independent input")
    for run,tag in (("v09","replaced"),("v10","replaced"),*(("v11",k) for k in RESTORE)):
        t = runs[run]
        literal = tag=="literal"
        mask = 0 if literal else 1 if tag=="denied" else 5
        packet = cold["packed/006" if literal else "packed/002"]
        start = {"packet":packet[:-1] if tag=="short" else packet,"head":full[:-379]}
        if tag!="ungated":
            start["gate"] = line(665,1,mask,len(full),*divmod(rolling(full),100000)).encode()
        if not literal:
            start["lib/000"] = cold["lib/000"]
            if tag!="absent":
                start["lib/002"] = cold["lib/000" if tag=="swap" else "lib/002"]
        require(t["states"][tag+"-start"]==digests(start) and
                not t["calls"][tag]["stdout"] and not t["calls"][tag]["stdin"],"isolated")
        expected = dict(start)
        if literal or tag=="replaced":
            expected["add/003"] = full
        require(as_bytes(t[tag])==expected,"material")
        if run=="v11":
            require(t["states"][tag]==digests(expected),"restore states")
        else:
            require(tag not in t["states"] and
                    t["calls"]["recover-make"]["stdout"]==t["calls"]["recover-check"]["stdout"],"failed delivery")
    parent = unpack_zip(raw["docs/evidence/pulse/v06/CCL-Pulse-1.zip"])["source"]
    build = {"source":parent, "recipe":raw["tally/live.plan"],"add/000":raw["tally/offset.cclng"],
             "add/001":raw["pulse/events.cclng"], "add/002":raw["pulse/loop.cclng"],
             "add/003":as_bytes(runs["v10"]["replaced"])["add/003"]}
    for op,name in enumerate(("check","make")):
        build[name+".ints"] = "".join(line(i) for i in (op,7,8,10,11,13,28,29,30,31)).encode()
    require(digests(build)==r["states"]["live"] and
            r["calls"]["live-make"]["stdin"].encode()==build["make.ints"],"compiler inputs")
    pos = 88
    units = []
    for j in range(28):
        size = int.from_bytes(parent[4+3*j:7+3*j],"little")
        units.append(parent[pos:pos+size])
        pos += size
    selection = [units[i] for i in (7,8,10,11,13)]+[build[f"add/{i:03}"] for i in range(4)]
    build.update(zip("abcdefghi",selection))
    build["plan"] = build["recipe"]
    require(pos==len(parent) and digests(build)==r["states"]["prepared"] and
            r["calls"]["live-make"]["stdout"]=="".join(line(len(v)) for v in selection+[build["plan"]])
            and r["images"]["live"]==json.loads(raw["docs/evidence/tally/v06/result.json"])["images"]["live"]
            and r["images"]["recover"]==runs["v10"]["images"]["recover"], "transfer")


def comparison(runs):
    tables = {}
    for group,panels,limit in (("graphs",(("v04","mode"),("v05","fork"),("v05","chain")),4),
                              ("codec",(("v07","block"),),3)):
        rows = {}
        for mode in range(1,limit+1):
            cases = [(runs[k],prefix+str(mode)) for k,prefix in panels]
            calls = [r["calls"][p+"-"+role] for r,p in cases for role in ROLES[:3]]
            lines = [list(map(int,l.split())) for r,p in cases for l in r["calls"][p+"-judge"]["stdout"].splitlines()]
            require(all(x[2]==mode and x[3]==0 for x in lines),"paired")
            routes = [sum(x[8]==i for x in lines) for i in range(1,6)]
            rows[str(mode)] = dict(points=len(lines),captures=sum(x[4] for x in lines),routes=routes,
                full=routes[0]+routes[3]+routes[4], work=[sum(x[i] for x in lines) for i in range(9,15)],
                reviewed=sum(x[7] for x in lines), cpu_ms=sum(c["cpu_ms"] for c in calls),
                stdout_bytes=sum(c["size"] for c in calls),
                record_bytes=sum(len(v) for r,p in cases for k,v in as_bytes(r[p]).items()
                                 if k.startswith(("obs/","draft/","end/"))))
        tables[group] = rows
    tables["offline"] = greedy_report(runs)
    return tables


def costs(runs):
    calls = [c for r in runs.values() for c in r["calls"].values()]
    return dict(calls=len(calls)+runs["v08"]["pipe"]["native"],elapsed_ms=sum(r["wall_ms"] for r in runs.values()),
                tapped_cpu_ms=sum(c["cpu_ms"] for c in calls),
                scratch_snapshot_bytes=sum(r["scratch_bytes"] for r in runs.values()))


def check(raw):
    idx = json.loads(raw[INDEX])
    runs = {k:json.loads(raw[HERE+k+"/result.json"]) for k in RUNS}
    contract = json.loads(raw["experiments/proofpath/contract.json"])
    pre = json.loads(raw[HERE+"precheck.json"])
    require(pre==dict(edits=8748,replacement=108,changed=2052,equal_infeasible=189,bad_certificate=0),"precheck")
    require(idx["id"]==contract["id"]=="proofpath.win64@1" and idx["platform"]=="Windows x64"
            and idx["claims"]==dict(wire=661, simulated=True, fresh_requires_capture=True, learned=False, independent_os_sandbox=False)
            and all(sha(raw[k]).lower()==v for k,v in idx["sha256"].items()), "scope or seal")
    inputs = unpack_zip(raw[HERE+"inputs.zip"])
    extra = unpack_zip(raw[HERE+"recovery-inputs.zip"])
    require(not inputs.keys() & extra.keys(),"duplicate")
    inputs.update(extra)
    require(set(inputs)=={h+"/"+f for r in runs.values() for f,h in r["inputs"].items()} and
            all(sha(v)==k.split("/")[0] for k,v in inputs.items()), "archived inputs")
    for file,h in runs["v11"]["inputs"].items():
        require(any(sha(raw[p])==h for p in ("proofpath/"+file,"experiments/proofpath/"+file) if p in raw), "sources")
    usage = costs(runs)
    cap = contract["limits"]
    require(usage==idx["usage"] and usage["calls"]<=cap["calls"]==165 and usage["elapsed_ms"]<=cap["elapsed_ms"]==180000
            and usage["scratch_snapshot_bytes"]<=cap["scratch_mib"]*2**20
            and sum(len(raw[k]) for k in idx["sha256"])<cap["evidence_mib"]*2**20, "budget")
    require({k:r["failure"] for k,r in runs.items() if not r["ok"]}==idx["failures"]
            =={"v02":"noCache-agent exit 2","v09":"replaced exit 2","v10":"replaced output "},"failures")
    pulse = json.loads(raw["docs/evidence/pulse/v06/result.json"])
    for label,r in runs.items():
        source = runs["b01" if label in ("b01","v01","v02") else "b02"]
        images = dict(source["images"])
        if label in ("v07","v08"):
            images["codec"] = runs["v07"]["images"]["codec"]
        if label in ("v09","v10","v11"):
            images = {"recover":r["calls"]["replaced"]["image"]} if label!="v11" else {
                "recover":runs["v10"]["images"]["recover"], "live":r["images"]["live"]}
        require(r["run"]==label and r["path"]=="" and r["images"]==images and
                len(r["calls"])==dict(zip(RUNS,(15,15,12,8,12,12,24,13,18,17,4,4,8)))[label], "images")
        for tag,c in r["calls"].items():
            if tag in ("build","verify"):
                image = runs["v08"]["files"]["station.exe"]
            elif tag.endswith(("-make","-check")):
                image = pulse["loader"]
            elif tag=="prep" or tag.endswith("-build"):
                image = pulse["station"]["ccl.exe"]
            else:
                image = r["images"]["recover" if tag=="replaced" else c.get("role","agent")]
            code = 2 if tag in NEG+RESTORE[1:] or (tag=="replaced" and label=="v09") or (tag=="noCache-agent" and label=="v02") else 0
            if tag=="stopped":
                code = -1
            require(c["image"]==image and c["exit"]==code and not c["timeout"] and not c["stderr"]
                    and 0<=c["wall_ms"]<=cap["timeout_ms"] and c["cpu_ms"]>=0
                    and sha(c["stdin"].encode())==c["stdin_sha"] and sha(c["stdout"].encode())==c["stdout_sha"]
                    and c["size"]==len(c["stdout"].encode()), "execution "+label+"/"+tag)
        if "prep" in r["calls"] or label=="v07":
            for role in ROLES:
                if role+"-build" not in r["calls"]:
                    continue
                require(r["calls"][role+"-make"]["stdout"]==r["calls"][role+"-check"]["stdout"], "source check")
    recovery(raw,runs)
    trials(runs)
    kit(raw,runs,blocks(raw,runs))
    require(comparison(runs)==idx["comparison"],"comparison")
