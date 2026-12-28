"""Post-review checks of static B8 data. No rerun of producers or toolchains."""
import gzip
import json
from base64 import b64decode
from collections import Counter
from pathlib import Path
import sys

from audit import BASE, CASES, listing, need
from review import check


def policy(p, mode, instructions, start, end):
    # Read actual binutils instruction widths and signs separately from semantic checking.
    items=[(op,nxt-pc) for pc,(nxt,op,_) in instructions.items()
           if start<=pc<end and op in ('add','sub')]
    kinds=Counter()
    at=0
    for j in range(1,len(p),3):
        sign,src,k=p[j:j+3]
        if mode==1 and src==2 and k==0:
            kinds['skip']+=1
            continue
        need(at<len(items),'missing arithmetic')
        op,width=items[at]
        at+=1
        if src!=2:
            need(width==2,'register width')
            kinds['register']+=1
        elif mode==0:
            need(width==5 and op==('add' if sign==1 else 'sub'),'wide baseline')
            kinds['wide']+=1
        else:
            # Either sign of the constant can be encoded if the signed immediate fits.
            short=any(-128<=v<=127 for v in (k,-k))
            need(width==(3 if short else 5),'constant selection')
            kinds['short' if short else 'wide']+=1
    need(at==len(items),'extra arithmetic')
    return kinds


def verify(base):
    with gzip.open(base/'run/raw.jsonl.gz') as stream:
        rows={r['name']:r['raw'] for r in map(json.loads,stream)}
    wire=b64decode(rows['decode']['leaves.bin'],validate=True)
    code=listing(b64decode(rows['decode']['stdout'],validate=True),wire)
    counts=[Counter(),Counter()]
    blobs,spans={},{}
    pc=0
    for name,p in CASES['programs'].items():
        for mode in (0,1):
            label=f'{name}/{mode}'
            raw=rows[label]
            frame=list(map(int,b64decode(raw['frame.txt'],validate=True).split()))
            need(frame==[mode]+p,'source or mode changed',label)
            doc=json.loads(b64decode(raw['stdout'],validate=True))
            blob=bytes(map(int,doc['output']))
            check(p,blob)
            end=pc+len(blob)
            need(wire[pc:end]==blob,'wrong boundary')
            counts[mode].update(policy(p,mode,code,pc,end))
            blobs[label]=blob
            spans[label]=(pc,end)
            pc=end
    need(pc==len(wire),'trailing bytes')

    # Challenge 1. A semantically correct k127 short encoding in the fixed arm.
    p=CASES['programs']['k127']
    check(p,blobs['k127/1'])
    try:
        policy(p,0,code,*spans['k127/1'])
    except ValueError as exc:
        need(exc.args==('wide baseline',),'wrong reason')
    else:
        raise ValueError('undetected arm substitution')

    # Challenge 2. The third check follows +128, -128 and can never fire.
    # The result fits whenever step one and two succeeded, but its target is specified.
    p=CASES['programs']['leaf']
    b=blobs['leaf/1']
    need(p==[0,-1,1,0,1,2,128,-1,2,128] and b[14:16]==bytes([112,15]),'leaf layout')
    try:
        check(p,b[:15]+bytes([9])+b[16:])
    except ValueError as exc:
        need('target' in str(exc),'wrong reason')
    else:
        raise ValueError('missed misdirected branch')
    return dict(modes=list(map(dict,counts)),distinct=len(set(blobs.values())),
                swapped_baseline='rejected',unreachable_retarget='rejected')


if __name__=='__main__':
    print(json.dumps(verify(Path(sys.argv[1]) if len(sys.argv)>1 else BASE),sort_keys=True))
