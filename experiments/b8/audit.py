"""B8 static audit. Read data only. No assembler, linker, loader or executable."""
from base64 import b64decode
from collections import Counter
from itertools import product
from pathlib import Path
import gzip
import json
import re

from review import check

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
BASE=ROOT/'docs/evidence/b8'
CASES=json.loads((HERE/'cases.json').read_bytes())
PAIRS=list(product(CASES['axis'],repeat=2))
M=2**31
MASK=2*M-1


def need(ok,*where):
    if not ok:
        raise ValueError(*where)


def math_value(p,x,y):
    a=(x,y)[p[0]]
    for j,i in enumerate(range(1,len(p),3),1):
        sign,kind,k=p[i:i+3]
        a+=sign*(x,y,k)[kind]
        if not -M<=a<M:
            return M+j
    return a


def reject(p,blob):
    try:
        check(p,blob)
    except ValueError as exc:
        return str(exc)
    raise ValueError('accepted negative control',p,blob.hex())


def hand():
    # Independent register direction, error blocks in reverse order, two optional zero steps.
    p=[0,1,2,0,-1,2,0,1,1,0]
    blob=bytes.fromhex('8b c1 83 c0 00 70 0d 03 c2 70 03 48 98 c3 b8 03 00 00 80 c3 b8 02 00 00 80 c3')
    answer=check(p,blob)
    need(answer==dict(instructions=11,branches=2),'hand')
    bad=blob[:6]+b'\x08'+blob[7:]
    why=reject(p,bad)
    checks=[('x_y',7,3,4),('y_x',7,3,-4),('min',0,0,-M),('sub_min',0,0,M+1),
            ('cancel',M-1,0,M+1),('plus_zero',M-1,0,M-1),('gap',1,M-1,M+2),
            ('leaf',M-1,0,M+2),('leaf',-M,1,M+1),('leaf',7,3,4)]
    for name,x,y,want in checks:
        need(math_value(CASES['programs'][name],x,y)==want,name,x,y)
    return dict(program=p,accepted=blob.hex(),shape=answer,rejected=bad.hex(),reason=why,values=checks)


def packets():
    # Name/order only for the harness. A generator never receives x,y, labels, target code or answers.
    pairs=[a for pair in PAIRS for a in pair]
    for n,p in CASES['programs'].items():
        yield n+'/direct','direct.cclng',[len(p),*p,*pairs]
        for mode in (0,1):
            yield n+'/'+str(mode),'emit.cclng',[mode,*p]
    for i,p in enumerate(CASES['invalid']):
        for mode in (0,1):
            yield 'bad'+str(i)+'/'+str(mode),'emit.cclng',[mode,*p]


def listing(data,blob):
    """GNU objdump -D -z -w -b binary -m i386:x86-64 -M intel, non-wrapping lines."""
    pc=0
    decoded={}
    for line in data.decode('ascii').splitlines():
        match=re.fullmatch(r'\s*([0-9a-f]+):\s*((?:[0-9a-f]{2}\s+)+)(\w+)\s*(.*)',line)
        if not match:
            continue
        addr,raw,op,arg=match.groups()
        raw=bytes.fromhex(raw)
        need(pc==int(addr,16) and blob[pc:pc+len(raw)]==raw and raw,'decode boundaries',line)
        decoded[pc]=(pc+len(raw),op,arg.strip())
        pc+=len(raw)
    need(pc==len(blob),'partial disassembly',pc,len(blob))
    return decoded


def interpret(data,pc,end,x,y):
    # Model only instructions printed by binutils. Overflow from operand sign bits.
    regs={'ecx':x&MASK,'edx':y&MASK}
    a=of=None
    for _ in range(24):
        need(pc<end and pc in data,'fallthrough',pc)
        pc,op,arg=data[pc]
        if op in ('mov','add','sub'):
            dst,src=arg.split(',')
            need(dst=='eax','destination')
            b=regs[src] if src in regs else int(src,0)&MASK
            if op=='mov':
                a=b
            else:
                subtract=op=='sub'
                r=(a-b if subtract else a+b)&MASK
                of=bool((a^r)&((a^b) if subtract else ~(a^b))&M)
                a=r
        elif op=='jo':
            target=int(arg.split()[0],16)
            need(of is not None and pc<=target<end and target in data,'JO',arg)
            if of:
                pc=target
        elif op=='cdqe':
            a=a-2*M if a&M else a
        elif op=='ret':
            return a
        else:
            raise ValueError('unexpected mnemonic',op,arg)
    raise ValueError('instruction bound')


