"""Rebuild the observation, permission and inference chain without importing trial or actions."""
from launch import earlier,lab,BASE
from run import require,get,put,rows,digest,packed
from preflight import parents,identity
from baselines import space,preferred,votes,offline,dot
from itertools import product,chain
from pathlib import Path
import shutil,subprocess,json

wire=earlier('audit')
flat=chain.from_iterable
JS="""const fs=require('fs');
const test=([op,a,b,c])=>{
  try{
    switch(op){
      case 'offset': new Uint8Array(b).set(new Uint8Array(a),c); break;
      case 'shorts': {
        const view=new DataView(new ArrayBuffer(b));
        for(let j=0;j<a;j++)view.setUint16(c+2*j,j,true);
        break;
      }
      case 'second': {
        let n=0;
        for(let j=a;j<b;j+=c)if(++n===2)return 1;
        return 0;
      }
      case 'relay': {
        const mid=new Uint8Array(b);
        mid.set(new Uint8Array(a));
        new Uint8Array(c).set(mid);
        break;
      }
      default: throw Error(op);
    }
    return 1;
  }catch(e){if(e instanceof RangeError)return 0;throw e;}
};
process.stdout.write(JSON.stringify(JSON.parse(fs.readFileSync(0,'utf8')).map(test)));
"""

def native(out,examples):
    node=Path(shutil.which('node')).resolve()
    sha=digest(node.read_bytes())
    require(sha==get(BASE/'review-01/derived/node.json')['sha'],'node identity')
    inputs=[r[:-1] for r in examples]
    p=subprocess.run([str(node),'-e',JS],input=json.dumps(inputs).encode(),
                     capture_output=True,timeout=10)
    put(out/'native.json',dict(sha=sha,exe=str(node),source=JS,x=inputs,
        status=p.returncode,errors=p.stderr.decode(errors='replace'),output=p.stdout.decode()))
    require(not p.returncode and json.loads(p.stdout)==[r[-1] for r in examples],'native mismatch')
    for op,a,b,c,y in examples:
        require(all(1<=j<=1024 for j in (a,b,c)) and
            {'offset':a+c<=b,'shorts':2*a+c<=b,'second':a+c<b,'relay':a<=b<=c}[op]==y,'math')

def check_call(calls,num,key,frame,ans):
    role,name,sent,lines,_=calls.pop(num)
    require((role,name,sent,list(map(int,lines)))==('infer',key,frame,ans),'wire '+key)

def solve(calls,key,facts,m,allow):
    bank=space(facts)
    j,t=preferred(bank)
    size=sum(hi-lo+1 for a,b,c,lo,hi in bank)
    q=-1
    if size>1 and allow:
        q=next((i for i,x in enumerate(product(range(1,7),repeat=3)) if votes(bank,x)==-1),-1)
    require(m==dict(call=m['call'],n=len(bank),weights=bank,pick=j,t=t,size=size,query=q),'rules '+key)
    check_call(calls,m['call'],key,[0,int(allow),*flat(facts)],
               [len(bank),size,j,t,*flat(bank),q])
    return q

def restore(x,order):
    return [x[order.index(i)] for i in range(3)]

def expr(model,order):
    if not model['n']:
        return None
    return restore(model['weights'][model['pick']],order)+[model['t']]

def batches(calls,key,m,xs,parts):
    res=[]
    agree=[]
    bank=m['weights']
    for p in parts:
        i=len(res)
        block=xs[i:i+len(p['pred'])]
        require(block and len(p['consensus'])==len(p['pred']),'chunk')
        check_call(calls,p['call'],key+'/'+str(i),
            [1,len(bank),m['pick'],m['t'],*flat(bank),*flat(block)],
            list(flat(zip(p['pred'],p['consensus']))))
        res.extend(p['pred'])
        agree.extend(p['consensus'])
    require(agree==[votes(bank,x) for x in xs] and res==[
        int(dot(x,bank[m['pick']])>=m['t']) if bank else -2 for x in xs],'application')
    return res,agree

def domain(task,dev,seen):
    if dev:
        return {(0,(2,7,4)),(0,(3,5,1)),(0,(2,5,6)),(0,(4,1,5))}
    groups=[list(range(7,13)),[17,29,48,71,96,127],[260,311,375,482,570,701]]
    result={(i,x) for i,g in enumerate(groups) for x in product(g,repeat=3) if x not in seen}
    if task!='relay':
        for a,c in product([13,23,47,89,131],repeat=2):
            low={'offset':a+c,'second':a+c+1,'shorts':a+a+c}[task]
            result.update((3,(a,b,c)) for b in range(low-1,low+2) if (a,b,c) not in seen)
    return result

def totals(pred,bits):
    require(len(pred)==len(bits),'length')
    return dict(n=len(pred),correct=sum(p==y for p,y in zip(pred,bits)),
        wrong=sum(p>=0 and p!=y for p,y in zip(pred,bits)),
        unknown=sum(p<0 for p in pred),false_positive=sum(p==1 and not y for p,y in zip(pred,bits)),
        positives=sum(bits))

def wider(rule,history,test):
    if not rule:
        return None
    for j in range(3):
        other=[a*256+int(i==j) for i,a in enumerate(rule)]
        def pred(r,x):
            return int(dot(r[:3],x)>=r[3])
        if all(pred(other,x)==y for x,y in history):
            for x,y in test:
                if pred(rule,x)==y and pred(other,x)!=y:
                    return dict(wider=other,x=x,truth=y,alternative=1-y,matched=len(history))
    return None

