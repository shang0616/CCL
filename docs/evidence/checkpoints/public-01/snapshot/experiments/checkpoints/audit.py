"""Separate wire checker. Neither the candidate nor the CPython action adapter is imported."""
from launch import earlier,lab,BASE
from run import rows,put,get,require,digest
from preflight import history,old,possible,profile,rank,GRID,archive
from itertools import product,chain
from pathlib import Path
import json,shutil,subprocess

wire=earlier('audit')
flat=chain.from_iterable
JS="""const check=([f,r,c,a,b,partial])=>{
  let steps=0, last;
  try {
    for(const [n,m] of (r ? [[b,c],[a,b]] : [[a,b],[b,c]])){
      steps++;
      if(f) new DataView(new ArrayBuffer(m)).getUint8(n);
      else {
        const output=new Uint8Array(m);
        output.set(last && !r ? last : new Uint8Array(n));
        last=output;
      }
      if(partial)break;
    }
    return [1,steps];
  }catch(e){if(e instanceof RangeError)return [0,steps];throw e;}
};
const items=JSON.parse(require('fs').readFileSync(0,'utf8'));
process.stdout.write(JSON.stringify(items.map(check)));
"""

def native(out,bank):
    exe=Path(shutil.which('node')).resolve()
    sha=digest(exe.read_bytes())
    require(sha==get(BASE/'public-01/native.json')['sha'],'engine')
    inputs=[i for i,y in bank]
    proc=subprocess.run([str(exe),'-e',JS],input=json.dumps(inputs).encode(),
                         capture_output=True,timeout=10)
    put(out/'native.json',dict(source=JS,sha=sha,inputs=inputs,output=proc.stdout.decode(),
        stderr=proc.stderr.decode(errors='replace'),status=proc.returncode))
    require(not proc.returncode and json.loads(proc.stdout)==[y for i,y in bank],'native diverged')

def expected(f,r,x,k=0):
    c,a,b=x
    tests=[a<b,b<c] if f else [a<=b,b<=c]
    steps=1 if k or not tests[r] else 2
    return [int(tests[r] if k else all(tests)),steps]

def inspect(bank,f,r,x,partial,effect):
    y,path=effect
    c,a,b=x
    require([y,len(path)]==expected(f,r,x,partial),'arithmetic')
    for j,record in enumerate(path):
        slot=r^j
        require(record[:3]==[slot,*([a,b,c][slot:slot+2])],'wrong step')
        if y or j+1<len(path):
            require(record[3:]==(['index',0] if f else ['bytes',record[2]]),'product')
        else:
            require(record[3]==('IndexError' if f else 'ValueError'),'wrong fault')
    bank.append(([f,r,*x,partial],[y,len(path)]))
    return 2 if y else len(path)-1

def signal(h,x):
    end,first=profile(h,x)
    return end,end+first

def consensus(bank,x):
    results=[signal(h,x) for h in bank]
    if not results:
        return [-2,-2]
    return [min(v) if min(v)==max(v) else -1 for v in zip(*results)]

def recommend(active,mode):
    if mode==3:
        return -1,0
    choices=[]
    for part in range(1 if mode==0 else 2):
        for x in GRID:
            yes=sum(profile(h,x)[part] for h in active)
            score=min(yes,len(active)-yes)
            if score:
                a,b,c=x
                code=27*part+9*(a-1)+3*(b-1)+c-1
                choices.append((code,score))
    if not choices:
        return -1,0
    return choices[0] if mode==1 else max(choices,key=lambda p:p[1])

def confirm(calls,key,num,args,expected):
    role,name,values,lines,_=calls.pop(num)
    require((role,name,values,list(map(int,lines)))==('inspect',key,args,expected),'wire '+key)

def replay(calls,key,rec,obs,mode,tests=()):
    active=possible(obs)
    q,s=recommend(active,mode)
    answers=list(flat(consensus(active,x) for x in tests))
    require(rec['bank']==active and (q,s)==(rec['probe'],rec['split']) and rec['answers']==answers,
            'reconstruction '+key)
    confirm(calls,key,rec['call'],[mode,len(obs),*flat(obs),*flat(tests)],
            [len(active),*active,q,s,*answers])
    return q

