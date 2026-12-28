"""Read-only comparison with B21. Never imported into a generator or its consumer."""
from base64 import b64decode
from collections import Counter
import gzip
import json

from experiments.b18.link import need
from experiments.b22.protocol import PROGRAM

PARENT = PROGRAM.parents[2]/'docs/evidence/b21'
OLD = [PARENT/f'{phase}/raw.jsonl.gz' for phase in ('precheck-01','run')]


def logs(path):
    result = {}
    with gzip.open(path) as stream:
        for row in map(json.loads,stream):
            item = {k:b64decode(v,validate=True) for k,v in row['raw'].items()}
            doc = json.loads(item['stdout'])
            key = row['name']
            need(not doc['fault'] and not row['code'] and key not in result,'raw',key)
            result[key] = (list(map(int,item['frame.txt'].splitlines())),list(map(int,doc['output'])),
                           item['unit.cclng'],dict(processes=1,steps=doc['stats']['steps'],
                           peak_buffer=doc['stats']['peak_bytes'],explicit_copies=doc['stats']['explicit_copy_elements'],
                           process_ns=row['wall_ns'],host_write_ns=row['write_ns'],program_bytes=len(item['unit.cclng']),
                           input_bytes=len(item['frame.txt']),stdout_bytes=len(item['stdout'])))
    return result


def totals(records):
    result = Counter()
    for r in records:
        result.update(r[3])
    result['peak_buffer'] = max(r[3]['peak_buffer'] for r in records)
    return result


def compare(folder,pre):
    ref = logs(OLD[0 if pre else 1])
    new = logs(folder/'raw.jsonl.gz')
    past,now,prior_fail,current_fail = [],[],[],[]
    pairs = []
    fixed = []
    for name,sep in ref.items():
        if not name.startswith('separate/'):
            continue
        key = name.split('/')[1]
        fused = new['generate/'+key]
        frame,out = fused[:2]
        need(frame[55+frame[54]:]==sep[0],'source drift',key)
        planning = ref.get('plan/'+key)
        assembled = ref.get('assemble/'+key)
        if assembled is None:
            prior_fail.extend([sep]+([planning] if planning else []))
            current_fail.append(fused)
            need('use/permit/'+key not in new,'executed old refusal',key)
            continue
        stripped,plan = sep[1],planning[1]
        need(out==[1,*stripped[1:3],*plan[1:],*assembled[1]],'different artifact or obligations',key)
        need(assembled[0]==[*plan,*frame[:55+frame[54]],*stripped[3+stripped[2]:]],'different input',key)
        used = new['use/permit/'+key]
        old_use = ref['use_static/'+key]
        need(used[:3]==old_use[:3] and bytes(assembled[1])==used[2],'execution drift',key)
        if 'use_fixed/'+key in ref:
            need(used[:3]==ref['use_fixed/'+key][:3],'fixed mismatch',key)
            fixed.append(key)
        pairs.append(key)
        past.extend([sep,planning,assembled])
        now.append(fused)
    return dict(paired=pairs,same_fixed=fixed,old=totals(past),single=totals(now),
                old_rejected=totals(prior_fail),single_rejected=totals(current_fail))
