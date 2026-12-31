"""Latch: offline reconstruction. No native execution, PowerShell or use of the CCL patch routine."""
import base64
import difflib
import json

from pulse_audit import digests, sha
from tally_audit import as_bytes, unpack_zip

HERE = "docs/evidence/latch/"
INDEX = HERE+"index.json"
RUNS = ("b01","v01","v02","v03","v04")
PARENT = "docs/evidence/pulse/v06/"
OLD = "57CFEA19A4B15E8FE05505FF566547D24E50C3E6D39D58B4152B74ED99599AC8"
CLAIMS = dict(wire=671, simulated=True, candidate_executed=False, learned=False,
              authenticated_archive=False, independent_backend=False)


def require(p, why):
    if not p:
        raise ValueError("latch "+why)


def lines(*fields):
    return "".join(f"{i}\n" for i in fields)


def release(raw, seed, r):
    data, start, units = seed["source"],88,[]
    for k in range(4,88,3):
        end = start+int.from_bytes(data[k:k+3],"little")
        units.append(data[start:end])
        start = end
    require(start==len(data) and data[:4]==b"CCS1","seed")
    old = unpack_zip(raw["docs/evidence/tally/inputs.zip"])[OLD+"/main.cclng"]
    full = raw["tally/main.cclng"]
    require(sha(old)==OLD and len(old)==7260 and len(full)==7615,"history")
    # Infer the edit ledger from LF-delimited changes, without any fixture offsets.
    a,b = old.splitlines(True),full.splitlines(True)
    delta = bytearray()
    count = 0
    for op,i,j,k,l in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        if op!="equal":
            add = b"".join(b[k:l])
            for n in (len(b"".join(a[:i])),len(b"".join(a[i:j])),len(add)):
                delta.extend(n.to_bytes(3,"little"))
            delta.extend(add)
            count += 1
    require(count==4 and len(delta)==507,"changes")
    ext = [raw[p+".cclng"] for p in ("tally/offset","pulse/events","pulse/loop","tally/meter","latch/main")]
    archives = {}
    for job,name,at,parts in (
        (1,"tally/live",8,[7,8,10,11,13,ext[0],ext[1],ext[2],old]),
        (2,"tally/meter",5,[7,8,11,ext[0],ext[1],old,ext[3]]),
        (3,"latch/main",7,[0,0,1,2,4,5,5,ext[4]])):
        plan = raw[name+".plan"]
        payload = b"LA1"+bytes([job,2,len(parts),at,4 if job!=3 else 0])+len(plan).to_bytes(2,"little")+plan
        for part in parts:
            v = units[part] if isinstance(part,int) else part
            payload += len(v).to_bytes(3,"little")+v
        if job!=3:
            payload += delta
        require(base64.b64decode(r[f"ref{job}"],validate=True)==payload,"ledger")
        archives[job] = payload
    return old,full,archives,units


def outcome(op,code,want=0,have=0,size=0):
    return lines(672,op,code,want,have,size)


def event(r,tag,before,after,kind,stdin,stdout,exitcode=0,closed=False):
    c = r["calls"][tag]
    require(c["image"]==r["images"][kind] and c["role"]==kind and c["exit"]==exitcode
            and c.get("closed",False)==closed and c["stdin"]==stdin and c["stdout"]==stdout
            and r["states"][tag+"-before"]==digests(before) and r["states"][tag]==digests(after),
            "event "+tag)


def world(archive, mask=15, epoch=7):
    return {"archive":archive,"grant":b"LG1"+archive[3:5]+bytes([epoch,mask])}


def decision(r,tag,start,op,code,need=0,have=0,image=b"",job=1,epoch=7,closed=False,reader=False):
    kind = "reader" if reader or op in (0,3) else "issue"
    after = {**start,"built":image} if code==11 else start
    rc = 9 if closed else -code if code<0 else 0
    event(r,tag,start,after,kind,lines(671,job,2,epoch,op),
          "" if rc else outcome(op,code,need,have,len(image)),rc,closed)
    return after


