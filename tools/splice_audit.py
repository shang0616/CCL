"""Splice. Reconstruct native inputs, owner changes and observations offline."""
import base64
import json
import re

from latch_audit import lines, release, PARENT
from pulse_audit import digests, sha
from tally_audit import unpack_zip

HERE = "docs/evidence/splice/"
INDEX = HERE+"index.json"
RUNS = ("b01","v01","v02","v03","v04","v05","v06","v07")
CLAIMS = dict(wire=681, simulated=True, candidate_executed=False, learned=False,
              trusted_parent_required=True, independent_backend=False)
BUILDER = (0,0,1,2,4,5,5,28,29)
# Ordered selectors, changed occurrence and owner plan, independent of the harness.
ROUTES = {1:((7,8,10,11,13,28,29,30,31),8,"tally/live"),
          2:((7,8,11,28,29,31,32),5,"tally/meter"),
          3:(BUILDER[:-1],7,"latch/main"),4:(BUILDER,8,"splice/main")}


def require(ok, label):
    if not ok:
        raise ValueError("splice "+label)


def decode(s):
    return base64.b64decode(s,validate=True)


def edit(src, delta, rev, unit):
    require(delta[:6]==b"SD1"+bytes([rev,rev+1,unit]) and delta[6]<=32,"scope")
    edits = []
    pos = 7
    end = 0
    for _ in range(delta[6]):
        start,cut,size = (int.from_bytes(delta[p:p+3],"little") for p in range(pos,pos+9,3))
        pos += 9
        require(end<=start<=start+cut<=len(src) and pos+size<=len(delta),"bounds")
        end = start+cut
        edits.append((start,end,delta[pos:pos+size]))
        pos += size
    require(pos==len(delta),"trailing bytes")
    for a,b,replacement in reversed(edits):
        src = src[:a]+replacement+src[b:]
    return src


def call(r,tag,identity,request="",answer="",rc=0,role=None):
    c = r["calls"][tag]
    require((c["image"],c["stdin"],c["stdout"],c["exit"],c.get("role"))==
            (identity,request,answer,rc,role),r["run"]+" "+tag)


def snapshot(r,tag,files):
    require(r["states"][tag]==digests(files),r["run"]+" inventory "+tag)


def produced(r,tag,src,dst,rev=2,unit=31):
    delta = decode(r["deltas"][tag])
    require(edit(src,delta,rev,unit)==dst,"producer "+tag)
    p = next((i for i,(a,b) in enumerate(zip(src,dst)) if a!=b),min(len(src),len(dst)))
    k = next((i for i,(a,b) in enumerate(zip(reversed(src[p:]),reversed(dst[p:]))) if a!=b),min(len(src),len(dst))-p)
    require(len(delta)==(7 if src==dst else 16+len(dst)-p-k) and
            (src==dst or int.from_bytes(delta[7:10],"little")==p),"extent")
    call(r,tag,r["images"]["diff"],lines(683,rev,rev+1,unit),
         lines(684,len(src),len(dst),p,k,len(delta)),role="diff")
    snapshot(r,tag+"-before",dict(old=src,new=dst))
    snapshot(r,tag,dict(old=src,new=dst,delta=delta))
    return delta


def world(raw,seed,job,src,delta,proof=None,rev=2,rights=31,epoch=9):
    ids,at,name = ROUTES[job]
    order = b"SO1"+bytes([job,rev,rev+1,epoch,rights,len(ids),at,*ids])+raw[name+".plan"]
    d = dict(source=seed["source"],order=order)
    extras = ("tally/offset","pulse/events","pulse/loop",None,"tally/meter") if job<3 else ("latch/main","splice/main")
    for i in set(ids):
        if i>=28:
            d[f"unit/{i-28:03}"] = src if i==ids[at] else raw[extras[i-28]+".cclng"]
    if delta is not None:
        d["delta"] = delta
    if proof is not None:
        d["proof"] = proof
    return d


