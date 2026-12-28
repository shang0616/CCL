"""B11. Separate generation from external controls. Audit reads stored traces only."""
import json
from zipfile import ZipFile,ZipInfo
from record import CASES,FILES,PREV,EMIT,RESOLVE,old,options,phase,run,Replay,need,read,write,digest,check
from compare import direct,wire,compare,controls
from protocol import inspect,origin,request,provider,ledger,decide


def generate(call):
    blobs={}
    for key,label,cells,_,_ in CASES['requests']:
        data=bytes(run(call,'emit/'+key,EMIT,wire(label,cells)))
        need(check(data,label,cells)==inspect(data)==direct(label,cells),key)
        blobs[key]=data
    for key,packet in CASES['invalid'].items():
        need(run(call,'invalid/'+key,EMIT,packet)==[-1],'invalid',key)
    need([i for i,(x,y) in enumerate(zip(blobs['before'],blobs['after'],strict=True)) if x!=y]==[76],
         'only the slot moves')
    return blobs


def precheck(call):
    one=bytes(run(call,'hand/a',EMIT,wire('root',['paper'])))
    two=bytes(run(call,'hand/b',EMIT,wire('anchor',[7,'specimenx'])))
    need(len(one)==118 and one[44]==68 and one[8]==78 and
         check(one,'root',['paper'])==inspect(one)==(0,'paper',0),'single')
    need(len(two)==136 and two[44]==76 and two[8]==86 and
         check(two,'anchor',[7,'specimenx'])==inspect(two)==(8,'specimenx',1),'double')
    wrong=one[:72]+b'\x01'+one[73:]
    for reader in (inspect,lambda b:check(b,'root',['paper'])):
        try:
            reader(wrong)
        except ValueError:
            pass
        else:
            raise ValueError('wrong symbol accepted')
    group=provider(ledger(),'base')
    for key,data,want in [('absent',one,[2]),('index',wrong,[-1])]:
        packet=request(0,'paper',origin('x_y/1'),data,[group])
        need(run(call,'dry/'+key,RESOLVE,packet)==want,'dry reader',key)
    n=len(CASES['requests'])
    return dict(hand=[len(one),len(two)],generate=n+len(CASES['invalid']),
                compare=2*n+len(CASES['controls'])+1,external=3*n)


def stored(base):
    replay=Replay(base/'generate')
    blobs=generate(replay)
    replay.end()
    with ZipFile(base/'generate/objects.zip') as archive:
        need(archive.namelist()==[k+'.obj' for k in blobs],'members')
        for k,b in blobs.items():
            need(archive.read(k+'.obj')==b,k,'byte handoff')
    return blobs,replay.calls


def contamination():
    # Reconstruct the host failure without running the historical script or CCL.
    db=ledger()
    _,used=provider(db,'base')
    only_neighbor=dict(used)
    used['alpha']=(0,None)
    _,shared=provider(db,'base')
    need(shared is used,'sharing changed')
    def drop_beta(table):
        table['beta']=(16,None)
        return decide(0,'alpha',origin('x_y/1'),(0,'alpha',0),[table])
    a,b=drop_beta(shared),drop_beta(only_neighbor)
    need((a,b)==([4],[0,0,0]),'counterexample')
    return dict(shared=a,isolated=b)


def audit(base,pre,failed=False):
    first=Replay(base/pre)
    need(precheck(first)==read(base/pre/'plan.json'),'plan')
    first.end()
    objects,costs=stored(base)
    replay=Replay(base/'compare')
    changes=CASES['controls']
    n=changes.index('withdraw-neighbor') if failed else len(changes)
    result=compare(replay,objects,changes[:n])
    replay.end()
    if failed:
        need(len(replay.rows)==69 and replay.rows[-1][0]['name']=='control/withdraw-used' and
             "('reference', 'withdraw-neighbor')" in read(base/'compare/error.json')['traceback']
             and not (base/'compare/results.json').exists(),'interruption')
    else:
        need(result==read(base/'compare/results.json'),'comparison drift')
    rows=list(result['cases'].values())
    return dict(count=len(rows),matched=sum(r['receipt'][0]==0 for r in rows),
        fixed=sum(r['fixed'] for r in rows),size=sum(r['size'] for r in rows),
        gnu=sum(r['gnu'] for r in rows),invalid=len(CASES['invalid']),
        interrupted=failed,unrun=changes[n:],counterexample=contamination() if failed else None,
        reconstructed=result,controls=len(result['controls']),costs=dict(**first.calls,**costs,**replay.calls))


