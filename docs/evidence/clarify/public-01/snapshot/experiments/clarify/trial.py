from launch import BASE,lab
from run import get,put,require
from common import ask,probe
from cues import consult,question,positions,describe,prefix
from edits import change

def point(name,n,branch,text):
    raw=get(BASE/'public-01'/(name+'-outcomes.json'))[n][branch]
    after=bytes.fromhex(raw).decode()
    j=after.index('!')
    require(after==text[:j]+'!'+text[j+1:] and text[j]=='X','response')
    return [1,positions(text).index(j),raw]

def play(s,dev):
    saved=get(lab.STORE/'pre-01/history.json')
    for name,person in saved['prior'].items():
        if dev and name!='g00':
            continue
        for branch in (0,1):
            world=name+str(branch)
            spent=set()
            history={}
            trail=[]
            frame=[2,person['port']]
            for n,(label,text) in enumerate(saved['tasks']):
                known=history.setdefault(label,[])
                rec=consult(s,world+'/q/'+str(n),text,known)
                row={'before':rec}
                idx=rec['out'][0]
                if idx==-1:
                    msg=question(rec['out'],person['preview'][n])
                    rx=probe(s,world,n+1,[label,text,msg],lambda:point(name,n,branch,text),spent)
                    require(rx['bit']==1,'missing')
                    known.append([*describe(text),rx['raw'][1]])
                    after=consult(s,world+'/resolve/'+str(n),text,known)
                    row.update(reply=rx,question=msg,after=after)
                    idx=after['out'][0]
                row['selected']=idx
                if idx>=0:
                    frame.extend(prefix(text,idx))
                trail.append(row)
            plan=ask(s,world+'/plan',frame)
            put(s.dir/(world+'.json'),dict(trail=trail,plan=plan))
            it=iter(plan['out'])
            actions=[]
            for row,(_,text) in zip(trail,saved['tasks']):
                if row['selected']<0:
                    actions.append(None)
                else:
                    a,m=next(it),next(it)
                    actions.append([change(person['port'],text,a,m,ok,1) for ok in (True,False)])
            put(s.dir/(world+'-results.json'),actions)
