"""Public B20 protocol. Rebuild authority independently from the scheduled task."""
from collections import Counter
from hashlib import sha256
from time import perf_counter_ns

from experiments.b18.link import need
from experiments.b20 import verify
from experiments.b20.workload import CASES,PLANNER,assemble,caller,downstream,fixed,history


def authorize(task,policy,bank,controls,edits,program,record,packet):
    _,variant,target = task
    original = caller(variant)
    required = verify.plan(original,'all' if policy=='all' else 'need')
    if required==[-1]:
        return 'invalid'
    if edits!=required:
        return 'patch'
    if program!=verify.worker(original,required):
        return 'program'
    reference = bank['reverse' if target.startswith('reverse/') else 'exact']
    if record!=reference:
        return 'source'
    n = len(reference.words)
    if packet[:n+1]!=(n,*reference.words):
        return 'words'
    if packet[n+1:]!=controls[target][0]:
        return 'input'
    return 'allow'


def inject(fault,source,proposal,bank):
    plan,program,record,packet = proposal
    if fault=='extra':
        plan = verify.plan(source,'all')
        program = assemble(source,plan)
    elif fault=='omit':
        plan = [1,plan[1]-1,*plan[2:-2]]
        program = assemble(source,plan)
    elif fault=='offset':
        plan = plan.copy()
        plan[2] += 1
    elif fault=='program':
        program = program.replace(b'pc = 0',b'pc = 1',1)
    elif fault=='source':
        record = bank['cosmetic']
    elif fault=='words':
        packet = (packet[0],*bank['skip'].words,*packet[packet[0]+1:])
    elif fault=='input':
        packet = (*packet[:-1],packet[-1]+1)
    else:
        raise ValueError(fault)
    return plan,program,record,packet


def batch(call,pre):
    schedule = CASES['pre' if pre else 'main']
    rows,ns = {},{}
    start = perf_counter_ns()
    bank,controls = history()
    ns['registry'] = perf_counter_ns()-start
    planner = PLANNER.read_bytes()
    for task in schedule:
        label,variant,target = task
        source = caller(variant)
        if label in CASES['scan']:
            count, = call('scan/'+label,planner,(2,*source))
            need(count>0 and count%4==0,'scan')
            rows['scan/'+label] = dict(sites=count//4)
        for policy in ('need','all','fixed'):
            key = policy+'/'+label
            if policy=='fixed':
                start = perf_counter_ns()
                edits = fixed(source)
                ns['static/'+key] = perf_counter_ns()-start
            else:
                edits = call('plan_'+key,planner,(int(policy=='all'),*source))
            row = rows[key] = dict(edits=edits,caller=sha256(source).hexdigest())
            if edits==[-1]:
                need(verify.plan(source,policy)==[-1],'false refusal',key)
                row['gate'] = 'refused'
                continue
            start = perf_counter_ns()
            program = assemble(source,edits)
            record = bank['reverse' if target.startswith('reverse/') else 'exact']
            packet = (len(record.words),*record.words,*downstream(target))
            ns['build/'+key] = perf_counter_ns()-start

            def submit(tag,proposal,journal):
                patch,image,receipt,frame = proposal
                tick = perf_counter_ns()
                decision = authorize(task,policy,bank,controls,patch,image,receipt,frame)
                ns['check/'+tag] = perf_counter_ns()-tick
                journal.update(gate=decision,program=sha256(image).hexdigest(),seq=receipt.seq,
                               packet=sha256(str(frame).encode('ascii')).hexdigest())
                if decision=='allow':
                    values = call('use_'+tag,image,frame)
                    need(values==controls[target][1],'different trace or result',tag)
                    journal.update(calls=values.count(-10),reads=sum(v<=-100 for v in values),
                                   result=values[values.index(-20)+1:])
                return decision

            proposal = edits,program,record,packet
            decision = submit(key,proposal,row)
            if policy=='fixed':
                need((decision=='allow')==(edits==verify.plan(source,'need')),'fixed authority',key)
            else:
                need(decision=='allow','failed authorization',key,decision)
            if policy=='need':
                for fault in CASES['faults'].get(label,[]):
                    tag = 'reject/'+label+'/'+fault
                    rows[tag] = {}
                    outcome = submit(tag,inject(fault,source,proposal,bank),rows[tag])
                    need(outcome==('patch' if fault in ('extra','omit','offset') else fault),'injection',tag)

    def edits_for(policy,label):
        return rows[policy+'/'+label]['edits'][1]
    if pre:
        need(edits_for('need','base')==7 and edits_for('need','late')==9
             and edits_for('all','late')>9 and rows['fixed/late']['gate']=='patch'
             and rows['need/absent']['gate']=='refused','precheck')
    else:
        need(rows['need/original']==rows['need/restore'] and
             rows['need/firstpath']['program']!=rows['need/otherpath']['program'] and
             rows['need/unrelated']['gate']=='allow' and rows['all/unrelated']['gate']=='refused'
             and edits_for('need','recursive')<edits_for('all','recursive'),'main gate')
    return dict(rows=rows,ns=ns)


def summarize(result):
    rows,times = result['rows'],result['ns']
    costs = Counter()
    for key,value in times.items():
        parts = key.split('/')
        costs['/'.join(parts[:2])] += value
    policies = {}
    for policy in ('need','all','fixed'):
        group = [v for k,v in rows.items() if k.startswith(policy+'/')]
        used = [r for r in group if r['gate']=='allow']
        policies[policy] = dict(decisions=Counter(r['gate'] for r in group),
                                edits=sum(r['edits'][1] for r in used),
                                definitions=sum(r['edits'][3::2].count(1) for r in used),
                                calls=sum(r['calls'] for r in used),reads=sum(r['reads'] for r in used))
    return dict(methods=policies,ns=costs,
                injections=Counter(v['gate'] for k,v in rows.items() if k.startswith('reject/')))