def frame(r,tag,d,op,state,pe=b"",job=2,rev=2):
    kind = "reader" if op in (0,4) or state==-9 else "issue"
    snapshot(r,tag+"-before",d)
    whole = part = x = y = 0
    if state in (0,6,7,8,10,11,12) or (state==5 and op==1):
        ids,at,_ = ROUTES[job]
        u = ids[at]
        old = d[f"unit/{u-28:03}"]
        auth = edit(old,d["proof"],rev,u) if "proof" in d else None
        new = edit(old,d["delta"],rev,u) if op<3 else auth
        whole = 3 if op>=3 else 0 if auth is None else 1 if new==auth else 2
        if job==2:
            require(d["order"].splitlines()[6]==b":- review","meter plan")
            def selected(s):
                hit, = re.finditer(rb"(?m)^fn review\(",s)
                return s[:hit.start()]
            old,new = selected(old),selected(new)
        part = 1 if old==new else 2
        x,y = len(old),len(new)
        if op:
            expected = (6 if whole==2 else 5 if op==1 and whole!=1 else 7 if op==2 and part!=1
                        else 9 if op==4 and "built" not in d else 11 if "built" not in d
                        else 8 if pe!=d["built"] else 12 if op==4 else 10)
            require(expected==state and bool(pe)==(state in (8,10,11,12)),tag+" decision")
    call(r,tag,r["images"][kind],lines(681,job,rev,rev+1,9,op),
         "" if state<0 else lines(682,op,state,whole,part,x,y,len(pe)),max(0,-state),kind)
    after = {**d,"built":pe} if state==11 else d
    snapshot(r,tag,after)
    return after


def trials(raw,runs,seed,old,full,archives,prior):
    r = runs["v01"]
    target = json.loads(raw["docs/evidence/tally/v06/result.json"])["images"]
    expect = [target["live"],target["meter"],prior["images"]["issue"],r["images"]["issue"]]
    pe = {int(k):decode(s) for k,s in r["products"].items()}
    require([sha(pe[i]) for i in range(1,5)]==expect,"stock identity")
    delta = produced(r,"author",old,full,1)
    proof = b"SD1"+bytes([1,2,31,4])+archives[1][-507:]
    require(edit(old,proof,1,31)==full,"ledger")
    first = world(raw,seed,1,old,delta,proof,1,19)
    for j in range(1,5):
        src = old
        if j>=3:
            src = raw[ROUTES[j][2]+".cclng"]
            delta = produced(r,"copy"+str(j),src,src,1,j+25)
            proof = b"SD1"+bytes([1,2,j+25,0])
        d = world(raw,seed,j,src,delta,proof,1)
        for tag,op,status in (("inspect",0,0),("issue",1,11),("verify",4,12),("recheck",1,10)):
            d = frame(r,tag+str(j),d,op,status,pe[j] if op else b"",j,1)
        frame(r,"direct"+str(j),world(raw,seed,j,src,None,proof,1),3,11,pe[j],j,1)
    return pe,first


def effects(raw,r,seed,full,pe):
    modified = full.replace(b"lines<32",b"lines<23")
    comment = full.replace(b"Tally",b"TALLY",1)
    delta = produced(r,"limitEdit",full,modified)
    auth = decode(r["limit"])
    require(edit(full,auth,2,31)==modified!=full and auth!=delta,"independent line")
    images = {int(k):decode(v) for k,v in r["products"].items()}
    require(images[1]!=pe[1] and images[2]==pe[2],"effect")
    for j in (1,2):
        d = world(raw,seed,j,full,delta)
        for tag,op,code in (("see",0,0),("unknown",1,5),("projection",2,7 if j==1 else 11),
                            ("noProof",4,5),("approved",1,11 if j==1 else 10),("verified",4,12)):
            if tag=="approved":
                d["proof"] = auth
            d = frame(r,tag+str(j),d,op,code,images[j] if code>=10 else b"",j)
    d = world(raw,seed,2,full,produced(r,"commentEdit",full,comment))
    frame(r,"commentLimited",d,2,7)
    d["proof"] = decode(r["commentProof"])
    require(edit(full,d["proof"],2,31)==comment!=full,"comment")
    frame(r,"commentExact",d,1,11,pe[2])
    return images,modified,delta,auth


