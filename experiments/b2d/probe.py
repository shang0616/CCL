"""One bounded B2d-f probe. All programs run in both a CCL and a C interpreter."""
import argparse
from collections import Counter
import gzip
import json
import os
from pathlib import Path
import platform
import shutil
import sys
import tempfile
import threading
import traceback

import oracle
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
EX=ROOT/'examples/b2d'
BASE=ROOT/'docs/evidence/b2d'
G2=ROOT/'docs/evidence/b2/public-01/g2.txt'
sys.path.insert(0,str(ROOT/'experiments/b2'))
import run as b2
from run import check, put, parse, encode, digest, size, Product, Meter

INPUTS=[G2,ROOT/'examples/b1/seed.cclng',ROOT/'experiments/e1/v1/meter.py',ROOT/'experiments/b2/run.py',
        ROOT/'experiments/b2/reference.py',*(ROOT/'examples/b2'/p for p in
        ['assembler.ma','reverse.ma','stream.ma','machine.cclng']),
        *(EX/p for p in ['prefix.ma','table.ma','interpreter.ma','machine.cclng']),
        *(HERE/p for p in ['contract.json','probe.py','runner.c','oracle.py'])]


class Batch(b2.Public):
    def __init__(self,tmp,meter,folder,exe,prior):
        self.folder,self.meter,self.prior=folder,meter,prior
        self.calls=self.seq=0
        self.log=gzip.open(folder/'raw.jsonl.gz','wt',encoding='utf-8')
        self.s0,self.native=tmp/'ccl',tmp/'native'
        self.s0.mkdir()
        self.native.mkdir()
        self.table={}
        self.exe=exe.resolve(strict=True)
        self.gcc=Path(shutil.which('gcc')).resolve(strict=True)
        self.guest=self.native/'guest.exe'
        shutil.copyfile(EX/'machine.cclng',self.s0/'machine.cclng')
        shutil.copyfile(ROOT/'examples/b2/machine.cclng',self.s0/'bridge.cclng')
        shutil.copyfile(ROOT/'examples/b1/seed.cclng',self.s0/'b1.cclng')

    def prepare(self):
        version=self.call('gcc','version',self.native,[self.gcc,'--version'],{})[0]
        self.call('build','compile',self.native,[self.gcc,'-std=c99','-O2','-Wall',
                  '-Wextra','-Werror',HERE/'runner.c','-o',self.guest],{})
        put(self.folder/'identity.json',dict(platform=platform.platform(),python=sys.version,
            version=version.decode().splitlines()[0],executables={f.name:digest(f) for f in
            [self.exe,self.gcc,self.guest]}))

    def execute(self,name,image,data,mode=8,slots=0,fuel=65536,cap=512,bridge=False):
        check(name not in self.table,name)
        code=image.s0 if isinstance(image,Product) else parse(image)
        check(code==parse(image) and len(code)<=512 and len(data)<=600,name,'interface')
        src='bridge' if bridge else 'machine'
        request=[mode,fuel,cap,len(code)]+([] if bridge else [slots])+code+data
        call=[self.exe,'run',src+'.cclng','--no-project','--input','request.txt','--json','--steps','24000000']
        report=json.loads(self.call(name,'s0-'+src,self.s0,call,{'request.txt':encode(request)})[0])
        stats=report['stats']
        check(report['fault'] is None and not stats['live_bytes'] and not stats['live_buffers'],name,'S0')
        obs=list(map(int,report['output']))
        if bridge:
            check(obs[0]==0 and obs[3]==1 and mode==6 and not slots,name,'original ABI')
            obs[3]=0
        payload,meta=self.call(name,'native',self.native,
            [self.guest,str(mode),str(fuel),str(cap),'image','source',str(slots)],
            {'image':image,'source':encode(data)})
        fields=parse(meta)
        prediction,extra=oracle.replay(code,data,mode,fuel,cap,slots)
        check(len(fields)==9 and obs==fields[:4]+parse(payload)==prediction,name,
              'receipt disagreement',obs[:8],fields[:4],prediction[:8])
        check((not payload) if obs[0] else len(obs)-4==obs[2],name,'leaked output')
        self.table[name]=dict(state=obs[:4],image_words=len(code),source_words=len(data),
                              slots=slots,committed=len(obs)-4,s0_steps=stats['steps'],
                              peak_bytes=stats['peak_bytes'],qpc=fields[4:],**extra)
        return obs[0],Product(payload,obs[4:])

    def assemble(self,name,image,source,mode,bridge=False):
        expected=oracle.assemble(source)
        status,body=self.execute(name,image,source,mode,300 if mode==8 else 0,bridge=bridge)
        if expected is None:
            check(status in (3,6,7),name,'invalid source accepted',status)
        else:
            check((status==5 and not bridge) or (not status and parse(body)==expected),name,'assembly',status)
        return status,body


