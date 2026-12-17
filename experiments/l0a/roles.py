"""Diagnostic only. Two typed predicates, no action calls and no language updates."""
from collections import Counter,defaultdict
from itertools import product,permutations


def candidates(events):
    # Forward simulation of four possible orientation bits, one per predicate and marker.
    def agrees(bits,e):
        left,right=e['presented'][::(-1 if bits[e['cell']]=='1' else 1)]
        if 'roles' in e: return [left,right]==e['roles']
        a,b=e['values'][left],e['values'][right]
        return (a>b)-(a<b)==e['sign']
    a={f'{i:04b}' for i in range(16) if all(agrees(f'{i:04b}',e) for e in events)}
    # Invert each visible constraint directly, then take the Cartesian product.
    choices=[set('01') for _ in range(4)]
    for e in events:
        x,y=e['presented']
        if 'roles' in e:
            if sorted(e['roles'])!=sorted([x,y]): return a,set()
            reverse=x!=e['roles'][0]
        else:
            if e['values'][x]==e['values'][y] and not e['sign']: continue
            reverse=(e['values'][x]-e['values'][y])*e['sign']<0
        choices[e['cell']]&={str(int(reverse))}
    return a,{''.join(p) for p in product(*choices)}


def analyze(log):
    same=[dict(cell=i,presented=['x','y'],values={'x':3,'y':3},sign=0) for i in range(2)]
    diff=[dict(cell=i,presented=['x','y'],values={'x':2,'y':5},sign=s) for i,s in enumerate((-1,1))]
    output={}
    for truth in ['0101','0110']:
        # Context u,v for ordered difference, then u,v for speaker and addressee.
        ask=[dict(cell=j,presented=['x','y'],roles=['x','y'] if truth[j]=='0' else ['y','x']) for j in (2,3)]
        masks={}
        for name,examples in [('empty',[]),('equal',same),('difference',diff),
                              ('request_u',diff+ask[:1]),('request_both',diff+ask)]:
            a,b=candidates(examples)
            shared=[code for code in sorted(a) if code[:2]==code[2:]]
            log('order_sets',truth=truth,stage=name,visible=examples,forward=sorted(a),
                inverse=sorted(b),shared=shared)
            assert a==b and truth in a
            masks[name]=[len(a),len(shared)]
            if name=='difference':
                transferred=shared[0]
            if name=='request_both':
                assert len(a)==1
                lookup=next(iter(b))
        scores={}
        for name,scene in [('new',{'x':2,'y':5,'z':2}),('renamed',{'p':7,'q':7,'r':1})]:
            counts=Counter()
            bags=defaultdict(Counter)
            for x,y in permutations(scene,2):
                if {x,y}=={'x','y'}: continue
                for channel,tag in product(('difference','request'),('u','v')):
                    i=2*(channel=='request')+(tag=='v')
                    def outcome(rev):
                        a,b=(y,x) if rev=='1' else (x,y)
                        # Always keep ordered roles, even when the difference is zero.
                        return [a,b,(scene[a]>scene[b])-(scene[a]<scene[b]) if i<2 else None]
                    gold=outcome(truth[i])
                    pred={'first':outcome('0'),'shared':outcome(transferred[i]),'cell':outcome(lookup[i])}
                    bags[(channel,tag,tuple(sorted([x,y])))][tuple(gold)]+=1
                    counts['cases']+=1
                    for k,value in pred.items():
                        counts[k]+=int(value==gold)
                        if i>=2: counts[k+'_request']+=int(value==gold)
                    if i<2:
                        counts['number_only']+=int(pred['first'][2]==gold[2])
                        counts['number_tasks']+=1
                    log('order_item',world=truth,scene=scene,split=name,phrase=[channel,tag,x,y],
                        gold=gold,predictions=pred)
            counts['bag_ceiling']=sum(max(v.values()) for v in bags.values())
            assert counts['cell']==counts['cases']==2*counts['bag_ceiling']
            scores[name]=dict(counts)
        output[truth]=dict(prefix=masks,score=scores)
    return dict(worlds=output,status='STOP_TABLE_COVERAGE')