def score(y,p):
    require(len(y)==len(p),'coverage')
    ok=sum(a==b for a,b in zip(y,p))
    unk=sum(a<0 for a in p)
    return dict(total=len(y),correct=ok,wrong=len(y)-ok-unk,unknown=unk)

def counts(bank):
    return dict(structures=len(bank),behaviors=len({tuple(signal(h,x) for x in GRID) for h in bank}))

def evaluate(d,calls,bank,name,mode,base,f,r,measure,tests,truth):
    obs=base.copy()
    history=get(d/(name+'-commit.json'))
    require(1<=len(history)<=5,'budget')
    steps=0
    stages=[]
    for j,entry in enumerate(history):
        q=replay(calls,name+'/plan/'+str(j),entry,obs,mode if j<4 else 3)
        require((q==-1)==(j==len(history)-1),'length')
        stages.append(counts(entry['bank']))
        if q<0:
            break
        part=q//27
        x=list(list(product(range(1,4),repeat=3))[q%27])
        item=entry['read']
        measure(name,j+1,100+q,f,r,x,part,item)
        obs.append(item['fact'])
        steps+=len(item['effect'][1])
    book=get(d/(name+'-answers.json'))
    for k,tag in [('live','use'),('restored','restore'),('masked','revoke'),('conflict','conflict')]:
        evidence=obs if k!='masked' else [row for row in obs if not row[0]]
        if k=='conflict':
            evidence=obs+[[*obs[0][:4],1-obs[0][4]]]
        replay(calls,name+'/'+tag,book[k],evidence,3,tests if k!='conflict' else [])
    require(not book['conflict']['bank'] and book['live']['answers']==book['restored']['answers'],'restore')
    live=book['live']
    pred=live['answers'][1::2]
    masked=book['masked']['answers'][1::2]
    subset=[i for i,x in enumerate(tests) if expected(f,0,x)!=expected(f,1,x)]
    hits=score(truth,pred)
    forced=[signal(live['bank'][0],x)[1] if live['bank'] else -2 for x in tests]
    initial=history[0]['bank']
    fixed=[signal(initial[0],x)[1] if initial else -2 for x in tests]
    count=len(history)-1
    ans=dict(path=stages,final=score([int(y==2) for y in truth],live['answers'][::2]),stage=hits,
             subset=score([truth[i] for i in subset],[pred[i] for i in subset]),
             forced=score(truth,forced),no_new=score(truth,fixed),masked=score(truth,masked),
             lost=sum(a==y and b!=y for a,b,y in zip(pred,masked,truth)),queries=count,
             intermediate=sum(o[0] for o in obs),actions=steps,
             net=hits['correct']-hits['wrong']-count-int(f==0))
    if not f:
        dev=get(BASE/'dev-02/g3-comparison.json')
        ans['prior_four_end']=score(dev['observed'][-4:],[consensus(live['bank'],x)[0] for x in dev['inputs'][-4:]])
    return ans

