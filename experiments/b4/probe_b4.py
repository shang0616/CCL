"""One local MA8 translation-validation trial. No second image read."""
import argparse
from collections import Counter
from dataclasses import replace
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import threading
import traceback
import zipfile

from cases import (Grant, END, REVERSE, TWICE, COUNT, EMIT, FAULTS, LOW,
                   change, other_table, maximum, permitted, invalid_pairs, framing)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT/'docs/evidence/b4'
T = ROOT/'docs/evidence/b2d/public-01/table.words'
BOUND = ROOT/'examples/b4/verify_run.cclng'
TABLE = ROOT/'examples/b2d/table.ma'
sys.path.insert(0,str(ROOT/'experiments/b2d'))
import probe
from probe import check, put, digest, parse, encode, Meter

INPUTS = [T, BOUND, TABLE, ROOT/'examples/b2d/machine.cclng', ROOT/'examples/b2/machine.cclng',
          ROOT/'examples/b1/seed.cclng', ROOT/'experiments/b2/run.py',
          ROOT/'experiments/b2/reference.py', ROOT/'experiments/e1/v1/meter.py',
          *(ROOT/'experiments/b2d'/p for p in ('probe.py','runner.c','oracle.py')),
          *(HERE/p for p in ('cases.py','contract.json','probe_b4.py'))]


def receive(active, issued, packet, image, receipt):
    if not permitted(active,issued,packet,image):
        return None
    if (len(receipt)<4 or receipt[0] or receipt[3] or not 1<=receipt[1]<=issued.fuel
            or not 0<=receipt[2]<=issued.cap or len(receipt)!=4+receipt[2]):
        return None
    return tuple(receipt[4:])


