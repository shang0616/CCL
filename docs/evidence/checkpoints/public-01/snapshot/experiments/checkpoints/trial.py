"""Measured interventions. Only the signed one-bit replies go back to the learner."""
from itertools import product,chain
from launch import earlier,lab,BASE
from run import append,get,put,require
from operations import access,transfer
read=earlier('trial').read
flat=chain.from_iterable

def execute(family,reverse,x,partial):
    c,a,b=x
    trace=[]
    block=None
    for i in ([1,0] if reverse else [0,1]):
        left,right=[(a,b),(b,c)][i]
        if family==0 and block is not None and i==1:
            left=len(block)
        try:
            if family==0:
                block=transfer(left,right)
                trace.append([i,left,right,'bytes',len(block)])
            else:
                trace.append([i,left,right,'index',access(left,right)])
        except (ValueError,IndexError) as err:
            trace.append([i,left,right,type(err).__name__,str(err)])
            return [0,trace]
        if partial:
            break
    return [1,trace]

def solve(s,key,obs,mode,tests=()):
    num,raw=s.call('inspect',key,[mode,len(obs),*flat(obs),*flat(tests)])
    n=raw[0]
    require(0<=n<=324 and len(raw)==n+3+2*len(tests),'shape')
    return dict(call=num,bank=raw[1:n+1],probe=raw[n+1],split=raw[n+2],
                answers=raw[n+3:])

def measure(s,name,k,item,f,r,x,kind,spent):
    trace=[]
    def action():
        trace.extend(execute(f,r,x,kind))
        return trace[0]
    reply=read(s,name,'teach',k,item,action,spent)
    row=dict(key=reply['key'],effect=trace,fact=[kind,*x,reply['value']])
    append(s.dir/'effects.jsonl',row)
    return row

def collect(s,f,r,start,mode):
    name=f'g{f}{r}{mode}'
    obs=start.copy()
    spent=set()
    trail=[]
    for j in range(5):
        rec=solve(s,name+'/plan/'+str(j),obs,mode if j<4 else 3)
        trail.append(rec)
        q=rec['probe']
        if q==-1:
            break
        require(0<=q<54,'proposal')
        x=[1+q//9%3,1+q//3%3,1+q%3]
        kind=q//27
        require(not any(t[:4]==[kind,*x] for t in obs),'duplicate')
        rec['read']=measure(s,name,j+1,100+q,f,r,x,kind,spent)
        obs.append(rec['read']['fact'])
    require(q==-1,'stop')
    require(read(s,name,'denied',9,999,lambda:None,spent,False) is None,'negative control')
    put(s.dir/(name+'-commit.json'),trail)
    return name

def predict(s,name,base,tests):
    saved=get(s.dir/(name+'-commit.json'))
    obs=base+[row['read']['fact'] for row in saved[:-1]]
    live=solve(s,name+'/use',obs,3,tests)
    require(live['bank']==saved[-1]['bank'],'bank changed')
    masked=solve(s,name+'/revoke',[o for o in obs if o[0]==0],3,tests)
    restored=solve(s,name+'/restore',base+[e['read']['fact'] for e in
                  get(s.dir/(name+'-commit.json'))[:-1]],3,tests)
    require(dict(restored,call=live['call'])==live,'reload')
    conflict=solve(s,name+'/conflict',obs+[[*obs[0][:4],1-obs[0][4]]],3)
    require(not conflict['bank'],'collision')
    put(s.dir/(name+'-answers.json'),dict(live=live,masked=masked,restored=restored,conflict=conflict))

def play(s,dev):
    parent=get(lab.STORE/'pre-01/prior.json')
    hist=parent['history']
    if dev:
        hist=[[3,1,4,0],[5,1,3,1],[3,2,2,1],[4,5,2,0],[1,2,3,0],
              [1,2,1,0],[3,3,2,0],[3,1,1,1],[1,3,2,0],[6,2,4,1]]
    todo=[]
    for f in (0,1):
        for r in ([f] if dev else (0,1)):
            key=f'w{f}{r}'
            initial=[]
            for *x,y in hist:
                effect=[y,'archived'] if f==0 and not dev else execute(f,r,x,0)
                initial.append(dict(x=x,effect=effect))
            start=[[0,*row['x'],row['effect'][0]] for row in initial]
            record=dict(initial=initial)
            if f==0:
                num,proposal=s.call('inspect',key+'/challenge',[4,*parent['weights'],*flat(hist)])
                j,scale,*x,pred=proposal
                require(0<=j<len(hist) and 2<=scale<=4 and x==[v*scale for v in hist[j][:3]]
                        and x not in [t[:3] for t in hist],'challenge')
                got=measure(s,key,1,1000+5*j+scale,f,r,x,0,set())
                record.update(call=num,proposal=proposal,read=got)
                record['revision']=[]
                for tag,extra in [('received',[got['fact'][1:]]),('withdraw',[]),('restore',[got['fact'][1:]])]:
                    ref,(idx,)=s.call('inspect',key+'/'+tag,[5,*parent['weights'],*flat(hist+extra)])
                    record['revision'].append([ref,idx])
                # Stop on absence of an actual counterexample. Do not silently replace the incumbent.
                put(s.dir/(key+'-decision.json'),record['revision'])
                require([v for _,v in record['revision']]==[len(hist),-1,len(hist)],'no confirmed mismatch')
                start.append(got['fact'])
            put(s.dir/(key+'.json'),record)
            names=[collect(s,f,r,start,mode) for mode in range(3)]
            todo.append((key,names,start,f,r))
    # All branches irrevocably committed before emitting the assessment requests.
    tests=list(map(list,product([11,16] if dev else [19,27,44,68,103],repeat=3)))
    put(s.dir/'requests.json',tests)
    for key,names,start,f,r in todo:
        for name in names:
            predict(s,name,start,tests)
    for key,names,start,f,r in todo:
        put(s.dir/(key+'-outcomes.json'),[execute(f,r,x,0) for x in tests])