def exercise(b):
    b.prepare()
    def read(path):
        return parse(path.read_bytes())
    base,short,stream=[read(ROOT/'examples/b2'/n) for n in ('assembler.ma','reverse.ma','stream.ma')]
    pre,tab,interp=[read(EX/n) for n in ('prefix.ma','table.ma','interpreter.ma')]
    g2=G2.read_bytes()
    check(parse(g2)==oracle.assemble(base),'protected seed')
    _,prefix=b.assemble('G2-to-P',g2,pre,6,True)
    _,table=b.assemble('P-to-T',prefix,tab,6,True)
    methods=[('G2',g2,6),('P',prefix,6),('T',table,8)]
    improvements=[]
    for key,source in oracle.comparisons(short,base,pre,tab,interp):
        ok={}
        for name,program,mode in methods:
            if name=='G2' and any(r[0]>6 for r in oracle.rows(source)):
                continue
            status,body=b.assemble(name+'/'+key,program,source,mode)
            ok[name]=status==0
        if ok['T'] and not ok['P']:
            improvements.append(key)
        if key in ('padded','descending','table','interpreter'):
            check(ok['T'],key,'table budget')
        print(key,ok,flush=True)
    check(improvements,'no incremental coverage over prefix')
    for key,source in oracle.invalid():
        check(oracle.assemble(source) is None,key)
        for name,program,mode in methods[1:]:
            b.assemble(name+'/reject-'+key,program,source,mode)
    for name,mode,slots,status in [('disabled',6,0,2),('no-arena',8,0,8),('odd',8,3,8),('exact',8,4,0)]:
        actual,body=b.execute(name,table,short,mode,slots)
        check(actual==status and (status or parse(body)==oracle.assemble(short)),name)
    ret=[4,1,0,0]
    for name,code,slots,want in [
        ('dead-field',ret+[7,2,16,0]+ret,2,2),
        ('last-slot',[0,2,299,0,0,3,57,0,7,3,2,0,6,2,2,0,5,2,0,0]+ret,300,0),
        ('fail-written',[0,2,19,0,7,2,1,0,5,2,0,0,7,2,2,0]+ret,1,8),
        ('clean-read',[6,2,1,0,5,2,0,0]+ret,1,0)]:
        st,result=b.execute(name,encode(code),[],8,slots)
        check(st==want and (want or parse(result)==[57 if name=='last-slot' else 0]),name)
    put(b.folder/'gate.json',dict(extra=improvements,calls=b.calls))
    print('qualified',b.calls,b.meter.sample(),flush=True)
    _,t1=b.assemble('T1',table,tab,8)
    _,t2=b.assemble('T2',t1,tab,8)
    check(t1==t2==table,'self build')
    (b.folder/'table.words').write_bytes(t2)
    assembled={}
    for name,source in [('vm',interp),('stream',stream),('reverse',short)]:
        status,image=b.assemble('T2-'+name,t2,source,8)
        check(not status,name)
        assembled[name]=image
    vm=assembled['vm']
    (b.folder/'vm.words').write_bytes(vm)

    # Precondition: each layer receives a valid, statically checked child image.
    def wrap(image,data,slots,fuel,cap):
        code=parse(image)
        check(oracle.legal(code,8) and 16+slots<=300 and len(code)+4+len(data)<=600,
              'not eligible for interpretation')
        return [len(code),fuel,cap,slots,*code,*data]

    for key,code,data,n,fuel,cap,want,values in oracle.child_cases(assembled['stream'],assembled['reverse']):
        image=code if isinstance(code,Product) else encode(code)
        direct,out=b.execute('direct/'+key,image,data,8,n,fuel,cap)
        check(direct==want and parse(out)==values,key,'direct')
        frame=wrap(image,data,n,fuel,cap)
        name='inner/'+key
        indirect,other=b.execute(name,vm,frame,8,16+n)
        outcome=b.table[name]['state']
        reason=outcome[3] if indirect==7 else indirect
        check(reason==direct and other==out and outcome[2]==b.table['direct/'+key]['state'][2],
              key,'child outcome',outcome,direct)
        if key=='emit-code':
            # B1 sum returns an integer rather than a commit code. Use its actual ABI.
            result,steps=b.ccl('product-sum','b1',[3,8192,len(values),*other.s0,7,-3])
            check(result[-4:]==[0,1,9,10],'generated sum',result)
            b.table['product-sum']=dict(tail=result[-4:],s0_steps=steps)
        if key in ('copy-cell','flow','zero','same-register'):
            second=wrap(vm,frame,16+n,65536,512)
            nested,final=b.execute('twice/'+key,vm,second,8,32+n)
            check(nested==0 and final==out,key,'nested')
    frame=wrap(assembled['reverse'],[4,7],0,128,2)
    halted,empty=b.execute('outer-stop',vm,frame,8,16,10)
    check(halted==5 and not empty,'enclosing fuel')
    status,final=b.execute('restore',vm,frame,8,16)
    check(status==0 and parse(final)==[7,4],'restoration')


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('batch')
    parser.add_argument('--ccl',type=Path,required=True)
    args=parser.parse_args()
    check(args.batch.isascii() and args.batch.replace('-','').isalnum(),'new batch name')
    prior=Counter()
    for path in BASE.glob('*/final.json'):
        sample=json.loads(path.read_bytes())
        if sample.get('series')=='public' and args.batch.startswith('public-'):
            prior.update({k:sample[k] for k in ('cpu','wall','calls')})
    check(prior['cpu']<232 and prior['wall']<530 and prior['calls']<400,'budget')
    folder=BASE/args.batch
    folder.mkdir(parents=True,exist_ok=False)
    meter=Meter()
    done=threading.Event()
    def guard():
        while not done.wait(.25):
            sample=meter.sample()
            if (sample['cpu']+prior['cpu']>=239 or sample['wall']+prior['wall']>=539
                    or size(BASE)>23*1024**2):
                put(folder/'stop.json',sample)
                os._exit(2)
    threading.Thread(target=guard,daemon=True).start()
    b=None
    verdict='failed'
    try:
        import zipfile
        manifest={}
        with zipfile.ZipFile(folder/'snapshot.zip','x',compression=zipfile.ZIP_DEFLATED) as z:
            for p in INPUTS:
                key=p.relative_to(ROOT).as_posix()
                manifest[key]=digest(p)
                z.write(p,key)
        put(folder/'sources.json',manifest)
        with tempfile.TemporaryDirectory(dir=ROOT/'target',prefix='b2d-') as temp:
            b=Batch(Path(temp),meter,folder,args.ccl,prior)
            try:
                exercise(b)
            finally:
                b.log.close()
                put(folder/'rows.json',b.table)
        check(all(digest(ROOT/k)==v for k,v in manifest.items()),'drift')
        verdict='complete'
    except BaseException:
        put(folder/'failure.json',dict(error=traceback.format_exc(),**meter.sample()))
        raise
    finally:
        done.set()
        report=dict(series='public' if args.batch.startswith('public-') else 'reproduction',
                    verdict=verdict,calls=b.calls if b else 0,**meter.sample())
        put(folder/'final.json',report)
        print(report,flush=True)


if __name__=='__main__':
    main()