def paired(raw,runs,archives,full,repair):
    r = runs["v01"]
    prior = json.loads(raw["docs/evidence/tally/v06/result.json"])["images"]
    products = {}
    for i,h in enumerate((prior["live"],prior["meter"],r["images"]["issue"]),1):
        pe = base64.b64decode(r[f"product{i}"],validate=True)
        require(sha(pe)==h,"artifact")
        products[i] = pe
        unit = full if i!=3 else raw["latch/main.cclng"]
        empty = world(archives[i])
        start = {**empty,**repair} if i!=3 else empty
        found = {**start,"add/003":unit}
        if i!=3:
            event(r,f"restore{i}",start,found,"restore","","666 123 7615\n")
        n = len(unit)
        decision(r,f"inspect{i}",found,0,0,n,n,job=i)
        issued = decision(r,f"issue{i}",found,1,11,n,n,pe,i)
        decision(r,f"verify{i}",issued,3,12,n,0,pe,i)
        decision(r,f"again{i}",issued,1,10,n,n,pe,i)
        decision(r,f"direct{i}",empty,2,11,n,0,pe,i)
    return products


def different(buf):
    left,sep,right = buf.rpartition(b"require(lines<32)")
    require(sep,"body")
    return left+b"require(lines<23)"+right


def controls(r,archives,full,old,pe):
    frontier = world(archives[1])
    start = {**frontier,"add/003":full}
    decision(r,"unlicensed",{"archive":archives[1],"add/003":full},1,1)
    for tag,mask,t,op,answer in (("stale",15,6,1,2),("disabled",13,7,1,3),
                                 ("onlyInput",3,7,2,3),("onlyBuild",4,7,0,3)):
        decision(r,tag,{**start,**world(archives[1],mask,t)},op,answer)
    decision(r,"noarchive",{"grant":start["grant"],"add/003":full},1,4)
    decision(r,"wrong",{**start,"archive":archives[1][:4]+b"\1"+archives[1][5:]},1,5)
    decision(r,"missing",frontier,1,6,7615)
    for tag,unit in (("old",old),("short",full[:-1])):
        decision(r,tag,{**frontier,"add/003":unit},1,7,7615,len(unit))
    other = different(full)
    # All of this edit is outside the meter's selected declaration interval.
    end = full.index(b"\nfn review(")
    require(other!=full and sorted(other)==sorted(full) and other[:end]==full[:end]
            and b":- review\n" in archives[2],"range")
    decision(r,"changed",{**world(archives[2]),"add/003":other},1,7,7615,7615,job=2)
    for tag in ("swap","revoke"):
        decision(r,tag+"-ok",start,0,0,7615,7615)
    decision(r,"swap",{**frontier,"add/003":other},1,7,7615,7615)
    decision(r,"revoke",{**start,**world(archives[1],1)},1,3)
    decision(r,"partial",{**start,"archive":archives[1][:-1]},1,-2)
    decision(r,"readonly",start,1,-9,reader=True)
    decision(r,"divergent",{**start,"built":bytes(range(1,5))},1,8,7615,7615,pe[1])
    bad = bytearray(pe[1])
    bad[512] ^= 1
    decision(r,"badpe",{**start,"built":bytes(bad)},3,8,7615,0,pe[1])
    decision(r,"absent",start,3,9,7615,0,pe[1])
    decision(r,"blind",{**world(different(archives[2])),"add/003":other},1,11,7615,7615,pe[2],2)


def loss(r,archive,full,repair,pe):
    for mask in (11,9):
        start = {**world(archive,mask),**repair}
        found = {**start,"add/003":full}
        event(r,f"lost{mask}",start,found,"restore","","",9,True)
        decision(r,f"checked{mask}",found,0,0,7615,7615)
        end = decision(r,f"cut{mask}",found,1,11 if mask==11 else 3,image=pe,closed=True)
        decision(r,f"probe{mask}",end,3,12 if mask==11 else 9,7615,0,pe)
        if mask==11:
            later = {**end,**world(archive,8,8)}
            decision(r,"obsolete",later,3,2)
            decision(r,"current",later,3,12,7615,0,pe,epoch=8)
            decision(r,"noReissue",later,1,3,epoch=8)


