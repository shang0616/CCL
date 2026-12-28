"""One source-driven build, separate paired controls. Only gated images may run."""
from collections import Counter
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import re
from time import perf_counter_ns

from experiments.b16.review import decode
from experiments.b18 import link
from experiments.b18.link import need,once
from experiments.b18.protocol import request,targets
from experiments.b20.workload import VM
from experiments.b21.authority import source
from experiments.b23.authority import Request,Delivery,permit,policy,split

PROGRAM = link.EX/'b23/generate.cclng'
STAGED = link.EX/'b22/generate.cclng'
CASES = json.loads(Path(__file__).with_name('cases.json').read_bytes())


def tool(caller,variant):
    raw = source(caller)
    if variant=='exact':
        return raw
    defs = link.versions()
    orig = link.ORIGINAL
    defs['rename'] = re.sub(r'\bj\b','x',orig)
    defs['long'] = re.sub(r'\bj\b','offset',orig)
    mixed = once(defs['reverse'],'d[p+cursor] != key[cursor]','key[cursor] != d[p+cursor]')
    defs['mixed'] = re.sub(r'\bcursor\b','scan',mixed)
    defs['unsupported'] = once(orig,'j = j+1','j = j*1')
    defs['tail'] = once(orig,'    return true\n','    return true\n    return false\n')
    return once(raw,orig.encode(),defs[variant].encode())


def direct(raw):
    _,block,_ = split(raw)
    spy = once(raw,block,link.traced(block.decode('ascii')).encode())
    return once(spy,b'    print(status)\n',b'    print(-20)\n    print(status)\n')


def inject(kind,delivery,first):
    out = list(delivery.output)
    body = 4+2*out[3]
    if kind=='exchange':
        need(delivery.output==first.output and delivery.frame!=first.frame,'alias control')
        return first,'frame',dict(copy='original')
    if kind=='contract':
        return replace(delivery,policy='any'),'contract',dict(policy='any')
    if kind in ('frame','input'):
        attr = 'frame' if kind=='frame' else 'packet'
        data = getattr(delivery,attr)
        return replace(delivery,**{attr:(*data[:-1],11)}),kind,dict(index=len(data)-1,new=11)
    if kind=='replay':
        need(out[3]==first.output[3],'structural alignment')
        out[body:] = first.output[body:]
        return replace(delivery,output=tuple(out)),'translation',dict(payload='original')
    if kind=='truncated':
        return replace(delivery,output=tuple(out[:-1])),'image',dict(removed=out[-1])
    literal = b'    let tape = ['
    tape = body+bytes(out[body:]).index(literal)+len(literal)
    i = dict(tape=tape,offset=1,plan=4,image=body)[kind]
    note = dict(index=i,old=out[i],new=out[i]+1)
    out[i] += 1
    gate = dict(offset='boundary',tape='translation').get(kind,kind)
    return replace(delivery,output=tuple(out)),gate,note


def batch(call,pre):
    program,vm = PROGRAM.read_bytes(),VM.read_bytes()
    builder = (link.LIB+link.ORIGINAL+link.BUILD).encode()
    staged = STAGED.read_bytes()
    rows,ns = {},{}
    first = None
    samples = targets()
    for key,caller,variant,sample,rule,expected in CASES['pre' if pre else 'main']:
        def timed(label,fn,*args):
            tick = perf_counter_ns()
            v = fn(*args)
            ns[label+'/'+key] = perf_counter_ns()-tick
            return v

        raw = tool(caller,variant)
        name,data = samples[sample]
        req = Request(raw,rule,tuple(request(name,data)))
        frame = timed('frame',lambda:(len(vm),*vm,*raw))
        reply = tuple(call('generate/'+key,program,frame))
        row = rows[key] = dict(source=sha256(raw).hexdigest(),policy=rule,stage=reply[0],
                               words=len(frame),reply=len(reply),faults={})
        if expected.startswith('-'):
            need(reply==(int(expected),),'incorrect stage',key,reply[:5])
            continue
        need(len(reply)>4 and reply[0]==1,'no output',key,reply[:5])
        delivery = Delivery(frame,rule,req.packet,reply)
        if key=='original':
            first = delivery
        gate,words,image = timed('permit',permit,req,delivery)
        need(gate==expected and words is not None,'gate',key,gate)
        row.update(start=reply[1],length=reply[2],edits=reply[3],gate=gate,tape=words)
        for fault in CASES['inject'].get(key,[]):
            bad,want,note = inject(fault,delivery,first)
            decision,_,denied = timed('inject/'+fault,permit,req,bad)
            need(decision==want and denied is None,'bad transfer',key,fault,decision)
            row['faults'][fault] = dict(gate=decision,**note)

        # The fresh B18 control starts only after the fused response and gate.
        seed_input = timed('seed_frame',request,'prefix',raw)
        result = call('seed/'+key,builder,seed_input)
        need(result==[-20,*words],'standalone compiler disagreed',key,result[:8])
        seed = tuple(result[1:])
        early = timed('early',policy,raw,list(seed),rule)
        row['early'] = early
        need(early==gate,'control disagreement',key)
        if early!='allow':
            need(image is None,'forbidden image')
            continue
        other = timed('stage_frame',lambda:(*seed,len(vm),*vm,*raw))
        packed = tuple(call('assemble/'+key,staged,other))
        check = Delivery(other,rule,req.packet,packed)
        gate2,_,second = timed('permit2',permit,req,check,seed)
        need(gate2=='allow' and second==image and packed==reply,'different assembly',key)
        # Both generated images and inputs are identical. Charge this execution to either route.
        values = call('use/'+key,image,req.packet)
        observed = timed('observe',direct,raw)
        trace = call('direct/'+key,observed,req.packet)
        plain = call('plain/'+key,raw,req.packet)
        need(values==trace and -9 not in values and values.count(-20)==1,'read order',key)
        want = {'fake':[-2],'type':[-4]}.get(sample)
        if want is None:
            want = decode(data,name)
        need(values[values.index(-20)+1:]==plain==want,'result',key)
        row.update(image=sha256(image).hexdigest(),size=len(image),calls=values.count(-10),
                   pairs=sum(x<=-100 for x in values),result=plain)
    if pre:
        need(rows['base']['tape']!=rows['back']['tape'],'direction ignored')
    else:
        a,b,c,d,e = [rows[k] for k in ('original','backward','alias','operands','restore')]
        need(a['result']==b['result']==c['result']==d['result']==e['result'] and
             a['image']==c['image']==e['image'] and a['pairs']!=b['pairs'] and
             a['source']==e['source']!=c['source'] and
             len({r['image'] for r in (a,b,d)})==3,'controls')
    return dict(rows=rows,ns=ns)


def summarize(result):
    rows = list(result['rows'].values())
    used = [r for r in rows if r.get('gate')=='allow']
    ns = Counter()
    for name,value in result['ns'].items():
        ns[name.split('/')[0]] += value
    return dict(stages=Counter(str(r['stage']) for r in rows),
                gates=Counter(r['gate'] for r in rows if 'gate' in r),
                faults=Counter(f['gate'] for r in rows for f in r['faults'].values()),
                tapes=len({tuple(r['tape']) for r in rows if 'tape' in r}),
                images=len({r['image'] for r in used}),matches=sum(r['calls'] for r in used),
                pairs=sum(r['pairs'] for r in used),ns=ns)