def controls(raw,r,seed,full,pe,delta,auth,earlier):
    repeat = produced(r,"ambiguous",full,full+b"fn review():\n    print(1)\n")
    moved = produced(r,"moved",full,full.replace(b"fn review(",b"# note\nfn review("))
    none = b"SD1"+bytes([2,3,31,0])
    d = world(raw,seed,2,full,delta,auth)
    frame(r,"missing",{k:d[k] for k in ("source","delta","proof")},1,1)
    frame(r,"stale",world(raw,seed,2,full,delta,auth,epoch=8),1,2)
    frame(r,"denied",world(raw,seed,2,full,delta,auth,rights=27),2,3)
    frame(r,"noDelta",world(raw,seed,2,full,None,auth),1,4)
    frame(r,"mixed",dict(d,delta=earlier),1,13)
    frame(r,"wrongProof",dict(d,proof=auth[:5]+bytes([30])+auth[6:]),1,13)
    frame(r,"short",dict(d,delta=delta[:-1]),1,-2)
    frame(r,"duplicate",world(raw,seed,2,full,repeat),2,-2)
    frame(r,"shift",world(raw,seed,2,full,moved),2,7)
    order = d["order"]
    frame(r,"alias",dict(d,order=order[:11]+bytes([31])+order[12:]),1,-2)
    frame(r,"overlap",dict(d,proof=auth[:6]+bytes([2])+auth[7:]*2),1,-2)
    frame(r,"reserved",dict(d,proof=none),1,6)
    frame(r,"refuse",dict(d,proof=none),2,6)
    frame(r,"corrupt",dict(d,built=bytes([1,2,3])),1,8,pe)
    frame(r,"nonwriter",d,1,-9)
    wrong = full.replace(b"if count!=16",b"if count!=15")
    frame(r,"bothWrong",world(raw,seed,2,wrong,delta,auth),1,11,pe)
    temporary = frame(r,"temporary",world(raw,seed,2,full,delta),2,11,pe)
    frame(r,"late",dict(temporary,proof=none),2,6)


def paired(raw,r,review,seed,full,modified,delta,auth,stock):
    literal = decode(r["complete"])
    require(literal==b"SD1"+bytes([2,3,31,1])+bytes(3)+len(full).to_bytes(3,"little")*2+modified,"literal")
    for name in ("clean","outside","inside","sibling"):
        src = { "outside":full.replace(b"if count!=16",b"if count!=15"),
                "inside":full.replace(b"size>=60",b"size>=61") }.get(name,full)
        d = world(raw,seed,2,src,delta,auth)
        if name=="sibling":
            d["unit/004"] = d["unit/004"].replace(b"q<=8",b"q<=7")
        actual = decode(r["products"][name])
        conflict = edit(src,auth,2,31)!=modified
        require(conflict==(name in ("inside","outside")) and
                (stock!=actual)==(name in ("inside","sibling")),"shared error "+name)
        out = frame(r,name+"-sparse",d,1,11,actual)
        frame(r,name+"-literal",dict(d,proof=literal),1,6 if conflict else 11,b"" if conflict else actual)
        frame(r,name+"-check",dict(out,proof=literal),4,8 if name=="inside" else 12,
              actual if name=="sibling" else stock)
        peer = world(raw,seed,2,src,None,auth)
        frame(review,name+"-peer",dict(peer,built=actual),4,8 if name=="sibling" else 12,
              actual if name=="inside" else stock)
        both = world(raw,seed,2,full,None,literal)
        frame(review,name+"-both",dict(both,built=actual),4,8 if stock!=actual else 12,stock)


def stage(r,tag,base,ids,units,d,action=1):
    files = {chr(97+i):units[x] if x<28 else d[f"add/{x-28:03}"] for i,x in enumerate(ids)}
    files["plan"] = d["recipe"]
    call(r,tag,base["loader"],lines(action,*ids),lines(*(len(x) for x in files.values())))
    return {**d,**files}


