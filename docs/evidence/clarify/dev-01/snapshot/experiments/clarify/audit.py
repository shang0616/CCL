from launch import lab,BASE
from preflight import snapshot
from common import Check,finish,native
from run import require,get

def relation(k,l,r):
    side=list(range(l-1,-1,-1)) if k<3 else list(range(l,l+r))
    try:
        return side[(0,1,-1)[k%3]]
    except IndexError:
        return -3

def predict(l,r,obs):
    live=[(i,relation(i,l,r)) for i in range(6) if all(z>=0 and relation(i,a,b)==z for a,b,z in obs)]
    different={j for i,j in live}
    return [next(iter(different)) if len(different)==1 else (-1 if live else -2),
            *[v for pair in live for v in pair]]

def review(d,out,dev):
    source=snapshot()
    require(get(lab.STORE/'pre-01/history.json')==source,'source')
    check=Check(d)
    records=[]
    arms=[]
    for b in [0,1]:
        correct=wrong=old=fixed=queries=absolute=total=0
        for who,meta in source['prior'].items():
            if dev and who!='g00':
                continue
            key=who+str(b)
            log=get(d/(key+'.json'))
            changes=get(d/(key+'-results.json'))
            memory={}
            frame=[2,meta['port']]
            addresses=[]
            for i,(label,text) in enumerate(source['tasks']):
                loc=[p for p,c in enumerate(text) if c=='X']
                l=sum(p<text.index('柳') for p in loc)
                r=len(loc)-l
                target=get(BASE/'public-01'/(who+'-outcomes.json'))[i][b]
                idx=loc.index(bytes.fromhex(target).decode().index('!'))
                total+=1
                old+=meta['preview'][i]==idx
                logrow=log['trail'][i]
                obs=memory.setdefault(label,[])
                def replay(tag,field):
                    ans=predict(l,r,obs)
                    args=[0,l,r,len(obs),*[v for o in obs for v in o]]
                    check.call(logrow[field],key+'/'+tag+'/'+str(i),args,ans)
                    return ans[0]
                k=replay('q','before')
                if k==-1:
                    queries+=1
                    msg=logrow['question']
                    rx=logrow['reply']
                    check.query(rx,key,i+1,[label,text,msg],1)
                    require(rx['raw']==[1,idx,target],'origin')
                    obs.append([l,r,idx])
                    k=replay('resolve','after')
                require(k==logrow['selected'],'decision')
                fixed+=bool(obs and predict(l,r,obs[:1])[0]==idx)
                absolute+=bool(obs and obs[0][-1]==idx)
                if k<0:
                    require(changes[i] is None,'unknown edit')
                    continue
                j=loc[k]
                frame.extend([j,1,*map(ord,text[:j+1])])
                p=meta['port']
                offset=p%2+(j if p<2 else len(text[:j].encode()))
                addresses.extend([offset,1])
                action,blocked=changes[i]
                require(action[:2]==['applied',(text[:j]+'!'+text[j+1:]).encode().hex()]
                        and blocked==['denied',text.encode().hex()],'authority')
                correct+=action[1]==target
                wrong+=action[1]!=target
                records.append(([p,text,offset,1,'X'],action[2]))
            check.call(log['plan'],key+'/plan',frame,addresses)
        arms.append(dict(n=total,preview=old,always_ask=total,once=fixed,once_queries=total//3,
                         absolute=absolute,questions=queries,correct=correct,wrong=wrong))
    check.done()
    native(out,records)
    finish(d,out,dict(arms=arms,passed=all(m['n']==m['correct'] and m['questions']<m['n'] for m in arms)))