class Trial(probe.Batch):
    def call(self,name,role,*args,**kwargs):
        if role.startswith('s0'):
            check(self.calls+self.prior['calls']<108,'B4 budget')
        return super().call(name,role,*args,**kwargs)

    def raw(self,key,packet,producer=False):
        check(key not in self.table,key)
        prog = 'machine.cclng' if producer else BOUND.name
        role = 's0-producer' if producer else 's0-checked'
        wire = encode(packet)
        args = [self.exe,'run',prog,'--no-project','--input','request.txt','--json','--steps','24000000']
        report = json.loads(self.call(key,role,self.s0,args,{'request.txt':wire})[0])
        stats = report['stats']
        check(report['fault'] is None and not stats['live_bytes'] and not stats['live_buffers'],key,'S0')
        out = list(map(int,report['output']))
        check(len(out)>=4 and len(out)-4==(0 if out[0] else out[2]),key,'payload')
        self.table[key] = dict(state=out[:4],committed=len(out)-4,s0_steps=stats['steps'],
                               peak_bytes=stats['peak_bytes'],wire_bytes=len(wire))
        if key=='check/pair':
            self.receipt = tuple(out)
        return out

    def generate(self,name,assembler,source):
        out = self.raw('make/'+name,(8,65536,512,len(assembler),300)+assembler+source,True)
        check(out[0]==0 and out[2]>0 and out[3]==0,name,'producer')
        return tuple(out[4:])

    def handoff(self,name,g,image,status=0):
        packet = g.frame(image)
        check(permitted(g,g,packet,image),name,'denied')
        out = self.raw('check/'+name,packet)
        body = receive(g,g,packet,image,out)
        check(out[0]==status and (body is None)==bool(status),name,out[:5])
        if status in (1,2,9):
            check(out==[status,0,0,0],name,'preflight')
        return body

    def direct(self,name,g,image,compare=True):
        key = 'direct/'+name
        _, body = self.execute(key,encode(image),list(g.data),8,g.slots,g.fuel,g.cap)
        if compare:
            a,b = self.table[key],self.table['check/'+name]
            check(a['state']==b['state'] and a['committed']==b['committed'],key)
        return tuple(body.s0)

    def paired(self,name,g,image,status=0):
        body = self.handoff(name,g,image,status)
        check(self.direct(name,g,image)==(body or ()),name,'delivery mismatch')
        return body

    def run(self):
        check(digest(T)=='275f200d7e81d811203992cb26c3558c21965a6213518d89d60f18ab18840b4b','T identity')
        self.prepare()
        shutil.copyfile(BOUND,self.s0/BOUND.name)
        check(digest(self.s0/BOUND.name)==digest(BOUND),'staging')
        t = tuple(parse(T.read_bytes()))
        check(t[332:336]==(2,12,12,2),'mutation site')
        faulty = change(t,335,1)
        image = self.generate('reverse',t,REVERSE)
        pair = Grant(REVERSE,(7,11))
        check(self.paired('pair',pair,image)==(11,7),'hand example')
        other = self.generate('bug',faulty,REVERSE)
        self.handoff('bug-pair',pair,other,9)
        check(self.generate('again',t,REVERSE)==image and
              self.generate('bug-again',faulty,REVERSE)==other and image!=other,'repetition')
        check(self.direct('bug-pair',pair,other,False)==(11,),'bad branch')
        for name,data,fuel in [('empty',(),64),('one',(7,),64),('changed',(7,-8),64),('tight',(7,),7)]:
            g = Grant(REVERSE,data,fuel)
            self.paired(name,g,image,5 if name=='tight' else 0)
            self.handoff('bug-'+name,g,other,9)
            self.direct('bug-'+name,g,other,False)

        # The next image is taken exclusively from the previous S0 output.
        src = other_table(parse(TABLE.read_bytes()))
        t2 = self.generate('table2',t,src)
        build = Grant(src,TWICE,65536,512,300)
        child = self.handoff('table2',build,t2)
        check(t2!=t,'distinct assembler')
        app = Grant(TWICE,(12,-5),slots=1)
        for name,g,want in [('child',app,24),('first',replace(app,data=(8,-5)),16),
                            ('unused',replace(app,data=(12,9)),24),
                            ('alias',replace(app,source=change(TWICE,3,LOW)),24)]:
            check(self.paired(name,g,child)==(want,),name)
        check(self.direct('table2',build,t2)==child,'chain')
        data = tuple((i*7)%19-9 for i in range(599))+(LOW,)
        hi = Grant(maximum(),data,65536,512,300)
        limit = self.generate('maximum',t,hi.source)
        check(len(hi.frame(limit))==1720 and self.paired('maximum',hi,limit)==(LOW,),'maximum')

        count = self.generate('count',t,COUNT)
        alt = replace(pair,source=COUNT)
        check(self.paired('count',alt,count)==(2,),'other pair')
        packet = pair.frame(image)
        receipt = self.receipt
        denied = {}
        for k,v in dict(generation=2,enabled=False,source=COUNT,data=(7,-8),fuel=63,cap=3,slots=1).items():
            active = replace(pair,**{k:v})
            denied[k] = receive(active,pair,packet,image,receipt) is None
        denied['pair'] = not permitted(pair,pair,alt.frame(count),count)
        denied['image'] = receive(pair,pair,packet,other,receipt) is None
        denied['truncated'] = receive(pair,pair,packet,image,receipt[:-1]) is None
        put(self.folder/'policy.json',denied)
        check(all(denied.values()),'stale grant')
        for k,s,i,code in invalid_pairs(image,child):
            self.handoff('invalid/'+k,Grant(s),i,code)
        for k,request in framing(packet):
            check(self.raw('frame/'+k,request)==[1,0,0,0],k)
        shifted = change(change(packet,2,packet[2]-4),3,packet[3]+4)
        check(self.raw('frame/shifted',shifted)==[9,0,0,0],'displaced')
        for k,tail in FAULTS.items():
            g = Grant(EMIT+tail+END,(41,),cap=1)
            status = dict(negative=3,past=3,scratch=8,overflow=4,output=6,**{'return':7})[k]
            self.paired(k,g,self.generate(k,t,g.source),status)
            check(self.table['check/'+k]['state'][2]==1,k,'staging')
        check(self.paired('restore',pair,image)==(11,7),'recovery')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('batch')
    parser.add_argument('--ccl',type=Path,required=True)
    args = parser.parse_args()
    check(args.batch.isascii() and args.batch.replace('-','').isalnum(),'directory')
    prior = Counter()
    BASE.mkdir(parents=True,exist_ok=True)
    for d in BASE.glob('public-*'):
        j = json.loads((d/'final.json').read_bytes())
        prior.update({k:j[k] for k in ('cpu','wall','calls')})
    check(prior['cpu']<115 and prior['wall']<285 and prior['calls']+94<=108,'budget')
    folder = BASE/args.batch
    folder.mkdir(exist_ok=False)
    meter = Meter()
    done = threading.Event()
    b = None
    verdict = 'failed'
    def guard():
        while not done.wait(.25):
            sample = meter.sample()
            if (sample['cpu']+prior['cpu']>=118 or sample['wall']+prior['wall']>=298
                    or probe.size(BASE)>11*1024**2):
                put(folder/'stop.json',sample)
                os._exit(2)
    threading.Thread(target=guard,daemon=True).start()
    try:
        manifest = {p.relative_to(ROOT).as_posix():digest(p) for p in INPUTS}
        put(folder/'sources.json',manifest)
        with zipfile.ZipFile(folder/'snapshot.zip','x',compression=zipfile.ZIP_DEFLATED) as z:
            for path in manifest:
                z.write(ROOT/path,path)
        with tempfile.TemporaryDirectory(dir=ROOT/'target',prefix='b4-') as temp:
            b = Trial(Path(temp),meter,folder,args.ccl,prior)
            try:
                b.run()
            finally:
                b.log.close()
                put(folder/'rows.json',b.table)
        check(all(digest(ROOT/k)==h for k,h in manifest.items()),'source drift')
        verdict = 'complete'
    except BaseException:
        put(folder/'failure.json',dict(error=traceback.format_exc(),**meter.sample()))
        raise
    finally:
        done.set()
        result = dict(verdict=verdict,calls=b.calls if b else 0,**meter.sample())
        put(folder/'final.json',result)
        print(result,flush=True)


if __name__ == '__main__':
    main()