def stock_builds(raw,r,seed,units,base,full,modified,pe,images):
    for name,j in (("live",1),("meter",2),("newLive",1),("newMeter",2)):
        new = name.startswith("new")
        unit = modified if new else full
        image = (images if new else pe)[j]
        d = dict(source=seed["source"],recipe=raw[ROUTES[j][2]+".plan"])
        ids = (7,8,11,28,29,30,31) if j==2 else ROUTES[j][0]
        more = [raw["tally/offset.cclng"],raw["pulse/events.cclng"]]
        more += [unit,raw["tally/meter.cclng"]] if j==2 else [raw["pulse/loop.cclng"],unit]
        d.update({f"add/{i:03}":v for i,v in enumerate(more)})
        snapshot(r,name+"-before",d)
        prepared = stage(r,name+"-make",base,ids,units,d)
        snapshot(r,name+"-prepared",prepared)
        call(r,name+"-build",base["station"]["ccl.exe"])
        snapshot(r,name,{**prepared,"linked.exe":image})
        require(r["images"][name]==sha(image),"stock "+name)


def builds(raw,runs,seed,units,base,first,pe):
    known = runs["b01"]["images"]
    require(set(known)=={"diff","reader","issue"} and len(set(known.values()))==3,"roles")
    for label in ("b01","v05"):
        r = runs[label]
        for action,tag in enumerate(("verify","build")):
            call(r,tag,sha(seed["station.exe"]),lines(action),lines(3,2,*range(4,13)))
        call(r,"prep",base["station"]["ccl.exe"])
        for role in (known if label=="b01" else ("issue",)):
            ids = (0,28) if role=="diff" else BUILDER
            more = ("splice/diff",) if role=="diff" else ("latch/main","splice/main")
            recipe = raw["splice/diff.plan" if role=="diff" else "splice/main.plan"]
            if role=="reader":
                recipe = recipe.replace(b"w built",b"r built")
            d = {"recipe":recipe,**{f"add/{i:03}":raw[p+".cclng"] for i,p in enumerate(more)}}
            for i,k in enumerate(("check","make")):
                d[k+".ints"] = lines(i,*ids).encode()
                prepared = stage(r,role+"-"+k,base,ids,units,d,i)
            call(r,role+"-build",base["station"]["ccl.exe"])
            require(r["images"][role]==known[role],"image "+role)
    kit = raw[HERE+"v05/CCL-Splice-1.zip"]
    files = {**first,**d,**{n:seed[n] for n in ("station.exe","prep/a","prep/plan")},
             "使用说明.txt":raw["splice/使用说明.txt"]}
    for tag,op in (("inspect",0),("issue",1),("verify",4)):
        files[tag+".ints"] = lines(681,1,1,2,9,op).encode()
    require(sha(kit)==r["zip"] and unpack_zip(kit)==files and r["files"]==digests(files),"kit")
    hashes = {**digests(files),**digests(prepared),"linked.exe":sha(pe[4]),"prep/linked.exe":base["loader"],
              **{"bin/"+k:v for k,v in base["station"].items()}}
    for tag in ("inspect","issue","verify"):
        original = runs["v01"]["calls"][tag+"1"]
        call(r,"cold-"+tag,known["issue"],original["stdin"],original["stdout"])
        require(r["states"][tag+"-before"]==hashes,"cold input "+tag)
        if tag=="issue":
            hashes["built"] = sha(pe[1])
        require(r["states"][tag]==hashes and r["product"]==sha(pe[1]),"cold "+tag)


def costs(runs):
    calls = [c for r in runs.values() for c in r["calls"].values()]
    return dict(calls=len(calls),elapsed_ms=sum(r["wall_ms"] for r in runs.values()),
                cpu_ms=sum(c["cpu_ms"] for c in calls),native_ms=sum(c["wall_ms"] for c in calls),
                scratch_snapshot_bytes=sum(int(r["scratch_bytes"]) for r in runs.values()))


