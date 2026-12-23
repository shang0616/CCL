"""Read B5 process bytes, not candidate logic. No CCL calls, no fixture or runner import."""
import base64
from collections import Counter
import gzip
import json
import sys
import zipfile

from budget import BASE, ROOT, action, read, digest, sha256, write
from semantics import expected, event_counts, check, unpack


def ints(wire):
    return list(map(int,wire.split()))


def decode(row):
    return {k:base64.b64decode(v,validate=True) for k,v in row['raw'].items()}


def decoded_out(report):
    return list(map(int,report['output']))


def sources(folder):
    manifest = read(folder/'sources.json')
    for name,h in manifest.items():
        check(digest(ROOT/name)==h,name,'drift')
    if (folder/'snapshot.zip').is_file():
        with zipfile.ZipFile(folder/'snapshot.zip') as z:
            check(sorted(z.namelist())==sorted(manifest),'members')
            for k,h in manifest.items():
                check(sha256(z.read(k)).hexdigest()==h,k,'snapshot')


def combine(records):
    return dict(calls=len(records),steps=sum(r['steps'] for r in records),
                peak=max(r['peak'] for r in records),wall_ns=sum(r['wall_ns'] for r in records),
                input_bytes=sum(r['input_bytes'] for r in records),
                stdout_bytes=sum(r['stdout_bytes'] for r in records),
                intermediate_words=sum(len(r['trace'])-4 for r in records[:-1]))


def verify_split(packet,stages,rows):
    mode,r,b,f,c,m,source,image,_,app,data = unpack(packet)
    tasks = [(app,b,512,300),(data,f,c,m)]
    if mode==3:
        tasks.insert(0,(source,r,512,300))
    for (values,fuel,cap,slots),out,row in zip(tasks,stages,rows,strict=True):
        request = [1,8,len(source),len(image),len(values),fuel,cap,slots]+source+image+values
        check(row['packet']==request and row['trace']==out,'split request or result')
        source,image = values,row['trace'][4:]


def terminal(trace,mode):
    """Only a successful final stage may have a payload. Empty output is valid."""
    depth = {2:2,3:3,4:3,5:1}.get(mode,1)
    for start in range(0,4*depth,4):
        check(len(trace)>=start+4,'missing header')
        if trace[start]:
            check(len(trace)==start+4,'leaked payload')
            return trace[start:]
        check(trace[start+3]==0,'return value')
    check(len(trace)==4*depth+trace[4*depth-2],'wrong count')
    return trace[4*depth-4:]


def audit_main(folder):
    sources(folder)
    table = read(folder/'rows.json')
    rows = {}
    with gzip.open(folder/'raw.jsonl.gz') as log:
        for line in log:
            row = json.loads(line)
            name = row['name']
            split = name.startswith('split/')
            raw = decode(row)
            check(name not in rows and row['seq']==len(rows)+1 and row['code']==0,name)
            check(row['role']==('s0-split' if split else 's0-chain') and not raw['stdin'],name)
            program = 'verify_run.cclng' if split else 'chain.cclng'
            check(row['args'][1:]==['run',program,'--no-project','--input','frame.txt','--json',
                                   '--steps','24000000'],name,'argv')
            report = json.loads(raw['stdout'])
            stats = report['stats']
            check(report['fault'] is None and not stats['live_bytes'] and not stats['live_buffers'],name)
            metrics = dict(trace=decoded_out(report),steps=stats['steps'],peak=stats['peak_bytes'])
            check(all(table[name][k]==v for k,v in metrics.items()),name,'metrics')
            rows[name] = dict(**metrics,packet=ints(raw['frame.txt']),input_bytes=len(raw['frame.txt']),
                              stdout_bytes=len(raw['stdout']),wall_ns=row['wall_ns'])
    check(len(rows)==87 and set(rows)==set(table),'calls')
    matrix = {}
    counts = Counter()
    pairs = {'events','one-root','invalid-event','output-limit','read','fresh'}
    compared = set()
    for key,row in rows.items():
        if key.startswith('split/'):
            continue
        packet = row['packet']
        trace,stages = expected(packet)
        check(trace==row['trace'],key,'independent replay')
        final = terminal(trace,packet[0])
        delivery = None if final[0] else final[4:]
        check(delivery==table[key]['delivered'],key,'acceptance')
        counts[str(final[0])] += 1
        group,mode = key.split('/')
        if group in pairs:
            costs = matrix.setdefault(group,{})
            costs[mode] = combine([row])
            if mode in ('2','3'):
                ids = [f'split/{key}/{j}' for j in range(int(mode))]
                split = [rows[name] for name in ids]
                verify_split(packet,stages,split)
                compared.update(ids)
                costs['split'+mode] = combine(split)
        if group in ('events','one-root','withdraw-other','empty','invalid-event','renamed','restore'):
            status,payload = event_counts(unpack(packet)[-1])
            check(status==final[0] and payload==final[4:],key,'active roots')
    check(compared=={k for k in rows if k.startswith('split/')},'unmatched')
    required = {'2','3','4','5','split2','split3'}
    check(set(matrix)==pairs and all(set(c)==required for c in matrix.values()),'grid')
    for k in pairs:
        base = rows[k+'/5']['trace']
        for mode,n in [('2',4),('3',8),('4',8)]:
            check(rows[k+'/'+mode]['trace'][n:]==base,k,mode,'outcomes')
    for a in ('events','restore'):
        check(rows[a+'/4']['trace']==[0,8956,388,0,0,1670,112,0,0,110,7,0,1,1,2,1,1,0,1],a)
    check(rows['events/4']['packet']==ints((ROOT/'examples/b5/events.txt').read_bytes()),'demo frame')
    bad,masked = (rows[k+'/4'] for k in ('replace-defect','masked'))
    check(bad['trace'][:8]==masked['trace'][:8] and bad['trace'][8:]==[9,0,0,0]
          and masked['trace'][12:]==[-43] and rows['read/4']['trace'][12:]==[-43],'substitution')
    check(rows['bounds/4']['trace'][12:]==[-2**31],'maximal segments')
    policy = read(folder/'policy.json')
    check(set(policy)=={'revoked','epoch','other-call','packet'} and all(policy.values()),'permit')
    totals = {mode:{key:sum(v[mode][key] for v in matrix.values())
                    for key in ('calls','input_bytes','stdout_bytes','intermediate_words','steps','wall_ns')}
              for mode in sorted(required)}
    for mode in totals:
        totals[mode]['max_peak'] = max(v[mode]['peak'] for v in matrix.values())
    return dict(calls=len(rows),fused=sum(counts.values()),statuses=dict(counts),paired=len(pairs),
                totals=totals,matrix=matrix)


