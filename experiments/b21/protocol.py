"""CCL -> CCL -> CCL. Only transport a successful image; no host completion."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from time import perf_counter_ns
import json

from experiments.b18 import link
from experiments.b18.link import once,need
from experiments.b19.permit import evidence
from experiments.b20 import verify
from experiments.b20.workload import PLANNER,VM,assemble,downstream,fixed
from experiments.b21.authority import source,split_check,authorize

CASES = json.loads(Path(__file__).with_name('cases.json').read_bytes())
SEPARATE = link.EX/'b21/separate.cclng'
ASSEMBLE = link.EX/'b21/assemble.cclng'


def digest(data):
    return sha256(data).hexdigest()


def baseline(raw,method,edits,record,data):
    """For controls only. Neither these bytes nor their locations enter the CCL proposal."""
    body = once(raw,link.ORIGINAL.encode(),b'')
    image = assemble(body,edits if method=='dynamic' else fixed(body))
    image = once(image,b'    print(status)',b'    print(-20)\n    print(status)')
    if method=='dynamic':
        return image,(len(record.words),*record.words,*data)
    literal = b'    let tape = ['+b','.join(b'%d'%x for x in record.words)+b']\n'
    image = once(image,link.ENTRY.replace('FRAME','d').encode(),literal+b'    let d = read_ints()\n')
    return image,data


def boundary(raw,split):
    # Move the last removed LF to the retained segment. Round-trip bytes stay the same.
    _,p,n = split[:3]
    bad = split[:]
    bad[2] -= 1
    bad.insert(3+n-1+p,bad.pop(3+n-1))
    piece,rest = bad[3:3+n-1],bad[3+n-1:]
    need(bytes(rest[:p]+piece+rest[p:])==raw and split_check(raw,bad)=='boundary','split injection')
    return dict(gate='boundary',from_index=3+n-1,to_index=3+n-1+p,new_length=n-1,offset=p)


def inject(kind,image,record,data,bank,previous):
    change = {}
    if kind=='receipt':
        record = bank['again_exact']
    elif kind=='input':
        change = dict(input_index=len(data)-1,old=data[-1],new=data[-1]+1)
        data = (*data[:-1],data[-1]+1)
    elif kind=='exchange':
        image,record,data = previous
        change = dict(replay='static/original')
    else:
        if kind=='short':
            p,old,new = len(image)-1,image[-1:],b''
        elif kind=='extra':
            p,old,new = len(image),b'',b'\n'
        else:
            old,new = {'literal':(b'let tape = [1,26,',b'let tape = [1,25,'),
                       'operator':(b'pc = 0',b'pc = 1'),
                       'route':(b'through(tape,d)',b'through(d)'),
                       'fragment':(b'if op == 5:',b'if op == 6:')}[kind]
            need(image.count(old)==1,'unique mutation',kind)
            p = image.index(old)
        change = dict(byte=p,before=list(old),after=list(new))
        image = image[:p]+new+image[p+len(old):]
    return image,record,data,change


def batch(call,pre):
    start = perf_counter_ns()
    bank,controls = evidence()
    ns = dict(registry=perf_counter_ns()-start)
    rows = {}
    first = None
    for task in CASES['pre' if pre else 'main']:
        key,variant,target = task
        raw = source(variant)
        record = bank[target.split('/')[0]]
        data = tuple(downstream(target))
        split = call('separate/'+key,SEPARATE.read_bytes(),raw)
        tick = perf_counter_ns()
        gate = split_check(raw,split)
        ns['split/'+key] = perf_counter_ns()-tick
        row = rows[key] = dict(source=digest(raw),split=gate,faults={})
        need(gate=={'duplicate':'definition','missing':'definition','altered':'body'}.get(variant,'allow'),
             'split or identity',key,gate)
        if gate!='allow':
            continue
        body = bytes(split[3+split[2]:])
        edits = call('plan/'+key,PLANNER.read_bytes(),(0,*body))
        tick = perf_counter_ns()
        need(edits==verify.plan(body,'need') and (edits==[-1])==(variant=='collision'),'plan',key)
        ns['verify_plan/'+key] = perf_counter_ns()-tick
        row.update(offset=split[1],removed=split[2],body=digest(body),edits=edits)
        if edits==[-1]:
            continue
        vm = VM.read_bytes()
        frame = (*edits,*record.words,len(vm),*vm,*body)
        output = call('assemble/'+key,ASSEMBLE.read_bytes(),frame)
        need(output and all(type(b) is int and 0<=b<=127 for b in output),'incomplete emission')
        image = bytes(output)

        def submit(method,unit,receipt,packet,tag):
            tick = perf_counter_ns()
            decision = authorize(task,method,bank,controls,receipt,unit,packet)
            ns['check_'+tag] = perf_counter_ns()-tick
            item = dict(gate=decision,program=digest(unit),size=len(unit),receipt=receipt.seq,
                        input=digest(str(packet).encode('ascii')))
            if decision=='allow':
                actual = call('use_'+tag,unit,packet)
                need(actual==controls[target][1],'access or result mismatch',tag)
                item.update(matches=actual.count(-10),pairs=sum(x<=-100 for x in actual),
                            result=actual[actual.index(-20)+1:])
            return item

        row['static'] = submit('static',image,record,data,'static/'+key)
        need(row['static']['gate']=='allow','unapproved candidate',key)
        if key=='original':
            first = (image,record,data)
        for fault in CASES['inject'].get(key,[]):
            if fault=='boundary':
                row['faults'][fault] = boundary(raw,split)
                continue
            alt,receipt,packet,change = inject(fault,image,record,data,bank,first)
            denied = submit('static',alt,receipt,packet,'fault/'+key+'/'+fault)
            expected = 'receipt' if fault in ('receipt','exchange') else 'input' if fault=='input' else 'image'
            need(denied['gate']==expected,'fault injection',key,fault)
            row['faults'][fault] = dict(**denied,mutation=change)
        for method in ('dynamic','fixed'):
            tick = perf_counter_ns()
            program,packet = baseline(raw,method,edits,record,data)
            ns['build_'+method+'/'+key] = perf_counter_ns()-tick
            row[method] = submit(method,program,record,packet,method+'/'+key)
            expected = 'image' if method=='fixed' and variant in ('relay','renamed','combined') else 'allow'
            need(row[method]['gate']==expected,'control',method,key)

    if pre:
        need(rows['base']['static']['program']==rows['base']['fixed']['program']
             and rows['hop']['fixed']['gate']=='image','precheck')
    else:
        a,b = rows['original'],rows['opposite']
        need(a['static']==rows['restore']['static'] and a['source']==b['source']
             and a['static']['program']!=b['static']['program']
             and a['dynamic']['program']==b['dynamic']['program']
             and a['static']['result']==b['static']['result'] and a['static']['pairs']!=b['static']['pairs']
             and rows['moved']['offset']!=a['offset'],'counterfactuals')
    return dict(rows=rows,ns=ns)


def summarize(result):
    rows = result['rows']
    groups = {}
    for method in ('static','dynamic','fixed'):
        items = [row[method] for row in rows.values() if method in row and row[method]['gate']=='allow']
        groups[method] = dict(used=len(items),images=len({r['program'] for r in items}),
                              matches=sum(r['matches'] for r in items),pairs=sum(r['pairs'] for r in items),
                              status=Counter(str(r['result'][0]) for r in items))
    times = Counter()
    for k,t in result['ns'].items():
        times[k.split('/')[0]] += t
    return dict(ns=times,groups=groups,
                faults=Counter(f['gate'] for row in rows.values() for f in row['faults'].values()))