def cold(raw,runs,seed,units,archive,repair,full,pe):
    r = runs["v03"]
    files = {k:seed[k] for k in ("station.exe","source","prep/a","prep/plan")}
    files["使用说明.txt"] = raw["latch/使用说明.txt"]
    names = "restore","issue","reader"
    outputs = {}
    for role in names:
        if role=="restore":
            ids = [7,11,28,29,30,30,31,32,33]
            more = ("pulse/events","stride/offset","stride/main","proofpath/common","proofpath/recover","latch/flush")
            recipe = raw["proofpath/recover.plan"].replace(b"3 8",b"3 9").replace(b"r gate",b":- -\nr gate")
        else:
            ids = [0,0,1,2,4,5,5,28]
            more = ("latch/main",)
            recipe = raw["latch/main.plan"]
            require(recipe.splitlines()[9:]==[b"r grant 0",b"r archive 0",b"r add 4",b"w built 0"],"caps")
            if role=="reader":
                recipe = recipe.replace(b"w built",b"r built")
        files[role+"/source"] = seed["source"]
        files[role+"/recipe"] = recipe
        for j,p in enumerate(more):
            files[f"{role}/add/{j:03}"] = raw[p+".cclng"]
        outputs[role] = lines(*(len(units[j] if j<28 else files[f"{role}/add/{j-28:03}"]) for j in ids),len(recipe))
        for v,key in enumerate(("check","make")):
            files[role+"/"+key+".ints"] = lines(v,*ids).encode()
    for key,op in (("inspect",0),("issue",1),("verify",3)):
        files[key+".ints"] = lines(671,1,2,7,op).encode()
    cmd = (r"..\restore\linked.exe < nul > nul & ..\reader\linked.exe < ..\inspect.ints & "
           r"..\issue\linked.exe < ..\issue.ints & ..\reader\linked.exe < ..\verify.ints")
    for tag,path,bits in (("allowed","work",11),("denied","deny",9)):
        view = {**world(archive,bits),**repair}
        files.update({path+"/"+k:v for k,v in view.items()})
        after = {**view,"add/003":full}
        expected = outcome(0,0,7615,7615)
        if bits==11:
            after["built"] = pe
            expected += outcome(1,11,7615,7615,len(pe))+outcome(3,12,7615,0,len(pe))
        else:
            expected += outcome(1,3)+outcome(3,9,7615,0,len(pe))
        shell = r[tag]
        require(r["states"][tag+"-before"]==digests(view) and r["states"][tag]==digests(after)
                and shell["stdout"]==expected and shell["exit"]==0 and shell["native"]==4
                and not shell["stderr"] and not shell["timeout"] and shell["command"]==cmd
                and 0<=shell["wall_ms"]<=15000,"cold "+tag)
    data = raw[HERE+"v03/CCL-Latch-1.zip"]
    require(r["shell"]=={"native":8} and sha(data)==r["zip"] and digests(files)==r["files"]
            and unpack_zip(data)==files,"package")
    pulse = json.loads(raw[PARENT+"result.json"])
    for label in ("b01","v03"):
        c = runs[label]["calls"]
        for op,key in enumerate(("verify","build")):
            require(c[key]["image"]==sha(files["station.exe"]) and c[key]["stdin"]==lines(op)
                    and c[key]["stdout"]==lines(3,2,*range(4,13)),"station")
        for role in names:
            for cmd in ("make","check"):
                entry = c[role+"-"+cmd]
                require(entry["stdin"].encode()==files[role+"/"+cmd+".ints"] and entry["stdout"]==outputs[role]
                        and entry["image"]==pulse["loader"],"assembly")
        for name in ("prep",*(k+"-build" for k in names)):
            require(c[name]["image"]==pulse["station"]["ccl.exe"] and not c[name]["stdin"]
                    and not c[name]["stdout"],"cc")


