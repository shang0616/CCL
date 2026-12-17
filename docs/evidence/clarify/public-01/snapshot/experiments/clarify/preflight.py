from launch import parent,BASE
from run import get,put,require

def snapshot():
    require(parent()['passed'],'R20')
    d=BASE/'public-01'
    tasks=get(d/'requests.json')[:9]
    prior={}
    for g in range(4):
        for t in range(2):
            key=f'g{g}{t}'
            saved=get(d/(key+'.json'))
            prior[key]=dict(port=saved['port'],preview=get(d/(key+'-plans.json'))['choices'][:9])
            seen={r[0] for r in saved['demos']}
            require(not seen.intersection(r[0] for r in tasks),'already taught')
    return dict(tasks=tasks,prior=prior)

def check(d):
    s=snapshot()
    put(d/'history.json',s)
    changed=0
    for name,p in s['prior'].items():
        for j,(a,b,actual,denied) in enumerate(get(BASE/'public-01'/(name+'-outcomes.json'))[:9]):
            text=s['tasks'][j][1]
            positions=[i for i,c in enumerate(text) if c=='X']
            pos=positions[p['preview'][j]]
            require(actual[1]==(text[:pos]+'!'+text[pos+1:]).encode().hex(),'preview')
            changed+=int(a!=b)
    put(d/'gate.json',dict(divergent=changed,total=72))
    require(0<changed<72,'insufficient distinction')
