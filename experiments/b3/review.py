"""Read-only semantic audit from process bytes. No import of candidate, fixtures or old oracle."""
from base64 import b64decode
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1].parent
BASE = ROOT/'docs/evidence/b3'
OLD = ROOT/'docs/evidence/b2d/public-01'


def require(ok, *error):
    if not ok:
        raise ValueError(*error)


def ints(data):
    return list(map(int,data.split()))


def run(code, data, budget, cap, slots):
    # Fully expanded, independent runs; no assumption about guest VM register layout.
    words = [code[j:j+4] for j in range(0,len(code),4)]
    reg = dict.fromkeys(range(16),0)
    reg[0] = len(data)
    tmp = [0]*slots
    pc = ticks = 0
    staging = []

    def end(reason, payload=0):
        return [reason,ticks,len(staging),payload]+(staging if not reason else []), pc

    while ticks < budget:
        ticks += 1
        op,a,b,c = words[pc]
        after = pc+1
        if op == 4:
            return end(0 if reg[a]==0 else 7,reg[a])
        if op == 0:
            reg[a] = b
        elif op == 1:
            if not 0 <= reg[b] < len(data):
                return end(3)
            reg[a] = data[reg[b]]
        elif op == 2:
            v = reg[b]+reg[c]
            if not -2147483648 <= v <= 2147483647:
                return end(4)
            reg[a] = v
        elif op == 3:
            if reg[a] < reg[b]:
                after = c
        elif op == 5:
            if cap <= len(staging):
                return end(6)
            staging.append(reg[a])
        elif op in (6,7):
            address = reg[b]
            if not 0 <= address < slots:
                return end(8)
            if op == 6:
                reg[a] = tmp[address]
            else:
                tmp[address] = reg[a]
        else:
            raise ValueError('instruction')
        pc = after
    return end(5)


def unpack(folder):
    raw = {}
    with gzip.open(folder/'raw.jsonl.gz') as log:
        for i, line in enumerate(log,1):
            row = json.loads(line)
            name, role = row['name'], row['role']
            require(row['seq']==i and row['code']==0,name)
            if i<=2:
                require(role==('version','compile')[i-1],role)
                continue
            obj = {k:b64decode(v,validate=True) for k,v in row['raw'].items()}
            if role=='native':
                req, obs, _ = raw[name]
                require(req[5:]==ints(obj['image'])+ints(obj['source']) and req[3]==len(ints(obj['image'])),name)
                args = row['args']
                require([*map(int,args[1:4]),int(args[-1])]==req[:3]+req[4:5],name)
                require(obs==ints(obj['stderr'])[:4]+ints(obj['stdout']),name,'C')
                raw[name,'C'] = True
            else:
                require(name not in raw and role in ('s0-machine','s0-bound'),name)
                r = json.loads(obj['stdout'])
                require(r['fault'] is None and not r['stats']['live_buffers'] and not r['stats']['live_bytes'],name)
                raw[name] = ints(obj['request.txt']), list(map(int,r['output'])), r['stats']
    return raw


def compare(row,obs,answer,diag):
    require(obs==answer[:4]+diag+answer[4:], 'outcome, site, budget or output mismatch')
    require(row['state']==answer[:4] and row['diagnostic']==diag
            and row['payload']==answer[4:], 'projection mismatch')