def audit_minimal():
    folder = BASE/'minimal'
    sources(folder)
    summary = read(folder/'summary.json')
    exe = read(BASE/'public-01/environment.json')['s0']
    demo = (ROOT/'examples/b5/events.txt').read_bytes()
    t = ints((ROOT/'examples/b2d/table.ma').read_bytes())
    p = ints((ROOT/'examples/b2d/prefix.ma').read_bytes())
    targets = {'P-P':(p,[]),'P-T':(p,t),'T-P':(t,p)}
    for k,v in summary.items():
        log = read(folder/(k+'.json'))
        raw = decode(log)
        req = raw['request']
        files = {'ccl.exe':exe,'chain.cclng':digest(ROOT/'examples/b5/chain.cclng'),
                 'request.txt':sha256(req).hexdigest()}
        check(log['files']==log['post']==files and log['argv']==
              ['run','chain.cclng','--no-project','--input','request.txt','--json','--steps',str(v['limit'])],k)
        report = json.loads(raw['stdout'])
        trace = decoded_out(report)
        check(trace==v['observed'] and v['steps']==report['stats']['steps'] and v['fault']==report['fault'],k)
        if k in targets:
            mode,*_,src,image,alternate,app,data = unpack(ints(req))
            check(mode==4 and not image and (src,alternate)==targets[k] and app==unpack(ints(demo))[-2],k)
            check(trace[12:]==event_counts(data)[1],k,'events')
        else:
            check(req==demo,k,'original')
        exact,_ = expected(ints(req))
        if k.startswith('during-'):
            check(log['code']!=0 and report['fault']['code']=='E_STEPS' and v['accepted'] is None
                  and trace==exact[:len(trace)],k,'failed process')
        else:
            check(log['code']==0 and report['fault'] is None and trace==exact and
                  v['accepted']==trace[12:] and len(trace)>12,k,'delivery')
    check(set(summary)==set(targets)|{'demo','during-build','during-output','restart'},'coverage')
    check(summary['during-output']['observed']==summary['demo']['observed']==summary['restart']['observed']
          and summary['during-output']['accepted'] is None,'late failure')
    return dict(calls=len(summary),late_fault_same_output=True,
                transitions={k:summary[k]['observed'][:8] for k in sorted(targets)})


def audit():
    result = audit_main(BASE/'public-01')
    result['minimal'] = audit_minimal()
    return result


if __name__=='__main__':
    if sys.argv[1:]==['--record']:
        with action('review') as (folder,_,__):
            result = audit()
            write(folder/'results.json',result)
    elif not sys.argv[1:]:
        result = audit()
        check(result==read(BASE/'review/results.json'),'drift')
    else:
        raise SystemExit('use without arguments to audit saved evidence')
    print(result['statuses'], result['totals'])
