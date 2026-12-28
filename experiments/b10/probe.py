"""Run one ordered public trace, or read back the stored receipts with no subprocesses."""
from collections import Counter
import json
from capture import (BASIC,phase,options,need,read,write,old,assemble)
from protocol import FILES,ledger,preflight,execute


class Replay:
    """Recover GNU output from the next reader's raw input. Compare every actual frame."""
    def __init__(self,folder):
        self.paths=read(folder/'environment.json')['paths']
        self.rows=list(old.stream(folder/'raw.jsonl.gz'))
        self.index=0
        self.stats={}

    def __call__(self,key,tool,argv,data):
        row,raw=self.rows[self.index]
        self.index+=1
        inputs={k:v for k,v in raw.items() if k not in ('stdin','stdout','stderr')}
        need(row['name']==key and row['args']==[self.paths[tool],*argv] and inputs==data
             and row['role']==('s0-b10' if tool=='s0' else 'static'),'replay',key)
        if tool=='as':
            need(not raw['stdout'],'unexpected assembler output')
            return self.rows[self.index][1]['pair.obj']
        if tool=='s0':
            self.stats[key.split('/')[1]]=dict(steps=json.loads(raw['stdout'])['stats']['steps'],
                process_ns=row['wall_ns'],frame_bytes=len(raw['frame.txt']))
        return raw['stdout']

    def end(self):
        need(len(self.rows)==self.index,'extra calls')


def dry_inputs(base):
    replay=Replay(base/'dry')
    dry=[assemble(replay,str(i),*q) for i,q in enumerate([(0,'dry',0),(8,'exampletarget',1)])]
    replay.end()
    return dry


def audit(base,pre):
    check=Replay(base/pre)
    plan=preflight(check,ledger(),dry_inputs(base))
    need(json.loads(json.dumps(plan))==read(base/pre/'plan.json'),'preflight drift')
    check.end()
    calls=Replay(base/'run')
    results=execute(calls)
    calls.end()
    need(results==read(base/'run/results.json'),'delivery drift')
    for key,row in results.items():
        row.update(calls.stats[key])
    def diff(method):
        return dict(same=sum(r[method]==r['receipt'] for r in results.values()),
            false_accept=[k for k,r in results.items() if r[method][0]==0 and r['receipt'][0]!=0],
            missed=[k for k,r in results.items() if r[method][0]!=0 and r['receipt'][0]==0])
    return dict(counts=dict(Counter(str(r['receipt'][0]) for r in results.values())),
                steps=sum(r['steps'] for r in results.values()),
                process_ns=sum(r['process_ns'] for r in results.values()),
                frame_bytes=sum(r['frame_bytes'] for r in results.values()),
                direct=diff('direct'),by_name=diff('by_name'),cases=results)


def main():
    args,base,rows=options(['precheck','run','review','audit'])
    passed=[r['action'] for r in rows if r['passed']]
    need(passed and passed[0]=='dry' and old.sources(BASIC)==read(base/'dry/sources.json'),'dry first')
    if args.stage=='precheck':
        need(passed==['dry'],'preflight order')
        with phase(args,base,rows,FILES,3) as (folder,call):
            write(folder/'plan.json',preflight(call,ledger(),dry_inputs(base)))
        return
    need(len(passed)>=2 and passed[1].startswith('precheck-'),'precheck required')
    pre=passed[1]
    need(read(base/pre/'sources.json')==old.sources(FILES),'inputs changed')
    if args.stage=='run':
        need(passed==['dry',pre] and not (base/'run').exists(),'single primary run')
        count=read(base/pre/'plan.json')['planned']
        with phase(args,base,rows,FILES,count) as (folder,call):
            write(folder/'results.json',execute(call))
    elif args.stage=='review':
        need(passed==['dry',pre,'run'],'review order')
        with phase(args,base,rows,FILES,0) as (folder,_):
            write(folder/'report.json',audit(base,pre))
    else:
        need(passed==['dry',pre,'run','review'],'incomplete')
        report=audit(base,pre)
        need(report==read(base/'review/report.json'),'report drift')
        report.pop('cases')
        print(json.dumps(report,ensure_ascii=False))


if __name__=='__main__':
    main()
