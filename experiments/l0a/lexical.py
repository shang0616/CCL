"""One public structural family, two surface relabelings, both action orientations."""
import copy
import itertools
import json
import forward
import matching

WORDS=['bi','du','ka','mo','pu','zi']
OPS=['READ','INSPECT']
OBJECTS=['px','qd','az','hr']
LESSON={'u':('000','011','101'),'v':('000','011','110')}
FIELDS={'words','objects','rows','feedback'}


def world(layout,flip):
    # Parallel interpretations of identical strings, never complementary train/test splits.
    mapping,orders,ids,sequence=[
        ('413052',['012','201'],OBJECTS,[0,1,2,3,4,5]),
        ('152430',['210','102'],OBJECTS[::-1],[5,2,0,3,1,4])
    ][layout]
    code=''.join(str(int(d)^flip) if d in '01' else d for d in mapping)+''.join(orders)
    rows=[]
    key=[]
    for mark,pattern in zip('uv',orders):
        for bits in LESSON[mark]+tuple(x for x in ('000','011','101','110','001','010','100','111')
                                          if x not in LESSON[mark]):
            tokens=[WORDS[mapping.index(str(2*int(pos)+int(bits[int(pos)])))] for pos in pattern]
            phrase=[mark]+tokens
            meaning=[int(bits[0])^flip,int(bits[1]),int(bits[2])]
            if bits in LESSON[mark]:
                rows.append((phrase+[ids[int(bits[1:],2)]],meaning))
                group='seen'
            else:
                group='switch' if bits in ('101','110') else 'novel'
            key.append([group,phrase,meaning])
    view=dict(words=WORDS,objects={k:[i//2,i%2] for i,k in enumerate(ids)},
              rows=[rows[i][0] for i in sequence],feedback=[])
    return view,[rows[i][1][0] for i in sequence],key,code


def valid(v):
    if set(v)!=FIELDS or v['words']!=WORDS or len(v['objects'])!=4: return False
    if sorted(v['objects'].values())!=[[0,0],[0,1],[1,0],[1,1]]: return False
    return all(len(r)==5 and r[0] in ('u','v') and len(set(r[1:4]))==3
               and set(r[1:4])<=set(WORDS) and r[4] in v['objects'] for r in v['rows'])


def visible(v,q):
    return {'teaching':v,'questions':[phrase for _,phrase,_ in q]}


def leaks(left,right,log):
    # Serialized view is the boundary. No result, case IDs, solver state or timing.
    def check(x):
        a=x['teaching']
        return set(x)==set(left) and valid(a) and x==left
    assert check(right)
    for key in ('case','seed','answer','step','fixed_label'):
        bad=copy.deepcopy(right)
        bad['teaching'][key]=1
        assert not check(bad)
        log('side-channel',mutation=key,example=bad,rejected=True)
    for key in ('object','teaching_order','query_order','invalid_point','new_word'):
        bad=copy.deepcopy(right)
        t=bad['teaching']
        if key=='object':
            t['objects']['x']=t['objects'].pop(t['rows'][0][-1])
        elif key=='teaching_order': t['rows'].reverse()
        elif key=='query_order': bad['questions'].reverse()
        elif key=='invalid_point': t['rows'][0][-1]='missing'
        else: t['rows'][0][1]='unseen'
        assert not check(bad)
        log('side-channel',mutation=key,example=bad,rejected=True)


def simple(view,reply):
    # Exact incidence and count-only global co-occurrence assignment.
    obj=view['objects']
    rows=view['rows']
    tokens=[set(r[1:4]) for r in rows]
    support={w:{i for i,t in enumerate(tokens) if w in t} for w in WORDS}
    targets=[{i for i,r in enumerate(rows) if obj[r[-1]][k]==v} for k in range(2) for v in range(2)]
    direct=[next(w for w,s in support.items() if s==t) for t in targets]
    ratings={p:sum(len(support[w]&t) for w,t in zip(p,targets)) for p in itertools.permutations(WORDS,4)}
    top=max(ratings.values())
    best=sorted(p for p,rating in ratings.items() if rating==top)
    def complete(attrs):
        lex={w:i+2 for i,w in enumerate(attrs)}
        for w in set(WORDS)-set(attrs):
            lex[w]=reply if w in tokens[0] else 1-reply
        return lex
    return complete(direct),complete(best[0]),len(best)


def single(v,op):
    # Retain one dictionary. On contradiction restart at its successor and replay past rows.
    stream=iter(sorted(forward.domain()))
    guess=next(stream)
    trajectory=[]
    for k in range(1,len(v['rows'])+2):
        tries=0
        while True:
            ok=True
            for i,row in enumerate(v['rows'][:k]):
                y=forward.interpret(guess,WORDS,row[:4])
                if y is None or y[1:]!=v['objects'][row[-1]] or (k==7 and i==0 and y[0]!=op):
                    ok=False
                    break
            if ok: break
            guess=next(stream)
            tries+=1
        trajectory.append([guess,tries])
    return trajectory


def compare(v,op,q,prior,posterior,log):
    direct,counts,ties=simple(v,op)
    def bag(lex,p):
        return [a%2 for a in sorted(lex[w] for w in p[1:])]
    # Minimal column lookup learned from a single phrase for each marker.
    columns={r[0]:[direct[w]//2 for w in r[1:4]] for r in v['rows']}
    memo={tuple(r[:4]):bag(direct,r[:4]) for r in v['rows']}
    unordered={tuple(sorted(r[1:4])):bag(direct,r[:4]) for r in v['rows']}
    trajectory=single(v,op)
    first=trajectory[5][0]
    fixed=trajectory[6][0]
    assert first==min(prior) and fixed==min(posterior)
    log('single',trace=trajectory)
    def object_id(scene,meaning):
        if meaning is None: return None
        return next(k for k,z in scene.items() if z==meaning[1:])
    swapped={k:v['objects'][x] for k,x in zip(OBJECTS,OBJECTS[1:]+OBJECTS[:1])}
    replacement=dict(zip(("ja","vl","tn","ew"),swapped.values()))
    scores={}
    for group,p,target in q:
        d=bag(direct,p)
        predictions=dict(exact=memo.get(tuple(p)),ignore_marker=unordered.get(tuple(sorted(p[1:]))),
                         cooccur=bag(counts,p),typed_bag=d,
                         single_no_reply=forward.interpret(first,WORDS,p),
                         first_consistent=forward.interpret(fixed,WORDS,p),
                         fixed_order=forward.interpret(fixed[:6]+'012012',WORDS,p))
        assert all(forward.interpret(h,WORDS,p)==target for h in posterior)
        old,new=object_id(v['objects'],d),object_id(swapped,d)
        moved=object_id(replacement,d)
        predictions.update(unseen_id=[d[0]]+replacement[moved],remap=[d[0]]+swapped[new],reuse_id=[d[0]]+swapped[old])
        for name,y in predictions.items():
            scores.setdefault(group,{}).setdefault(name,0)
            scores[group][name]+=int(y==target)
        bad=[p[0],p[2],p[1],p[3]]
        invalid=forward.interpret(fixed,WORDS,bad)
        assert invalid is None and bag(direct,bad)==d
        pattern=[direct[w]//2 for w in bad[1:]]
        assert columns[p[0]]!=pattern
        log('predictions',group=group,phrase=p,target=target,outputs=predictions,
            old_id=old,new_id=new,swap_world=swapped,fresh_id=moved,fresh_world=replacement,illegal=bad,illegal_bag=bag(direct,bad),
            illegal_columns=None,illegal_forward=invalid)
    log('matching_baselines',incidence=direct,cooccur=counts,tied_maxima=ties,
        first_guess=first,after_fixed_reply=fixed,columns=columns,oracle_completed_memo=memo_as_list(memo))
    return scores


def memo_as_list(memo):
    return [[list(k),v] for k,v in memo.items()]


def analyze(layout,flip,record,store,guard):
    w=f'{layout}.{flip}'
    def log(event,**kw): record(event,world=w,**kw)
    base,actions,q,truth=world(layout,flip)
    mirror,other,other_q,_=world(layout,1-flip)
    assert all(x!=y for x,y in zip(actions,other))
    left,right=visible(base,q),visible(mirror,other_q)
    assert json.dumps(left)==json.dumps(right)
    log('views',visible=left,mirror=right,hidden_actions=actions,hidden_key=q,hidden_code=truth)
    if not flip: leaks(left,right,log)
    def solve(label,view):
        assert valid(view)
        guard()
        a=forward.solve(json.loads(json.dumps(view)))
        b=matching.solve(json.loads(json.dumps(view)))
        sa=store(a)
        sb=store(b)
        log('sets',name=label,view=view,count_a=len(a),count_b=len(b),forward=sa,matching=sb)
        if a!=b: raise AssertionError(('solver disagreement',label,sa,sb))
        return a
    hist={}
    path=[]
    for mask in range(64):
        indexes=[i for i in range(6) if mask&(1<<i)]
        v=dict(base,rows=[base['rows'][i] for i in indexes])
        before=solve(f'points/{mask}',v)
        assert truth in before and len(before)>=2
        after=before
        if indexes:
            reply=['r','reply',0,OPS[actions[indexes[0]]]]
            after=solve(f'points+fixed/{mask}',dict(v,feedback=[reply]))
            assert truth in after
        if mask==(1<<len(indexes))-1: path.append([len(before),len(after)])
        sub=hist.setdefault(len(indexes),{})
        pair=f'{len(before)}/{len(after)}'
        sub[pair]=sub.get(pair,0)+1
    prior,fixed=before,after
    op=actions[0]
    r=['r','reply',0,OPS[op]]
    opposite=['z','reply',0,OPS[1-op]]
    drop=['d','withdraw','r']
    copy_event=['c','copy','r']
    tests=dict(no_answer=[['a','declined']],hypothesis=[['h','hypothetical',0,OPS[op]]],
               equal=[['e','number',0,[3,3],3]],different=[['n','number',0,[3,5],[3,5][op]]],
               receipt=[['p','receipt',0,('saved','new')[op],True]],
               unauthorized=[['p','receipt',0,('saved','new')[op],False]],
               reply=[r],copy=[r,copy_event],withdraw=[r,drop],withdraw_source=[r,copy_event,drop],
               independent=[r,['s','reply',0,OPS[op]],drop],conflict=[r,opposite],
               wrong=[opposite],corrected=[opposite,['w','withdraw','z'],r],
               conflicting_survivor=[r,opposite,drop])
    sizes={}
    for name,events in tests.items():
        s=solve(name,dict(base,feedback=events))
        sizes[name]=len(s)
        expected=prior if name in ('no_answer','hypothesis','equal','unauthorized','withdraw','withdraw_source') else (
            set() if name=='conflict' else prior-fixed if name in ('wrong','conflicting_survivor') else fixed)
        assert s==expected,(name,s,expected)
    options=[]
    for i,act in enumerate(actions):
        opts=[solve(f'question/{i}/{answer}',dict(base,feedback=[['r','reply',i,answer]])) for answer in OPS]
        assert truth in opts[act] and not opts[0]&opts[1] and opts[0]|opts[1]==prior
        options.append(list(map(len,opts)))
    vectors={word:sorted({code[i] for code in prior}) for i,word in enumerate(WORDS)}
    scores=compare(base,op,q,prior,fixed,log)
    report=dict(prefix=path,subsets=hist,feedback=sizes,questions=options,after_points=vectors,
                scores=scores,status='STOP_SIMPLE_COVERAGE' if
                sum(g['typed_bag'] for g in scores.values())==len(q) else 'REVIEW')
    log('word_verdict',**report)
    return report