def audit(folder):
    manifest = json.loads((folder/'sources.json').read_bytes())
    with zipfile.ZipFile(folder/'snapshot.zip') as z:
        require(set(manifest)==set(z.namelist()),'inventory')
        for path,h in manifest.items():
            require(sha256(z.read(path)).hexdigest()==h and (ROOT/path).read_bytes()==z.read(path),path)
    vm = ints((OLD/'vm.words').read_bytes())
    require(len(vm)==352 and vm[80:84]==[3,13,2,80],'interpreter')
    t = json.loads((OLD/'rows.json').read_bytes())['T/table']['state']
    pre = json.loads((BASE/'precheck.json').read_bytes())
    require(t[:3]==[0,8956,388] and pre['dispatch_lower_bound']==11*t[1]
            and pre['table_frame']==len(vm)+4+t[2]+len(ints((ROOT/'examples/b2d/table.ma').read_bytes())),
            'T necessary conditions')
    raw = unpack(folder)
    rows = json.loads((folder/'rows.json').read_bytes())
    final = json.loads((folder/'final.json').read_bytes())
    require(final['verdict']=='complete','incomplete batch')
    tasks = {k.split('/')[0] for k in rows}
    seen = set()
    counts = Counter()
    causes = Counter()
    capacity = {}
    for task in sorted(tasks):
        direct, single = task+'/direct', task+'/single'
        req = raw[direct][0]
        _,fuel,cap,n,slots = req[:5]
        app, data = req[5:5+n], req[5+n:]
        actual, pc = run(app,data,fuel,cap,slots)
        nested_data = [n,fuel,cap,slots]+app+data
        f = raw[single][0][1]
        inner, mid = run(vm,nested_data,f,cap,16+slots)
        require(raw[single][0]==[8,f,cap,352,16+slots]+vm+nested_data,task,'single frame')
        for name, expected in ((direct,actual),(single,inner)):
            require(raw[name][1]==expected and raw[name,'C'] and rows[name]['state']==expected[:4],name)
            seen.update((name,(name,'C')))
        if task.startswith('last-'):
            k = int(task[5:])
            require(k==len(data) and actual==[0,4,1,0,data[-1]] and data[-1]==31*k-904,task)
            capacity[k] = []
        # Rebuild the whole double frame from the two independent lower calls.
        expanded = [352,f,cap,slots+16]+vm+nested_data
        bound = len(expanded)
        for mode,label in enumerate(('fixed','pooled','shared')):
            name = task+'/'+label
            row = rows[name]
            fits = bound <= (600,760,952)[mode]
            require(row['logical']==352+bound and row['physical']==352+bound-(352 if mode==2 else 0)
                    and row['admitted']==fits,name,'envelope')
            if not fits:
                require(name not in raw,name)
                counts['refused_before_run']+=1
                continue
            seen.add(name)
            frame, obs, stats = raw[name]
            require(frame[:5]==[mode,1 if task=='outer-budget' else 65536,cap,352,slots+32],name)
            rebuilt = frame[357:]
            if mode == 2:
                rebuilt = rebuilt[:4]+frame[5:357]+rebuilt[4:]
            require(frame[5:357]==vm and rebuilt==expanded and row['peak_bytes']==stats['peak_bytes']
                    and row['s0_steps']==stats['steps'],name,'reconstruction')
            answer, outer = run(vm,expanded,frame[1],cap,32+slots)
            if answer[0]==5:
                diagnostic = [outer,-1,-1,-1,-1,0]
                cause = 'outer.fuel'
            elif inner[0]==5:
                diagnostic = [outer,mid,-1,inner[1],-1,0]
                cause = 'middle.fuel'
            else:
                diagnostic = [outer,mid,pc,inner[1],actual[1],actual[3]]
                cause = 'application.'+{0:'ok',3:'input',4:'overflow',5:'fuel',
                                      6:'capacity',7:'refusal',8:'scratch'}[actual[0]]
                require(answer[4:]==actual[4:] and actual[2]==answer[2],name,'nested effect')
            compare(row,obs,answer,diagnostic)
            require(row['cause']==cause,name,cause)
            causes[cause]+=1
            counts[label]+=1
            if answer[0]:
                require(not answer[4:] and len(obs)==10,name,'partial output')
                counts['failed']+=1
                counts['failed_after_stage']+=int(answer[2]>0)
            elif task.startswith('last-'):
                capacity[k].append(label)
    require(seen==set(raw) and len(tasks)==19 and len(rows)==95,'missing/extra record')
    controls = json.loads((folder/'controls.json').read_bytes())
    require(all(controls['rejected'].values()) and not controls['stale_accepted']
            and raw['first/shared'][:2]==raw['restore/shared'][:2],'recovery')
    calls = sum(isinstance(k,str) for k in raw)
    require(final['calls']==calls==86,'call count')
    return dict(tasks=len(tasks), calls=calls, native=len(raw)-calls, counts=dict(counts),
                cases_by_cause=dict(causes), boundary={str(k):v for k,v in capacity.items()},
                duplicate_input_recovered=True, terminal_rebuild_tested=False)


if __name__=='__main__':
    if len(sys.argv)==2 and sys.argv[1]=='--record':
        sys.path.insert(0,str(ROOT/'experiments/e1/v1'))
        from meter import Meter
        meter = Meter()
        try:
            report = audit(BASE/'public-01')
            with (BASE/'review.json').open('x',encoding='utf-8') as stream:
                json.dump(report,stream,indent=2)
        finally:
            with (BASE/'audit-meter.jsonl').open('a',encoding='utf-8') as stream:
                print(json.dumps(meter.sample()),file=stream)
    else:
        report = audit(BASE/(sys.argv[1] if len(sys.argv)>1 else 'public-01'))
        require(report==json.loads((BASE/'review.json').read_bytes()),'review drift')
    print(report)
