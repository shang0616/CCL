"""Frozen adapters: archived graph topology and actual source-line contexts."""
from pathlib import Path
from random import Random
from hashlib import sha256
from collections import Counter
import json
ROOT=Path(__file__).resolve().parents[2]
GRAPH=ROOT/'docs/evidence/experience-learning/evaluation-01/holdout-manifest.json'
TEXT='audit_file_extensions document_check entry_build learnability_gui learnability_session native_core_benchmark native_functions_probe playground'.split()
def sources():
    return [GRAPH]+[ROOT/'tools'/(stem+'.py') for stem in TEXT]

def reach(n,edges):
    adj=[set() for _ in range(n)]
    for a,b in edges:
        adj[a].add(b)
    out=[]
    for a in range(n):
        found={a}
        stack=[a]
        while stack:
            k=stack.pop()
            for t in adj[k]-found:
                found.add(t)
                stack.append(t)
        out.append(found)
    return out

def pool(kind,k,shift=False):
    # row = source reference, context, five deterministic forecasts, verified label.
    if kind=='graph':
        w=json.loads(GRAPH.read_bytes())['worlds'][k]
        edges=w['edges']
        n=w['nodes']
        hub=max(range(n),key=lambda i:sum(a==i for a,b in edges))
        full=reach(n,edges)
        changed=reach(n,[(a,b) for a,b in edges if a!=hub])
        for i in range(n):
            left={b for a,b in edges if i==a}
            for j in range(n):
                if i==j:
                    continue
                right={a for a,b in edges if b==j}
                direct=int(j in left)
                short=int(direct or bool(left & right))
                possible=int(bool(left and right))
                yield [i*n+j,0 if not possible else 1 if short else 2,0,1,direct,short,possible,
                       int(j in full[i]),int(j in changed[i])]
    else:
        lines=sources()[1+k].read_text(encoding='utf-8-sig').expandtabs(8).splitlines()
        nz=[i for i,l in enumerate(lines) if l.strip()]
        for i,j in zip(nz,nz[1:]):
            raw=lines[i]
            line=raw.strip()
            indent=len(raw)-len(raw.lstrip())
            tail=len(lines[j])-len(lines[j].lstrip())
            open_line=line.endswith((':','(','[','{'))
            stop=line.startswith(('return','raise','break','continue'))
            ctx=0 if not indent or open_line else 1 if stop or line.endswith((')',']','}')) else 2
            y=int(tail<indent)
            yield [i+1,ctx,0,1,int(indent>=8),int(stop),int(indent>0 and not open_line),y,y]

def deck(dev=False):
    domain='use-r3-dev' if dev else 'use-r3-20261216'
    for kind in ('graph','text'):
        for k in range(1 if dev else 8):
            rng=Random(sha256(f'{domain}/{kind}/{k}'.encode()).digest())
            data=list(pool(kind,k))
            rng.shuffle(data)
            if kind=='text':
                # Disallow sharing a physical line even as the other example's label.
                used=set()
                avail=[]
                ids=sorted(x[0] for x in data)
                nxt=dict(zip(ids,ids[1:]+[10**6]))
                for row in data:
                    pair={row[0],nxt[row[0]]}
                    if not used & pair:
                        avail.append(row)
                        used.update(pair)
                data=avail
            assert len(data)>=33
            fit,normal,offers,goals,left=data[:8],data[8],data[9:15],data[15:27],data[27:]
            freq=Counter(x[1] for x in left)
            focused=sorted(left,key=lambda x:(-freq[x[1]],x[1]))[:6]
            varied=[]
            while len(varied)<6:
                for g in range(3):
                    candidate=next((x for x in left if x[1]==g and x not in varied),None)
                    if candidate and len(varied)<6:
                        varied.append(candidate)
            loss=rng.sample([1,3,4,12]*3,12)
            rand=rng.randrange(6)
            for course,exam in [('focus',focused),('spread',varied)]+([('shift',varied)] if kind=='graph' else []):
                def cut(rows,live=False):
                    return [z[:7]+[z[8 if live and course=='shift' else 7]] for z in rows]
                yield dict(name=f'{kind}-{k}-{course}',kind=kind,k=k,course=course,
                    fit=cut(fit),exam=cut(exam),normal=cut([normal],True)[0],offers=cut(offers,True),
                    goals=cut(goals,True),loss=loss,random=rand)
