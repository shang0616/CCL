"""B22: one immutable generator image and one input. No intermediate call-outs."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from time import perf_counter_ns
import json

from experiments.b18 import link
from experiments.b18.link import need,once
from experiments.b19.permit import evidence
from experiments.b20 import verify
from experiments.b20.workload import VM,downstream
from experiments.b21.authority import source,authorize

HERE = Path(__file__).resolve().parent
PROGRAM = link.EX/'b22/generate.cclng'
CASES = json.loads((HERE/'cases.json').read_bytes())
PREVIOUS = json.loads((HERE.parent/'b21/cases.json').read_bytes())['main']


def original(kind):
    if kind=='between':
        # Move the original definition past locate, preserving every other byte.
        block = link.ORIGINAL.encode()
        rest = once(link.B16.read_bytes(),block,b'')
        return once(rest,b'fn emit(',block+b'fn emit(')
    return source('original' if kind in ('badframe','badvm') else kind)


def inputs(kind,record):
    raw = original(kind)
    vm = VM.read_bytes()
    if kind=='badvm':
        vm = once(vm,b'fn dispatch(',b'fn replaced(')
    return (*record.words,0 if kind=='badframe' else len(vm),*vm,*raw)


def permit(task,bank,controls,frame,record,output,packet):
    # Use the *requested* source and receipt, never infer a request from the reply.
    key,kind,target = task
    wanted = bank[target.split('/')[0]]
    if record!=wanted:
        return 'receipt',None
    raw = original(kind)
    vm = VM.read_bytes()
    if frame!=(*wanted.words,len(vm),*vm,*raw):
        return 'frame',None
    block = link.ORIGINAL.encode()
    if raw.count(block)!=1 or raw.count(b'\nfn prefix(')!=1:
        return 'definition',None
    start = raw.index(block)
    if output[:3]!=[1,start,len(block)]:
        return 'boundary',None
    body = raw[:start]+raw[start+len(block):]
    expected = verify.plan(body,'need')
    if expected==[-1] or output[3:2+len(expected)]!=expected[1:]:
        return 'plan',None
    payload = output[2+len(expected):]
    if not payload or any(type(x) is not int or x<0 or x>127 for x in payload):
        return 'image',None
    image = bytes(payload)
    if kind=='between':
        # Only reuse the original reference if the entire retained caller agrees.
        if body!=source('original').replace(block,b''):
            return 'caller',None
        task = (key,'original',target)
    gate = authorize(task,'static',bank,controls,record,image,packet)
    return gate,image if gate=='allow' else None


def change(kind,submission,bank,first):
    frame,rec,out,data = submission
    out = list(out)
    note = {}
    if kind in ('offset','extent','plan','byte'):
        i = dict(offset=1,extent=2,plan=4,byte=4+2*out[3])[kind]
        note = dict(index=i,old=out[i],new=out[i]+1)
        out[i] += 1
    elif kind=='receipt':
        rec = bank['again_exact']
        note = dict(seq=rec.seq)
    elif kind=='frame':
        frame = (*frame[:-1],frame[-1]+1)
        note = dict(index=len(frame)-1,new=frame[-1])
    elif kind=='input':
        data = (*data[:-1],data[-1]+1)
        note = dict(index=len(data)-1,new=data[-1])
    elif kind=='truncated':
        note = dict(remove=out.pop())
    elif kind=='extra':
        note = dict(append=10)
        out.append(10)
    elif kind=='replay_header':
        need(first[2][1]!=out[1] and first[2][2:]==out[2:],'not the intended counterexample')
        note = dict(copy='original',header_words=4)
        out[:4] = first[2][:4]
    elif kind=='exchange':
        return first,dict(copy='original',whole=True)
    else:
        raise ValueError(kind)
    return (frame,rec,out,data),note


def batch(call,pre):
    schedule = CASES['pre'] if pre else PREVIOUS+CASES['append']
    program = PROGRAM.read_bytes()
    tick = perf_counter_ns()
    bank,controls = evidence()
    ns = {'registry':perf_counter_ns()-tick}
    rows = {}
    first = None
    for task in schedule:
        key,kind,target = task
        rec = bank[target.split('/')[0]]
        tick = perf_counter_ns()
        frame = inputs(kind,rec)
        ns['frame/'+key] = perf_counter_ns()-tick
        output = call('generate/'+key,program,frame)
        row = rows[key] = dict(words=len(frame),reply=len(output),faults={})
        if kind in CASES['stage']:
            need(output==[CASES['stage'][kind]],'unexpected failure stage',key,output[:6])
            row['stage'] = output[0]
            continue
        need(len(output)>4 and output[0]==1 and 1<=output[3]<=160,'unexpected reply',key,output[:6])
        row.update(stage=1,start=output[1],length=output[2],edits=output[3],receipt=rec.seq)
        packet = tuple(downstream(target))
        current = frame,rec,output,packet
        if key=='original':
            first = current

        def submit(label,args,entry):
            begin = perf_counter_ns()
            gate,image = permit(task,bank,controls,*args)
            ns[label] = perf_counter_ns()-begin
            entry['gate'] = gate
            if gate=='allow':
                values = call('use/'+label,image,args[3])
                need(values==controls[target][1],'trace mismatch',label)
                entry.update(image=sha256(image).hexdigest(),size=len(image),calls=values.count(-10),
                             pairs=sum(v<=-100 for v in values),result=values[values.index(-20)+1:])
            return gate

        decision = submit('permit/'+key,current,row)
        need(decision==('definition' if kind=='altered' else 'allow'),'approval',key,decision)
        if kind=='altered':
            need(first[2]==output and first[0]!=frame,'old definition was not erased')
        for fault in CASES['inject'].get(key,[]):
            injected,note = change(fault,current,bank,first)
            row['faults'][fault] = note
            result = submit('fault/'+key+'/'+fault,injected,note)
            expected = dict(offset='boundary',extent='boundary',replay_header='boundary',byte='image',
                            exchange='receipt',extra='image',truncated='image').get(fault,fault)
            need(result==expected,'fault released or misclassified',fault,result)
    if pre:
        need(rows['base']['edits']==7 and rows['hop']['edits']==9,'precheck')
    else:
        a,b,r = rows['original'],rows['opposite'],rows['restore']
        need(a['image']==r['image']==rows['between']['image']!=b['image'] and
             a['result']==b['result']==r['result'] and a['pairs']!=b['pairs'],'rebuild or order')
    return dict(rows=rows,ns=ns)


def summarize(result):
    rows = result['rows']
    accepted = [r for r in rows.values() if r.get('gate')=='allow']
    timings = Counter()
    for name,t in result['ns'].items():
        timings[name.split('/')[0]] += t
    return dict(stages=Counter(str(r['stage']) for r in rows.values()),
                gates=Counter(r['gate'] for r in rows.values() if 'gate' in r),
                faults=Counter(f['gate'] for r in rows.values() for f in r['faults'].values()),
                images=len({r['image'] for r in accepted}),
                matches=sum(r['calls'] for r in accepted),pairs=sum(r['pairs'] for r in accepted),
                results=Counter(str(r['result'][0]) for r in accepted),ns=timings)