def review(d,out,dev):
    parent=history()
    require(get(lab.STORE/'pre-01/prior.json')==parent,'prior')
    tests=get(d/'requests.json')
    require(tests==list(map(list,product([11,16] if dev else [19,27,44,68,103],repeat=3))),'domain')
    calls=wire.wires(d)
    ledger,permits=wire.facts(d,calls)
    actions=rows(d/'effects.jsonl')
    bank=[]
    def measure(name,t,item,f,r,x,part,row):
        key=f'{name}/teach/{t}'
        y=row['effect'][0]
        require(ledger.pop(key)==[t,item,y] and permits.pop(key)['ticket']
                and row['key']==key and row['fact']==[part,*x,y] and actions.pop(0)==row,'binding')
        inspect(bank,f,r,x,part,row['effect'])
    reports={}
    oldtable=archive()
    for f in (0,1):
        pair=[]
        for r in ([f] if dev else [0,1]):
            key=f'w{f}{r}'
            record=get(d/(key+'.json'))
            base=[]
            for row in record['initial']:
                x=row['x']
                raw=row['effect']
                if f or dev:
                    inspect(bank,f,r,x,0,raw)
                else:
                    require(raw==[oldtable[rank(x)],'archived'],'source outcome')
                base.append([0,*x,raw[0]])
            if not dev:
                require([t[1:4] for t in base]==[t[:3] for t in parent['history']],'columns')
            root={}
            if not f:
                w=parent['weights']
                hist=[o[1:] for o in base]
                require(dev or hist==parent['history'],'initial exposure')
                j,scale,x,y=next((j,k,[a*k for a in x],y) for j,(*x,y) in enumerate(hist)
                    for k in range(2,5) if old(w,[a*k for a in x])!=y)
                proposal=[j,scale,*x,old(w,x)]
                require(proposal==record['proposal'],'scale')
                confirm(calls,key+'/challenge',record['call'],[4,*w,*flat(hist)],proposal)
                measure(key,1,1000+5*j+scale,f,r,x,0,record['read'])
                base.append(record['read']['fact'])
                require(record['revision']==get(d/(key+'-decision.json')),'decision log')
                require(len(record['revision'])==3,'revision length')
                for (num,idx),tag in zip(record['revision'],('received','withdraw','restore')):
                    known=hist+([] if tag=='withdraw' else [base[-1][1:]])
                    witness=next((i for i,(*z,v) in enumerate(known) if old(w,z)!=v),-1)
                    confirm(calls,key+'/'+tag,num,[5,*w,*flat(known)],[witness])
                    require(idx==witness,'revision')
                root.update(challenge=dict(point=x,predicted=proposal[-1],received=base[-1][-1],
                           actions=len(record['read']['effect'][1]),refuted=proposal[-1]!=base[-1][-1]))
            actual=get(d/(key+'-outcomes.json'))
            truth=[inspect(bank,f,r,x,0,e) for x,e in zip(tests,actual,strict=True)]
            end=[int(t==2) for t in truth]
            if not f:
                root.update(R13=score(end,[oldtable[rank(x)] for x in tests]),
                            R16=score(end,[old(w,x) for x in tests]))
            direct=[2 if ok else steps-1 for ok,steps in (expected(f,r,x) for x in tests)]
            root.update(direct_privileged=score(truth,direct))
            methods={}
            for mode,kind in enumerate(['end','simple','joint']):
                name=f'g{f}{r}{mode}'
                methods[kind]=evaluate(d,calls,bank,name,mode,base,f,r,measure,tests,truth)
                require(permits.pop(name+'/denied/9')['ticket'] is None,'denial')
            root.update(methods=methods)
            reports[key]=root
            pair.append((end,truth,base))
        if not dev:
            require(pair[0][0]==pair[1][0] and pair[0][1]!=pair[1][1]
                    and pair[0][2]==pair[1][2],'twins')
    require(not calls and not ledger and not actions and not permits,'unaccounted')
    native(out,bank)
    result=dict(worlds=reports,checked=len(bank))
    if not dev:
        for family in (0,1):
            # Twins expose identical replies until the first paid intermediate read.
            for mode in range(3):
                traces=[]
                for reverse in (0,1):
                    trace=[]
                    for rec in get(d/f'g{family}{reverse}{mode}-commit.json'):
                        trace.append([rec['bank'],rec['probe']])
                        if rec['probe']>=27:
                            break
                    traces.append(trace)
                require(traces[0]==traces[1],'premature information')
        for k in ('simple','joint'):
            result[k]=all(all(reports[f'w{f}{r}']['methods'][k]['stage']['correct']==len(tests)
                         and reports[f'w{f}{r}']['methods'][k]['lost']>0 for r in (0,1))
                         and sum(reports[f'w{f}{r}']['methods'][k]['net']-
                                 reports[f'w{f}{r}']['methods']['end']['net'] for r in (0,1))>0
                         for f in (0,1))
    put(out/'score.json',result)
    if d!=out:
        for k in ('score.json','native.json'):
            require((d/k).read_bytes()==(out/k).read_bytes(),'replication')
