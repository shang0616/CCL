"""B2 public comparison and bounded rebuild. Windows x64. No old test group is run."""
import argparse
from base64 import b64encode
import gzip
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import traceback

import reference as ref

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
EX=ROOT/'examples/b2'
BASE=ROOT/'docs/evidence/b2'
sys.path.insert(0,str(ROOT/'experiments/e1/v1'))
from meter import Meter

SOURCES=[*(EX/n for n in ('seed.cclng','machine.cclng','pull.ma','stream.ma','assembler.ma')),
         *(HERE/n for n in ('run.py','reference.py','runner.c','contract.json')),
         ROOT/'experiments/e1/v1/meter.py',ROOT/'experiments/b1/other.c',ROOT/'examples/b1/seed.cclng']


def check(ok,*msg):
    if not ok:
        raise ValueError(msg)


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def put(p,obj):
    p.write_bytes((json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode())


def encode(a):
    return ''.join(f'{v}\n' for v in a).encode()


def parse(b):
    return list(map(int,b.split()))


def size(d):
    return sum(f.stat().st_size for f in d.rglob('*') if f.is_file())


class Product(bytes):
    """Native bytes for C, independent S0 output words for the CCL path."""
    def __new__(cls,raw,words):
        obj=super().__new__(cls,raw)
        obj.s0=words
        return obj


class Public:
    def __init__(self,tmp,meter,folder,exe,prior):
        self.meter=meter
        self.prior=prior
        self.calls=0
        self.log=gzip.open(folder/'raw.jsonl.gz','wt',encoding='utf-8')
        self.table=[]
        self.s0=tmp/'s0'
        self.native=tmp/'native'
        self.boot=tmp/'boot'
        for d in (self.s0,self.native,self.boot):
            d.mkdir()
        self.folder=folder
        self.exe=exe.resolve(strict=True)
        self.gcc=Path(shutil.which('gcc')).resolve(strict=True)
        for d,src,dest in [(self.boot,EX/'seed.cclng','seed.cclng'),
                           (self.s0,EX/'machine.cclng','machine.cclng'),
                           (self.s0,ROOT/'examples/b1/seed.cclng','b1.cclng')]:
            shutil.copyfile(src,d/dest)
        self.seq=0
        self.guest=self.native/'guest.exe'
        self.b1=self.native/'b1.exe'

    def call(self,name,role,wd,args,input_files,stdin=b''):
        check(self.meter.sample()['cpu']+self.prior['cpu']<232,'cpu remaining')
        if role.startswith('s0'):
            check(self.calls+self.prior['calls']<400,'CCL budget')
            self.calls+=1
        self.seq+=1
        transfer=time.perf_counter_ns()
        for p,data in input_files.items():
            (wd/p).write_bytes(data)
        start=time.perf_counter_ns()
        try:
            env={'SystemRoot':os.environ['SystemRoot'],'PATH':''} if role.startswith('native') else None
            result=subprocess.run(args,cwd=wd,input=stdin,capture_output=True,timeout=60,env=env)
            code,out,err=result.returncode,result.stdout,result.stderr
        except subprocess.TimeoutExpired as exc:
            code,out,err='timeout',exc.stdout or b'',exc.stderr or b''
        ns=time.perf_counter_ns()-start
        row=dict(seq=self.seq,name=name,role=role,code=code,cwd=wd.name,args=list(map(str,args)),
                 wall_ns=ns,write_ns=start-transfer,meter=self.meter.sample(),
                 raw={k:b64encode(b).decode() for k,b in
                      dict(**input_files,stdin=stdin,stdout=out,stderr=err).items()})
        self.log.write(json.dumps(row,separators=(',',':'))+'\n')
        self.log.flush()
        check(code==0,name,role,code,err[:480],out[-420:])
        return out,err

    def prepare(self):
        version=self.call('gcc','version',self.native,[self.gcc,'--version'],{})[0]
        for source,path in [(HERE/'runner.c',self.guest),(ROOT/'experiments/b1/other.c',self.b1)]:
            self.call(path.stem,'compile',self.native,
                      [self.gcc,'-std=c99','-O2','-Wall','-Wextra','-Werror',source,'-o',path],{})
        put(self.folder/'identity.json',dict(platform=platform.platform(),python=sys.version,
            version=version.decode().splitlines()[0],executables={f.name:digest(f) for f in
            [self.exe,self.gcc,self.guest,self.b1]}))

    def ccl(self,name,src,data):
        initial=src=='seed'
        wd=self.boot if initial else self.s0
        args=[self.exe,'run',src+'.cclng','--no-project','--input','request.txt','--json',
              '--steps','24000000']
        report=json.loads(self.call(name,'s0-'+src,wd,args,{'request.txt':encode(data)})[0])
        stats=report['stats']
        check(report['fault'] is None and stats['live_bytes']==stats['live_buffers']==0,name,'outer')
        return list(map(int,report['output'])),stats['steps']

    def seed(self,key):
        raw=(EX/(key+'.ma')).read_bytes()
        source=parse(raw)
        expected=ref.translate(source)
        check(expected and len(source)<=600,key,'authoring')
        words,steps=self.ccl('seed-'+key,'seed',source)
        check(words==expected,key,'initial seed')
        self.table.append(dict(name='seed-'+key,s0_steps=steps,words=len(words)))
        return encode(words)

    def gen(self,name,code,data,mode=6,cap=512,fuel=65536,want=0):
        body=code.s0 if isinstance(code,Product) else parse(code)
        source=parse(data)
        prediction,freq=ref.simulate(mode,fuel,cap,body,source)
        obs,steps=self.ccl(name,'machine',[mode,fuel,cap,len(body),*body,*source])
        out,err=self.call(name,'native-generator',self.native,
                          [self.guest,str(mode),str(fuel),str(cap),'image','source'],
                          {'image':code,'source':data})
        meta=parse(err)
        other=meta[:4]+parse(out)
        check(len(meta)==9 and meta[4]>0 and all(t>=0 for t in meta[5:]),name,'timing')
        check(obs==other==prediction,name,'cross',obs[:10],other[:10],prediction[:10])
        check(obs[0]==want and (not want or not out),name,'status',obs[:6],want)
        self.table.append(dict(name=name,mode=mode,status=obs[0],ticks=obs[1],staged=obs[2],
                               starts=obs[3],words=len(obs)-4,s0_steps=steps,freq=freq,
                               qpc=meta[4:],sha256=sha256(out).hexdigest()))
        return Product(out,obs[4:])

    def consume(self,name,code,ix,data,incorrect=False):
        body=code.s0 if isinstance(code,Product) else parse(code)
        frame=[3,8192,len(body),*body,*data]
        trace,steps=self.ccl(name,'b1',frame)
        native=parse(self.call(name,'native-consumer',self.native,[self.b1],{},encode([3,8192,len(body),*parse(code),*data]))[0])
        check(trace==native and len(trace)==4+trace[-1],name,'consumer')
        check((trace[-4:]!=ref.evaluate(ix,data))==incorrect,name,'arithmetic',trace[-4:])
        self.table.append(dict(name=name,result=trace[-4:],s0_steps=steps,detected_wrong=incorrect))


def run(b):
    b.prepare()
    pull=b.seed('pull')
    stream=b.seed('stream')
    for name,ix,data in ref.pairs():
        results=[]
        for mode,image in [(5,pull),(6,stream)]:
            k=f'sum-{name}-{mode}'
            product=b.gen(k,image,encode(ix),mode)
            check(parse(product)==ref.generate(ix),name,'body')
            b.consume('use-'+k,product,ix,data)
            results.append(product)
        check(results[0]==results[1],name,'byte identity')
    print('B2a pairs',b.calls,b.meter.sample(),flush=True)
    for m,image in [(5,pull),(6,stream)]:
        b.gen('limit-'+str(m),image,encode([0]*43),m,want=7)
        b.gen('cap-'+str(m),image,encode([1]),m,cap=15,want=6)
        b.gen('exact-'+str(m),image,encode([1]),m,cap=16)
        need=b.table[-1]['ticks']
        b.gen('fuel-'+str(m),image,encode([1]),m,fuel=need-1,want=5)
        b.gen('fuel-exact-'+str(m),image,encode([1]),m,fuel=need)
    ret=[4,1,0,0]
    prefix=[0,2,123,0,5,2,0,0]
    for key,suffix,want in [('read',[1,1,2,0]+ret,3),
                            ('overflow',[0,2,2147483647,0,2,1,2,2]+ret,4),
                            ('reject',[4,2,0,0],7),
                            ('dirty',ret+[5,2,0,1]+ret,2)]:
        b.gen('abort-'+key,encode(prefix+suffix),b'',want=want)
    b.gen('no-effect-r5',stream,b'',5,want=2)
    b.gen('invalid-domain',stream,encode([2**31]),want=1)
    b.gen('no-budget',stream,b'',fuel=0,want=5)
    b.gen('no-space',stream,b'',cap=0,want=6)
    good=b.gen('retry-clean',stream,encode([0]))
    check(parse(good)==ref.generate([0]),'recovery')
    wrong=parse(good)
    wrong[2]=1
    b.consume('wrong-constant',encode(wrong),[0],[8,4],True)
    print('B2a qualified',b.calls,b.meter.sample(),flush=True)
    put(b.folder/'a.json',b.table)
    assembler=b.seed('assembler')
    src=(EX/'assembler.ma').read_bytes()
    g1=b.gen('g1',assembler,src)
    g2=b.gen('g2',g1,src)
    check(parse(assembler)==parse(g1) and g1==g2,'generation mismatch')
    (b.folder/'g2.txt').write_bytes(g2)
    renamed=b.gen('rename',g2,encode(ref.renamed(parse(src))))
    check(renamed==g2,'symbol and layout invariance')
    print('B2b rebuild',b.calls,b.meter.sample(),flush=True)
    for mode,name,initial in [(5,'pull',pull),(6,'stream',stream)]:
        rebuilt=b.gen('rebuild-'+name,g2,(EX/(name+'.ma')).read_bytes())
        check(parse(rebuilt)==parse(initial),name,'not equivalent')
        ix=[1,0,1,2]
        final=b.gen('third-'+name,rebuilt,encode(ix),mode)
        check(parse(final)==ref.generate(ix),'downstream transfer')
        b.consume('use-third-'+name,final,ix,[7,-3,12])
    # An input change requiring a different operand and result.
    for val in [-37,92]:
        source=[1,3,val,0,5,3,0,0]
        out=b.gen('constant-'+str(val),g2,encode(source))
        check(parse(out)==[0,3,val,0,4,3,0,0],'source sensitive')
        trace,steps=b.ccl('literal-'+str(val),'b1',[3,8,8,*parse(out)])
        check(trace==[0,1,0,val,1,2],val,'literal')
        b.table.append(dict(name='literal-'+str(val),result=trace[-4:],s0_steps=steps))
    for name,source in ref.bad_sources():
        check(ref.translate(source) is None,name,'bad label')
        want={'short':3,'too-large':6}.get(name,7)
        b.gen('bad-'+name,g2,encode(source),want=want)
    # Counterexample to inferring correctness from two equal generations.
    mutant=parse(src)
    check(mutant[-4:]==[5,2,0,0],'mutation position')
    mutant[-3]=1
    bad=b.gen('negative-build',g2,encode(mutant))
    fixed=b.gen('negative-rebuild',bad,encode(mutant))
    check(bad==fixed and bad!=g2,'bad fixed point')
    challenge=encode([5,0,0,0,4,1,0,77,5,0,0,0])
    b.gen('negative-clean',g2,challenge,want=7)
    leak=b.gen('negative-wrong',bad,challenge)
    check(parse(leak)==[4,0,0,0],'false success not reproduced')
    check(b.gen('restore',g2,src)==g2,'protected image')
    put(b.folder/'all.json',b.table)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('batch')
    parser.add_argument('--ccl',type=Path,required=True)
    args=parser.parse_args()
    check(args.batch.isascii() and args.batch.replace('-','').isalnum(),'batch')
    prior=Counter()
    for p in BASE.glob('*/final.json'):
        prev=json.loads(p.read_bytes())
        if prev.get('series')=='development':
            prior.update({k:prev[k] for k in ('cpu','wall','calls')})
    check(prior['cpu']<232 and prior['wall']<530 and prior['calls']<400,'development budget')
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
    status='failed'
    b=None
    try:
        manifest={}
        for p in SOURCES:
            rel=p.relative_to(ROOT)
            dest=folder/'snapshot'/(rel.as_posix().replace('/','_')+'.txt')
            dest.parent.mkdir(exist_ok=True)
            shutil.copyfile(p,dest)
            manifest[rel.as_posix()]=digest(dest)
        put(folder/'sources.json',manifest)
        with tempfile.TemporaryDirectory(dir=ROOT/'target',prefix='b2-') as temp:
            b=Public(Path(temp),meter,folder,args.ccl,prior)
            try:
                run(b)
            finally:
                b.log.close()
        check(all(digest(ROOT/p)==h for p,h in manifest.items()),'source changed')
        status='public-complete'
    except BaseException:
        put(folder/'failure.json',dict(reason=traceback.format_exc(),**meter.sample()))
        raise
    finally:
        done.set()
        result=dict(series='development' if args.batch.startswith('public-') else 'reproduction',
                    verdict=status,calls=b.calls if b else 0,**meter.sample())
        put(folder/'final.json',result)
        print(result,flush=True)


if __name__=='__main__':
    from collections import Counter
    main()
