"""B24. Real whole B23 pairs, explicit interventions, no consumer execution."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
from time import perf_counter_ns

from experiments.b18.link import EX,need,once
from experiments.b18.protocol import request,targets
from experiments.b22.compare import logs
from experiments.b24.review import reference,unpack,outer

HERE = Path(__file__).resolve().parent
PROGRAM = EX/'b24/check.cclng'
ARCHIVE = EX.parent/'docs/evidence/b23/run/raw.jsonl.gz'
CASES = json.loads((HERE/'cases.json').read_bytes())
TABLE = re.compile(rb'^    let tape = \[([0-9,]+)\]$',re.M)
NAMES = {-1:'invalid',-2:'source',-3:'image',-4:'unfinished',0:'different'}
APPLIES = {1:'ok',2:'coverage',3:'order'}


def bank():
    log = logs(ARCHIVE)
    tasks = json.loads((HERE.parent/'b23/cases.json').read_bytes())['main']
    parents,known = {},{}
    for k,_,_,sample,rule,gate in tasks:
        frame,out,_,_ = log['generate/'+k]
        if out[0]!=1:
            continue
        raw = bytes(frame[frame[0]+1:])
        last = 4+2*out[3]
        image = bytes(out[last:])
        packet = tuple(request(*targets()[sample]))
        if gate=='allow':
            need(log['use/'+k][:3]==(list(packet),log['direct/'+k][1],image),'B23 binding')
        role = {'any':1,'forward':2}[rule]
        parents[k] = (raw,image,out[:last],frame,packet,role)
        label = {'translation':'source','allow':'ok'}.get(gate,gate)
        need(known.setdefault((raw,image,role),label)==label,'archive disagreement')
    need(parents.keys()==CASES['parents'].keys(),'unpaired archive')
    return parents,known


# PC and field (0 opcode, 1 operand), new value. No expected table enters the frame.
EDIT = {'ignored':(5,1,1),'exit':(11,1,24),'zero':(21,1,0),'loop':(24,1,9),
        'guard':(5,0,17),'index':(19,0,7),'cmp':(22,0,12),'initial':(6,0,0),
        'boundary':(4,0,10),'end':(25,0,14),'start':(0,0,2)}


def intervene(parents,key,mode):
    raw,image,_,_,_,rule = parents[key]
    line, = TABLE.finditer(image)
    text = line[1]
    words = list(map(int,text.split(b',')))
    if mode in EDIT:
        pc,field,new = EDIT[mode]
        i = 2+2*pc+field
        need(words[i]!=new,'no-op edit',mode)
        words[i] = new
    elif mode=='order_swap':
        words[34:46] = list(map(int,TABLE.search(parents['backward'][1])[1].split(b',')))[34:46]
    elif mode=='tighten':
        raw = once(raw,b'len(key) > len(d)',b'len(key) >= len(d)')
        words[10] = 11
    elif mode=='forward':
        rule = 2
    elif mode=='vm':
        image = once(image,b'var fuel = 4096',b'var fuel = 4095')
    elif mode=='caller':
        image = once(image,b'prefix(tape,d,p,head)',b'prefix(tape,d,0,head)')
    elif mode in ('newname','reserved'):
        block = raw[raw.index(b'fn prefix('):raw.index(b'fn locate(')]
        raw = once(raw,block,re.sub(rb'\bj\b',b'counter' if mode=='newname' else b'p',block))
    elif mode=='comments':
        raw = b'# fn prefix(d: Array<I64> ...\n'+raw
        image = b'# fn main():\n#    let tape = [1,26]\n'+image
    elif mode=='newstep':
        raw = once(raw,b'        j = j+1\n    return true\n\nfn locate(',
                   b'        j = j+2\n    return true\n\nfn locate(')
    elif mode=='binding':
        raw = once(raw,b'd[p+j] != key[j]',b'd[p+j] != key[k]')
    elif mode=='duplicate':
        raw += b'\n'+re.search(rb'^fn prefix\(.*?\n\n',raw,re.S|re.M)[0]
    elif mode=='twice':
        image += b'\n'+line[0]+b'\n'
    elif mode=='noncanonical':
        image = once(image,line[0],line[0].replace(b'[1,',b'[01,'))
    elif mode=='version':
        words[0] = 2
    elif mode=='count':
        words[1] = 25
    elif mode=='cut':
        words.pop()
    else:
        need(mode in ('same','truncated','padding','size','rule'),'unknown edit',mode)
    literal = b','.join(str(v).encode() for v in words)
    if text!=literal:
        image = once(image,text,literal)
    return raw,image,rule


def pack(raw,image,rule,fuel,mode):
    data = raw+image
    frame = [len(raw),len(image),rule,fuel]
    for i in range(0,len(data),4):
        frame.append(int.from_bytes(data[i:i+4],'little'))
    if mode=='truncated':
        frame.pop()
    if mode=='padding':
        need(len(data)%4,'no padding')
        frame[-1] += 256**(len(data)%4)
    if mode=='rule':
        frame[2] = 3
    if mode=='size':
        frame[0] = 16001
    return frame


def schedule(pre):
    if pre:
        return CASES['pre']
    original = [[k,k,'same',26,v] for k,v in CASES['parents'].items()]
    return original+CASES['independent']+CASES['extra']


def batch(call,pre):
    tick = perf_counter_ns()
    parents,known = bank()
    ns = dict(archive=perf_counter_ns()-tick)
    program = PROGRAM.read_bytes()
    rows = {}
    for label,key,mode,fuel,want in schedule(pre):
        def timed(role,fn,*args):
            tick = perf_counter_ns()
            result = fn(*args)
            ns[role+'/'+label] = perf_counter_ns()-tick
            return result
        raw,image,rule = intervene(parents,key,mode)
        frame = timed('pack',pack,raw,image,rule,fuel,mode)
        reply = call('check/'+label,program,frame)
        packet = timed('decode',unpack,frame)
        lookup = outside = 'unavailable'
        if packet is None:
            expected = [-1]
        else:
            need(packet==(raw,image,rule,fuel),'wire mismatch',label)
            lookup = timed('exact',known.get,(raw,image,rule),'unlisted')
            expected = timed('reference',reference,*packet)
            outside = timed('outer',outer,parents[key],raw,image,rule)
        need(reply==expected,'forward/inverse mismatch',label,reply,expected)
        status = APPLIES[reply[1]] if reply[0]==1 else NAMES[reply[0]]
        need(status==want,'case',label,status,want)
        if outside=='allow' and status!='unfinished':
            need(status=='ok','outer disagreement',label)
        if mode in ('vm','caller'):
            need(status=='ok' and outside=='image','whole-image control',label)
        if lookup not in ('unavailable','unlisted') and status!='unfinished':
            need(lookup==status,'historical mismatch',label)
        rows[label] = dict(parent=key,mode=mode,raw=sha256(raw).hexdigest(),image=sha256(image).hexdigest(),
                           bytes=len(raw)+len(image),words=len(frame),rule=rule,fuel=fuel,reply=reply,
                           status=status,exact=lookup,outer=outside)
    return dict(rows=rows,ns=ns)


def summarize(result):
    rows = list(result['rows'].values())
    ns = Counter()
    for name,t in result['ns'].items():
        ns[name.split('/')[0]] += t
    return dict(status=Counter(r['status'] for r in rows),exact=Counter(r['exact'] for r in rows),
                unlisted=Counter(r['status'] for r in rows if r['exact']=='unlisted'),
                outer=Counter(r['outer'] for r in rows),ns=ns,
                max_words=max(r['words'] for r in rows),max_bytes=max(r['bytes'] for r in rows))
