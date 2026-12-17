from itertools import product,chain
from run import get,put,require
from common import ask,probe
from ports import actual

def play(s,dev):
    cards=list(product('m山😀','z田🌻'))
    fixed=list(map(ord,''.join(a+b for a,b in cards)))
    branches=[]
    for port in ([1,4] if dev else [0,1,2,3,4]):
        for mode in range(2):
            name=f'g{port}{mode}'
            spent=set()
            facts=[]
            trail=[]
            for j in range(7):
                rec=ask(s,name+'/'+str(j),[mode,len(facts),*chain.from_iterable(facts),*fixed])
                trail.append(rec)
                k,i,n=rec['out'][-3:]
                if k<0:
                    break
                require(0<=k<9 and j<6,'probe budget')
                a,b=cards[k]
                msg=[a+b+'!',i,n,b]
                rec['rx']=probe(s,name,j+1,msg,lambda:actual(port,*msg),spent)
                facts.append([ord(a),ord(b),i,n,rec['rx']['bit']])
            require(trail[-1]['out'][0]==1,'not identified')
            put(s.dir/(name+'.json'),trail)
            restore=[]
            for step,(a,b) in zip(get(s.dir/(name+'.json'))[:-1],[cards[t['out'][-3]] for t in trail[:-1]]):
                restore.extend([ord(a),ord(b),*step['out'][-2:],step['rx']['bit']])
            revoked=ask(s,name+'/withdraw',[mode,0,*fixed])
            back=ask(s,name+'/restore',[mode,len(facts),*restore,*fixed])
            bad=ask(s,name+'/conflict',[mode,len(facts)+1,*restore,*facts[0][:4],1-facts[0][4],*fixed])
            require(revoked['out']==trail[0]['out'] and back['out']==trail[-1]['out']
                    and bad['out'][0]==0,'replay')
            put(s.dir/(name+'-states.json'),[revoked,back,bad])
            branches.append((name,port,back['out'][1]))
    inputs=list(product(['dev','例'] if dev else ['ab','漢Z','βx','x🌱','áB'],
                        ['q','🌝'] if dev else ['cd','京','🚂','é','界🪐']))
    put(s.dir/'tests.json',inputs)
    for name,port,h in branches:
        frame=[v for a,b in inputs for v in [len(a),len(b),*map(ord,a+b)]]
        plans=[ask(s,name+'/'+label,[2,hyp,*frame]) for label,hyp in [('old',0),('new',h)]]
        put(s.dir/(name+'-plan.json'),plans)
    for name,port,h in branches:
        results=[]
        for plan in get(s.dir/(name+'-plan.json')):
            arr=plan['out']
            results.append([actual(port,a+b+'#',i,n,b) for (a,b),i,n in
                            zip(inputs,arr[::2],arr[1::2],strict=True)])
        put(s.dir/(name+'-returns.json'),results)
