"""B19 public workload. The evaluator's compatibility list never enters a selector."""
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from time import perf_counter_ns
from types import MappingProxyType
import json

from experiments.b18 import link
from experiments.b18.link import need, once
from experiments.b18.protocol import request, targets
from experiments.b19.permit import authorize, evidence

HERE = Path(__file__).resolve().parent
C = json.loads((HERE/'cases.json').read_bytes())
SELECT = link.EX/'b19/select.cclng'
VM = link.EX/'b18/machine.cclng'
MODES = ('fixed','inspect')


def construct(alias,edit):
    # Start from the entire calling program, with its old definition removed.
    text = (link.LIB+link.REST).replace('prefix(',alias+'(')
    if edit == 'mixed':
        text = once(text,alias+'(d,b+bn,last)','south(d,b+bn,last)')
    if edit == 'comment':
        text = once(text,'not '+alias+'(d,b+bn,last):','false: # '+alias+'(d,b+bn,last)')
    return text.encode('ascii')


def assemble(caller,alias):
    # Preserve call-site names; insert just the tape argument, machine and I/O.
    body = caller.decode('ascii').removeprefix(link.LIB)
    body = body.replace(alias+'(d,',alias+'(tape,d,')
    for fun in ('locate','lower'):
        body = body.replace(fun+'(',fun+'(tape,')
        body = once(body,'fn '+fun+'(tape,','fn '+fun+'(tape: Array<I64>, ')
    body = once(body,'    let d = read_ints()\n',link.ENTRY.replace('FRAME','d'))
    body = once(body,'    print(status)','    print(-20)\n    print(status)')
    vm = VM.read_bytes().decode('ascii').replace('dispatch(',alias+'(')
    return (link.LIB+vm+'\n'+body).encode('ascii')


def scenario(case,bank):
    key,alias,bag,target,*extra = case
    edit = next(iter(extra),'')
    caller = construct(alias,edit)
    ids = C['renumber' if edit=='renumber' else 'ids']
    need(set(ids)==set(bank) and len(ids)==len(set(ids.values())) and min(ids.values())>0,'receipt collision')
    entries = C['updated' if edit=='updated' else 'interfaces'][:]
    if edit=='invert':
        entries.reverse()
    if edit=='duplicate':
        entries.append([alias,3,None,'reverse'])
    rules = tuple((name,role,bank[pin].origin if pin else 0,bank[default].origin)
                  for name,role,pin,default in entries)
    offers = MappingProxyType({ids[label]:bank[label] for label in C['bags'][bag]})
    return caller,rules,offers,ids


def frame(mode,caller,rules,offers):
    data = [mode,len(caller),*caller,len(rules)]
    for name,role,pin,default in rules:
        data.extend([len(name),*name.encode(),role,pin,default if mode==0 else 0])
    data.append(len(offers))
    for token,record in offers.items():
        data.extend([token,record.origin,*record.words])
    return data


def oracle(case,mode,bank):
    """Offline small alternative. Manual list of source versions, independent of word layout."""
    _,alias,bag,_,*extra = case
    edit = next(iter(extra),'')
    entries = C['updated' if edit=='updated' else 'interfaces']
    rows = [r for r in entries if r[0]==alias]
    if edit in ('mixed','comment','duplicate') or len(rows)!=1:
        return [-1]
    _,role,pin,preferred = rows[0]
    allowed = {1:{'exact','cosmetic','reverse','swapped'},2:{'exact','cosmetic'},3:{'reverse'}}[role]
    ids = C['renumber' if edit=='renumber' else 'ids']
    valid = []
    for label in C['bags'][bag]:
        source = label.removeprefix('again_')
        if source in allowed and (not pin or pin==source) and (mode or preferred==source):
            valid.append(ids[label])
    return [role,bank[pin].origin if pin else 0,min(valid,default=0)]


def programs():
    out = {'select':SELECT.read_bytes()}
    for k,alias,bag,target,*edit in C['pre']+C['main']:
        if not edit or edit[0] not in ('mixed','comment','duplicate'):
            out[alias] = assemble(construct(alias,''),alias)
    return out


def run(call,pre):
    begin = perf_counter_ns()
    bank, controls = evidence()
    samples = targets()
    registry_ns = perf_counter_ns()-begin
    rows, timings = {}, {}
    group = 'pre' if pre else 'main'
    for case in C[group]:
        key,alias,_,target = case[:4]
        caller,rules,offers,ids = scenario(case,bank)
        for mode,method in enumerate(MODES):
            name = method+'/'+key
            proposal = call(name,'select',frame(mode,caller,rules,offers))
            row = rows[name] = dict(proposal=proposal,caller=sha256(caller).hexdigest())
            chosen = proposal[2] if len(proposal)==3 else 0
            worker = assemble(caller,alias) if chosen else None

            def submit(label,offer,delivery):
                # Same boundary for injected and normal submissions. No fallback.
                start = perf_counter_ns()
                result = authorize(caller,rules,offers,offer,delivery,worker)
                timings[label] = perf_counter_ns()-start
                journal = dict(submitted=offer,seq=delivery.seq,gate=result,
                               words=sha256(str(delivery.words).encode()).hexdigest())
                if result=='allow':
                    need(worker==programs()[alias],'consumer drift')
                    data = request(*samples[target])
                    packet = (len(delivery.words),*delivery.words,*data)
                    actual = call('use_'+label,alias,packet)
                    original = next(k for k,r in bank.items() if r==delivery)
                    baseline = original if original in ('reverse','swapped') else 'exact'
                    old_frame,expected = controls[baseline+'/'+target]
                    need(tuple(data)==old_frame and actual==expected,'changed trace or result',label)
                    journal.update(control=baseline+'/'+target,invocations=actual.count(-10),
                                   reads=sum(v<=-100 for v in actual),result=actual[actual.index(-20)+1:])
                return journal

            if chosen:
                item = submit(name,proposal,offers[chosen])
                need(item['gate']=='allow','invalid proposal',name,item)
                row.update(item)
            # Compare with offline control only after real decisions and handoff.
            need(proposal==oracle(case,mode,bank),'selection mismatch',name,proposal)
            if mode:
                for test,task,kind,arg in C['pre_faults' if pre else 'faults']:
                    if task!=key:
                        continue
                    offer = proposal.copy()
                    if kind=='proposal':
                        offer[2] = ids[arg]
                        delivery = bank[arg]
                    elif kind=='delivery':
                        delivery = bank[arg]
                    elif kind=='payload':
                        delivery = replace(offers[chosen],words=bank[arg].words)
                    else:
                        need(kind=='request' and arg=='south','unknown fault')
                        offer = [3,0,ids['reverse']]
                        delivery = bank['reverse']
                    label = 'fault/'+test
                    rows[label] = submit(label,offer,delivery)
                    need(rows[label]['gate']!='allow','fault accepted',label)
    need(sum(k.startswith('fault/') for k in rows)==len(C['pre_faults' if pre else 'faults']),'fault coverage')
    return dict(rows=rows,registry_ns=registry_ns,gate_ns=timings)