def comparison(r):
    result = {}
    for j in range(1,5):
        def cost(*steps):
            calls = [r["calls"][name+str(j)] for name in steps]
            return [sum(c["cpu_ms"] for c in calls),sum(c["wall_ms"] for c in calls)]
        result[str(j)] = dict(offer=len(decode(r["deltas"]["author" if j<3 else "copy"+str(j)])),
                              product=len(decode(r["products"][str(j)])),
                              inspect_issue_cpu_wall=cost("inspect","issue"),direct_cpu_wall=cost("direct"),
                              issue_cpu_wall=cost("issue"),verify_cpu_wall=cost("verify"))
    return result


def check(raw):
    idx = json.loads(raw[INDEX])
    contract = json.loads(raw["experiments/splice/contract.json"])
    runs = {k:json.loads(raw[HERE+k+"/result.json"]) for k in RUNS}
    require(idx["id"]==contract["id"]=="splice.win64@1" and idx["claims"]==CLAIMS
            and idx["platform"]=="Windows x64" and not idx["failures"]
            and all(sha(raw[k]).lower()==v for k,v in idx["sha256"].items()),"index")
    inputs = unpack_zip(raw[HERE+"inputs.zip"])
    require(set(inputs)=={h+"/"+f for r in runs.values() for f,h in r["inputs"].items()} and
            all(sha(v)==k.split("/")[0] for k,v in inputs.items()),"inputs")
    for key,digest in runs["v07"]["inputs"].items():
        require(any(sha(raw[k])==digest for k in ("splice/"+key,"experiments/splice/"+key) if k in raw),"snapshot")
    for label,count in zip(RUNS,(12,23,16,20,8,9,12,8)):
        r = runs[label]
        require(r["ok"] and r["run"]==label and r["path"]=="" and len(r["calls"])==count
                and r["inputs"]["contract.json"]==sha(raw["experiments/splice/contract.json"]),"batch "+label)
        if label not in ("v04","v05"):
            require(r["images"]==runs["b01"]["images"],"roles "+label)
            if label!="b01":
                require(set(r["states"])=={tag+s for tag in r["calls"] for s in ("","-before")},"states")
        for tag,c in r["calls"].items():
            require(not c["timeout"] and not c["stderr"] and 0<=c["wall_ms"]<=15000 and c["cpu_ms"]>=0
                    and sha(c["stdin"].encode())==c["stdin_sha"] and sha(c["stdout"].encode())==c["stdout_sha"]
                    and len(c["stdout"].encode())==c["size"],"call "+tag)
    usage = costs(runs)
    limits = contract["limits"]
    require(idx["usage"]==usage and usage["calls"]<=limits["calls"]==112
            and usage["elapsed_ms"]<=limits["elapsed_ms"]==175000
            and limits["scratch_mib"]==72 and limits["evidence_mib"]==10 and limits["timeout_ms"]==15000
            and usage["scratch_snapshot_bytes"]<=limits["scratch_mib"]*2**20
            and sum(len(raw[k]) for k in idx["sha256"])<limits["evidence_mib"]*2**20,"budget")
    seed = unpack_zip(raw[PARENT+"CCL-Pulse-1.zip"])
    base = json.loads(raw[PARENT+"result.json"])
    prior = json.loads(raw["docs/evidence/latch/v01/result.json"])
    old,full,archives,units = release(raw,seed,prior)
    pe,first = trials(raw,runs,seed,old,full,archives,prior)
    images,modified,delta,auth = effects(raw,runs["v02"],seed,full,pe)
    controls(raw,runs["v03"],seed,full,pe[2],delta,auth,first["delta"])
    stock_builds(raw,runs["v04"],seed,units,base,full,modified,pe,images)
    builds(raw,runs,seed,units,base,first,pe)
    paired(raw,runs["v06"],runs["v07"],seed,full,modified,delta,auth,pe[2])
    require(idx["comparison"]==comparison(runs["v01"]),"comparison")