def counterexamples(blobs):
    prog=CASES['programs']
    outcomes={}
    def bad(label,name,i,value):
        s=blobs[name+'/1']
        need(s[i]!=value,label)
        b=s[:i]+bytes([value])+s[i+1:]
        outcomes[label]=dict(parent=name+'/1',offset=i,blob=b.hex(),why=reject(prog[name],b))
    # x-y: source swap of the first read, wrong accumulator, arithmetic and branch.
    bad('read-y','x_y',1,0xd0)
    bad('clobber-ebx','x_y',1,0xcb)
    bad('add-instead','x_y',2,1)
    bad('wrong-flag','x_y',4,0x72)
    bad('into-tag','x_y',5,4)
    bad('wrong-index','x_y',10,2)
    bad('lost-extension','x_y',6,0x66)
    bad('wrong-sign','k128',3,0xc0)
    bad('same-low-bits','sub_min',2,5)
    bad('gap-renumber','gap',10,1)
    invalid={'swapped':('x_y',blobs['y_x/1']),
             'cancelled-overflow':('cancel',blobs['plus_zero/1']),
             'truncated':('leaf',blobs['leaf/1'][:-1]),
             'extra':('leaf',blobs['leaf/1']+b'\xc3')}
    for label,(key,blob) in invalid.items():
        outcomes[label]=dict(blob=blob.hex(),why=reject(prog[key],blob))
    return outcomes


def audit(base,phase='run'):
    def records():
        with gzip.open(base/phase/'raw.jsonl.gz','rb') as f:
            for seq,line in enumerate(f,1):
                row=json.loads(line)
                raw={k:b64decode(v,validate=True) for k,v in row['raw'].items()}
                need(seq==row['seq'] and row['code']==0 and not raw['stderr'] and not raw['stdin'],seq)
                yield row,raw

    it=records()
    result={}
    direct={}
    blobs={}
    cost=Counter()
    for (name,entry,packet),(row,raw) in zip(packets(),it):
        need(row['name']==name and row['args'][1:]==['run',entry,'--no-project','--input','frame.txt',
             '--json','--steps','24000000'] and raw['frame.txt']==''.join(f'{n}\n' for n in packet).encode(),name)
        doc=json.loads(raw['stdout'])
        stats=doc['stats']
        need(doc['fault'] is None and stats['live_buffers']==stats['live_bytes']==0,name)
        seq=list(map(int,doc['output']))
        need(doc['output']==list(map(str,seq)),name)
        key,mode=name.split('/')
        if key.startswith('bad'):
            need(seq==[-1],name)
            mode='invalid'
        elif mode=='direct':
            direct[key]=[math_value(packet[1:1+packet[0]],x,y) for x,y in PAIRS]
            need(seq==direct[key],name)
        else:
            blob=bytes(seq)
            result[name]=check(packet[1:],blob)
            blobs[name]=blob
        cost[mode]+=stats['steps']
    row,raw=next(it)
    joined=b''.join(blobs.values())
    need(row['name']=='decode' and raw['leaves.bin']==joined and not list(it),'wrong bytes')
    need(len(result)==32 and row['seq']==65,'scope')
    trace=listing(raw['stdout'],joined)
    cursor=0
    for name,blob in blobs.items():
        end=cursor+len(blob)
        lines=[k for k in trace if cursor<=k<end]
        need(len(lines)==result[name]['instructions'] and trace[lines[-1]][0]==end,name,'length')
        actual=[interpret(trace,cursor,end,x,y) for x,y in PAIRS]
        need(actual==direct[name.split('/')[0]],name,'GNU vs S0')
        result[name].update(offset=cursor,size=len(blob))
        cursor=end
    sizes={m:sum(len(b) for n,b in blobs.items() if n.endswith('/'+m)) for m in ('0','1')}
    shorter=[k for k in direct if len(blobs[k+'/0'])>len(blobs[k+'/1'])]
    faults=Counter('ok' if value<M else str(value-M) for seq in direct.values() for value in seq)
    return dict(programs=len(direct),pairs=len(PAIRS),images=len(blobs),invalid=16,
                comparisons=len(blobs)*len(PAIRS),instructions=len(trace),steps=dict(cost),
                sizes=sizes,shorter=shorter,answers=dict(faults),controls=counterexamples(blobs),images_by_case=result)


if __name__=='__main__':
    result=audit(BASE)
    need(result==json.loads((BASE/'review/report.json').read_bytes()),'review drift')
    print(json.dumps({k:v for k,v in result.items() if k not in ('controls','images_by_case')}))