def review(d,out,dev):
    require(identity()==get(lab.STORE/'pre-01/solver.json'),'solver identity')
    # Compare the canonical archive bytes, then use the decoded wire format throughout.
    path=lab.STORE/'pre-01/history.json'
    require(packed(parents())+b'\n'==path.read_bytes(),'parents')
    history=get(path)
    calls=wire.wires(d)
    ledger,tokens=wire.facts(d,calls) if (d/'permissions.jsonl').exists() else ({},{})
    feedback=rows(d/'feedback.jsonl') if (d/'feedback.jsonl').exists() else []
    require(len(ledger)==len(tokens)==len(feedback)==len(rows(d/'receipts.jsonl')
             if (d/'receipts.jsonl').exists() else []),'receipt count')
    reports={}
    examples=[]
    for i,task in enumerate(('offset','shorts','second','relay')):
        w='g'+str(i)
        def load(part):
            return get(d/f'{w}-{part}.json')
        inp=load('input')
        order=inp['order']
        require(sorted(order)==[0,1,2] and inp['task']==task,'columns')
        facts=[]
        evidence=[]
        for r in inp['initial']:
            x=restore(r['x'],order)
            y=r['raw'][0]
            facts.append(r['x']+[y])
            evidence.append((x,y))
            examples.append([task,*x,y])
        h=len(facts)
        if not dev:
            require([x for x,y in evidence]==[r['x'] for r in history],'input')
            if task=='offset':
                require([r['raw'] for r in inp['initial']]==[[r['bit'],'archive'] for r in history],'history')
        trail=load('commit')
        require(1<=len(trail)<=7,'budget')
        for k,record in enumerate(trail):
            q=solve(calls,w+'/solve/'+str(k),facts,record['model'],k<6)
            require((q==-1)==(k==len(trail)-1),'stopping')
            if q==-1:
                break
            x=list(product(range(1,7),repeat=3))[q]
            y=record['raw'][0]
            key=f'{w}/teach/{k+1}'
            require(record['fact']==[*x,y] and x not in [r[:3] for r in facts] and record['key']==key
                and ledger.pop(key)==[k+1,100+q,y] and tokens.pop(key)['ticket']
                and feedback.pop(0)==dict(world=w,version=k+1,row=record),'query')
            facts.append([*x,y])
            x=restore(x,order)
            evidence.append((x,y))
            examples.append([task,*x,y])
        states=load('states')
        solve(calls,w+'/revoke',facts[:h],states['revoke'],True)
        solve(calls,w+'/recover',facts,states['recover'],len(trail)<7)
        solve(calls,w+'/conflict',facts+[facts[0][:3]+[1-facts[0][3]]],states['conflict'],False)
        result=load('predictions')
        req=result['requests']
        seen={tuple(x) for x,y in evidence}
        if not dev and task=='offset':
            seen.update(map(tuple,get(BASE/'review-01/derived/node.json')['x']))
        expected=domain(task,dev,seen)
        require(len(req)==len(expected) and {(k,tuple(x)) for k,x in req}==expected,'test domain')
        actual=load('outcomes')
        require(len(actual)==len(req),'truth count')
        test=[(x,v[0]) for (_,x),v in zip(req,actual)]
        examples.extend([task,*x,y] for x,y in test)
        xs=[r[:3] for r in facts]+[[x[j] for j in order] for x,y in test]
        ys=[y for x,y in test]
        predictions,integer=offline(facts,xs)
        n=len(facts)
        for label,m in [('initial',trail[0]['model']),('active',trail[-1]['model'])]:
            predictions[label],predictions[label+'_consensus']=batches(
                calls,w+'/'+label,m,xs,result['outputs'][label])
        slices={}
        for k in sorted({l for l,x in req}):
            idx=[j for j,(l,x) in enumerate(req) if l==k]
            slices[str(k)]={name:totals([p[n+j] for j in idx],[ys[j] for j in idx])
                            for name,p in predictions.items()}
        scores={name:totals(p[n:],ys) for name,p in predictions.items()}
        old={name:totals(p[:h],[r[3] for r in facts[:h]]) for name,p in predictions.items()}
        final=expr(trail[-1]['model'],order)
        harm=sum(a==y and b!=y for a,b,y in zip(predictions['initial'][n:],predictions['active'][n:],ys))
        gain=scores['active']['correct']-scores['initial']['correct']
        full=bool(final) and old['active']['correct']==h and scores['active']['correct']==len(ys)
        reports[task]=dict(order=order,initial=h,requests=n-h,probes=evidence[h:],integer=integer,
            initial_rule=expr(trail[0]['model'],order),rule=final,remaining=[r['model']['size'] for r in trail],
            wider=wider(final,evidence,test),old=old,slices=slices,scores=scores,full=full,
            gain=gain,harm=harm,worth=(gain>n-h and harm==0) if n>h else None,
            reject=scores['active']['unknown']==len(ys))
        put(out/(w+'-comparison.json'),dict(predictions=predictions,inputs=xs,
                                           observed=[r[3] for r in facts]+ys))
    require(not calls and not ledger and not tokens and not feedback,'unused records')
    native(out,examples)
    s=reports['offset']
    keep=s['full'] and any(s['scores'][k]['wrong'] for k in ('tree','nearest','unit','integer'))
    result=dict(tasks=reports,original=keep,reuse=all(reports[k]['full'] for k in ('second','shorts')),
                outside=reports['relay']['reject'],checked=len(examples),author='same, no blind review')
    put(out/'score.json',result)
    if d!=out:
        for p in ['score.json','native.json',*[f'g{k}-comparison.json' for k in range(4)]]:
            require((out/p).read_bytes()==(d/p).read_bytes(),'replication '+p)
