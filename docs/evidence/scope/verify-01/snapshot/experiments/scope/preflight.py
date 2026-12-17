from run import put,require
from scenario import inherited,situation
def check(d):
    # Unlabelled duration cannot be deduced even from the same confirmed current value.
    witnesses=[]
    for dmn in range(2):
        cases=[]
        for cat in ('steady','once','silent','drift'):
            p=dict(domain=dmn,start=0,typ=cat,follow=[1]*9)
            now=situation(p,0)
            cases.append((now['text'],now['actual'],now['enduring'],situation(p,1)['actual'],
                          situation(p,3)['actual']))
        require(len(set(r[:2] for r in cases))==1 and len(set(r[2] for r in cases))==3 and
                cases[0][3]!=cases[1][3] and cases[0][:4]==cases[-1][:4] and
                cases[0][-1]!=cases[-1][-1],'no diagnostic power')
        witnesses.append(cases)
    log=[('set',1,0),('fact',1,0),('temporary',0,1),('set',2,1),('revoke',1,None),
         ('revoke',2,None)]
    snapshots=[]
    for n in range(1,len(log)+1):
        k=max(v for name,v,y in log[:n] if name=='set')
        live=[y for name,v,y in log[:n] if name=='set' and v==k and
              ('revoke',v,None) not in log[:n]]
        snapshots.append(live)
    require(snapshots==[[0],[0],[0],[1],[1],[]] and log[1][2]==0,'explicit table')
    put(d/'opportunity.json',dict(table=snapshots,history=log[1],twins=witnesses,tickets=inherited()))
