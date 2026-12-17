"""Solver B. Inverse constraints and an all-different matching, no forward evaluator."""
NAMES=('old','fresh','c0','c1','s0','s1')
ROLE=dict(old='0',fresh='0',c0='1',c1='1',s0='2',s1='2')
ORDERS={'012','021','102','120','201','210'}


def solve(view):
    choices={w:set(NAMES) for w in view['words']}
    # Reduce to independent live roots. A dependent copy never introduces a root.
    cancelled={f[2] for f in view['feedback'] if f[1]=='withdraw'}
    columns={}
    for index,(tag,a,b,c,point) in enumerate(view['rows']):
        colour,shape=view['objects'][point]
        verbs={'old','fresh'}
        for name,event,*info in view['feedback']:
            if name in cancelled or event in {'withdraw','copy','declined','hypothetical'}:
                continue
            if index!=info[0]: continue
            if event=='reply':
                verbs.intersection_update({'READ':['old'],'INSPECT':['fresh']}[info[1]])
            elif event=='receipt':
                if info[-1]: verbs.discard({'new':'old','saved':'fresh'}[info[1]])
            elif event=='number':
                saved,fresh=info[1]
                if saved!=info[2]: verbs.discard('old')
                if fresh!=info[2]: verbs.discard('fresh')
            else:
                raise ValueError(event)
        positions=columns.setdefault(tag,[set(),set(),set()])
        for col,w in enumerate((a,b,c)):
            choices[w] &= verbs | {'c'+str(colour),'s'+str(shape)}
            positions[col].add(w)
    order=sorted(choices,key=lambda w:len(choices[w]))
    answer=set()
    def visit(lex,free):
        if free:
            word=order[len(lex)]
            for value in choices[word]&free:
                visit({**lex,word:value},free-{value})
            return
        masks={'u':ORDERS,'v':ORDERS}
        for tag,groups in columns.items():
            coltypes=[{ROLE[lex[w]] for w in group} for group in groups]
            if any(len(g)!=1 for g in coltypes): return
            sequence=''.join(g.pop() for g in coltypes)
            if sequence not in ORDERS: return
            masks[tag]={sequence}
        root=''.join(str(NAMES.index(lex[w])) for w in view['words'])
        for left in masks['u']:
            for right in masks['v']:
                answer.add(root+left+right)
    visit({},set(NAMES))
    return answer