def costs(runs):
    direct = [c for r in runs.values() for c in r["calls"].values()]
    return dict(calls=len(direct)+runs["v03"]["shell"]["native"],
                elapsed_ms=sum(r["wall_ms"] for r in runs.values()),
                cpu_direct_ms=sum(c["cpu_ms"] for c in direct),
                scratch_snapshot_bytes=sum(int(r["scratch_bytes"]) for r in runs.values()))


def comparison(r):
    result = {}
    for i in range(1,4):
        def cost(*steps):
            calls = [r["calls"][name+str(i)] for name in steps]
            return [len(calls),sum(c["cpu_ms"] for c in calls),sum(c["wall_ms"] for c in calls)]
        steps = ["inspect","issue"]
        if i<3:
            steps.insert(0,"restore")
        result[str(i)] = dict(archive=len(base64.b64decode(r[f"ref{i}"])),
                              image=len(base64.b64decode(r[f"product{i}"])),
                              candidate_calls_cpu_wall=cost(*steps),direct_calls_cpu_wall=cost("direct"),
                              verify_calls_cpu_wall=cost("verify"))
    return result


def check(raw):
    idx = json.loads(raw[INDEX])
    contract = json.loads(raw["experiments/latch/contract.json"])
    runs = {k:json.loads(raw[HERE+k+"/result.json"]) for k in RUNS}
    require(idx["id"]==contract["id"]=="latch.win64@1" and idx["claims"]==CLAIMS
            and idx["platform"]=="Windows x64" and not idx["failures"]
            and all(sha(raw[k]).lower()==v for k,v in idx["sha256"].items()),"index")
    inputs = unpack_zip(raw[HERE+"inputs.zip"])
    require(set(inputs)=={h+"/"+f for r in runs.values() for f,h in r["inputs"].items()} and
            all(sha(v)==k.split("/")[0] for k,v in inputs.items()),"inputs")
    for key,digest in runs["v04"]["inputs"].items():
        require(any(sha(raw[k])==digest for k in ("latch/"+key,"experiments/latch/"+key) if k in raw),"snapshot")
    for label,count in zip(RUNS,(12,17,21,12,11)):
        r = runs[label]
        require(r["ok"] and r["run"]==label and r["path"]=="" and len(r["calls"])==count
                and r["images"]==runs["b01"]["images"] and set(r["images"])=={"restore","issue","reader"}
                and len(set(r["images"].values()))==3,"batch "+label)
        for tag,c in r["calls"].items():
            require(not c["timeout"] and not c["stderr"] and 0<=c["wall_ms"]<=15000 and c["cpu_ms"]>=0
                    and sha(c["stdin"].encode())==c["stdin_sha"] and sha(c["stdout"].encode())==c["stdout_sha"]
                    and len(c["stdout"].encode())==c["size"] and (label not in ("b01","v03") or c["exit"]==0),
                    "call "+tag)
    usage = costs(runs)
    limits = contract["limits"]
    require(idx["usage"]==usage and usage["calls"]<=limits["calls"]==108
            and usage["elapsed_ms"]<=limits["elapsed_ms"]==165000
            and usage["scratch_snapshot_bytes"]<=limits["scratch_mib"]*2**20
            and sum(len(raw[k]) for k in idx["sha256"])<limits["evidence_mib"]*2**20,"budget")
    seed = unpack_zip(raw[PARENT+"CCL-Pulse-1.zip"])
    repair = as_bytes(json.loads(raw["docs/evidence/proofpath/v10/result.json"])["replaced"])
    old,full,archives,units = release(raw,seed,runs["v01"])
    require(repair.pop("add/003")==full,"original")
    pe = paired(raw,runs,archives,full,repair)
    controls(runs["v02"],archives,full,old,pe)
    cold(raw,runs,seed,units,archives[1],repair,full,pe[1])
    loss(runs["v04"],archives[1],full,repair,pe[1])
    require(idx["comparison"]==comparison(runs["v01"]),"comparison")