def interrupted(args,base,history):
    prefix=[('precheck-01',4,True),('generate',22,True),('compare',33,False)]
    stages=['review','supplement','audit']
    need(args.stage in stages,'failed comparison is final')
    expected=prefix+[('review',0,True),('supplement',5,True)][:stages.index(args.stage)]
    need([(r['action'],r['calls'],r['passed']) for r in history]==expected,'recovery order')
    before=read(base/'compare/sources.json')
    now=old.sources(FILES)
    need(before==read(base/'precheck-01/sources.json')==read(base/'generate/sources.json'),'previous drift')
    need({p for p in now if before.get(p)!=now[p]}==
         {'experiments/b11/'+p+'.py' for p in ('record','probe','compare')},'only host changes')
    for path,sha in before.items():
        if '/b11/' in path:
            need(digest(base/'compare'/((old.ROOT/path).name+'.txt'))==sha,'snapshot',path)
    for stage,_,_ in expected[3:]:
        need(read(base/stage/'sources.json')==now,'later drift')
    if args.stage=='review':
        with phase(args,base,history,0) as (folder,_):
            write(folder/'report.json',audit(base,'precheck-01',True))
        return
    report=read(base/'review/report.json')
    def rest(call):
        objects,_=stored(base)
        names=report['unrun']
        need(names==CASES['controls'][8:] and len(names)==5,'outstanding checks')
        return controls(call,objects,ledger(),names)
    if args.stage=='supplement':
        with phase(args,base,history,5) as (folder,call):
            need(audit(base,'precheck-01',True)==report,'prefix changed')
            write(folder/'results.json',rest(call))
        return
    need(audit(base,'precheck-01',True)==report,'prefix drift')
    replay=Replay(base/'supplement')
    need(rest(replay)==read(base/'supplement/results.json'),'supplement drift')
    replay.end()
    report.pop('reconstructed')
    print(json.dumps(dict(prefix=report,separate=replay.calls)))


def main():
    args,base,history=options()
    passed=[r['action'] for r in history if r['passed']]
    stage=args.stage
    parent=read(PREV/'index.json')
    need(parent['decision']=='bounded_static_correspondence' and
         all(digest(old.ROOT/p)==h for p,h in parent['sha256'].items()),'B10 history')
    if (base/'compare/error.json').exists():
        return interrupted(args,base,history)
    if stage=='precheck':
        need(not passed,'precheck order')
        with phase(args,base,history,4) as (folder,call):
            write(folder/'plan.json',precheck(call))
        return
    order=['generate','compare','review','audit']
    need(passed and passed[0].startswith('precheck-') and passed[1:]==order[:order.index(stage)],
         'phase order')
    need(stage!='supplement','supplement requires an interruption')
    pre=passed[0]
    need(all(read(base/k/'sources.json')==old.sources(FILES) for k in passed),'drift')
    if stage=='audit':
        report=audit(base,pre)
        need(report==read(base/'review/report.json'),'audit drift')
        print(json.dumps(report))
        return
    plan=read(base/pre/'plan.json')
    with phase(args,base,history,plan.get(stage,0)) as (folder,call):
        if stage=='generate':
            blobs=generate(call)
            with ZipFile(folder/'objects.zip','x') as archive:
                for key,data in blobs.items():
                    archive.writestr(ZipInfo(key+'.obj'),data)
        elif stage=='compare':
            objects,_=stored(base)
            write(folder/'results.json',compare(call,objects,CASES['controls']))
        else:
            write(folder/'report.json',audit(base,pre))


if __name__=='__main__':
    main()
