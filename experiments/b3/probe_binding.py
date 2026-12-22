"""Public B3. Run in a new directory only. The agent is never given the labels."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import threading
import time
import traceback
import zipfile

from cases import cases
from precheck import BASE, OLD, ROOT, HERE, Meter, digest, put, parse, check
import probe
from probe import encode, oracle

VM = OLD / 'vm.words'
BOUND = ROOT / 'examples/b3/bound.cclng'
LAYOUT = ('fixed', 'pooled', 'shared')
INPUTS = [BOUND, VM, BASE/'precheck.json', OLD/'identity.json', OLD/'rows.json',
          OLD/'table.words', ROOT/'examples/b2d/table.ma',
          ROOT/'examples/b2d/machine.cclng', ROOT/'examples/b1/seed.cclng',
          ROOT/'examples/b2/machine.cclng', ROOT/'experiments/b2/run.py',
          ROOT/'experiments/b2/reference.py', ROOT/'experiments/e1/v1/meter.py',
          *(ROOT/'experiments/b2d'/p for p in ('probe.py','runner.c','oracle.py')),
          *(HERE/p for p in ('cases.py','contract.json','precheck.py','probe_binding.py'))]


def pack(c, vm, layout):
    app = [len(c.code), c.app, c.cap, c.slots, *c.code, *c.data]
    prefix = [layout,c.outer,c.cap,len(vm),32+c.slots,*vm,len(vm),c.middle,c.cap,16+c.slots]
    return prefix + ([] if layout == 2 else vm) + app


def authorize(c, vm, request):
    """Independent of compiler output. Exact role, scope, and ordered bindings."""
    mode = request[0]
    if mode not in range(3) or len(request)>1117 or (mode!=1 and len(request)>957):
        return False
    if not (0<=c.slots<=268 and 0<=c.cap<=512 and len(c.data)<=600
            and all(0<=x<=65536 for x in (c.outer,c.middle,c.app))
            and oracle.legal(list(c.code),8) and all(x in oracle.I32 for x in request)):
        return False
    return (request[:5]==[mode,c.outer,c.cap,352,c.slots+32] and request[5:357]==vm
            and request[357:361]==[352,c.middle,c.cap,c.slots+16]
            and (mode==2 or request[361:713]==vm)
            and request[361 if mode==2 else 713:]==[len(c.code),c.app,c.cap,c.slots,*c.code,*c.data])


def current(ticket, active):
    # Isolated simulated delivery only. Compare generation even for identical bytes.
    return ticket == active


def check_scope(vm):
    c = next(c for c in cases() if c.key=='first')
    other = list(cases())[0]
    base = pack(c,vm,0)
    rejected = {}
    for key,i in [('outer',7), ('middle',363), ('cap',359), ('code',717), ('data',-1)]:
        bad = base[:]
        bad[i] += 1
        rejected[key] = not authorize(c,vm,bad)
    rejected['new-request'] = not authorize(other,vm,base)
    check(authorize(c,vm,base) and all(rejected.values()),'role admission')
    return rejected


class Trial(probe.Batch):
    def call(self,name,role,*args,**kwargs):
        if role.startswith('s0'):
            check(self.calls+self.prior['calls']<120,'call limit')
        return super().call(name,role,*args,**kwargs)

    def nested(self,c,vm,layout,reference):
        name = c.key+'/'+LAYOUT[layout]
        start = time.perf_counter_ns()
        req = pack(c,vm,layout)
        built = time.perf_counter_ns()
        admitted = authorize(c,vm,req)
        checked = time.perf_counter_ns()
        row = dict(physical=len(req)-5,logical=len(c.code)+len(c.data)+712,
                   admitted=admitted,pack_ns=built-start,check_ns=checked-built)
        self.table[name] = row
        if not admitted:
            check(len(req) > (1117 if layout==1 else 957),name,'unexpected denial')
            return
        raw = encode(req)
        ticket = (c.key, raw)
        row.update(encode_ns=time.perf_counter_ns()-checked,wire_bytes=len(raw))
        args = [self.exe,'run','bound.cclng','--no-project','--input','request.txt',
                '--json','--steps','24000000']
        result = json.loads(self.call(name,'s0-bound',self.s0,args,{'request.txt':raw})[0])
        stats = result['stats']
        check(result['fault'] is None and not stats['live_buffers'] and not stats['live_bytes'],name,'S0')
        out = list(map(int,result['output']))
        row.update(state=out[:4],diagnostic=out[4:10],payload=out[10:],
                   s0_steps=stats['steps'],peak_bytes=stats['peak_bytes'])
        check(out[:4]+out[10:]==reference and len(out)>=10,name,'expanded disagreement',out[:11],reference[:5])
        check(current(ticket,(c.key,encode(pack(c,vm,layout)))),name,'ticket')
        status,_,staged,value,outer,mid,app,tm,ta,payload = out[:10]
        direct,inner = [self.table[c.key+'/'+p]['state'] for p in ('direct','single')]
        if c.outer==1:
            check(out==[5,1,0,0,1,-1,-1,-1,-1,0],name,out)
            cause = 'outer.fuel'
        elif c.middle==1:
            check(out[2:]==[0,5,81,1,-1,1,-1,0],name,out)
            cause = 'middle.fuel'
        else:
            check(ta==direct[1] and tm==inner[1] and app==c.site and staged==direct[2]
                  and payload==direct[3] and out[10:]==list(c.result),name,'accounting',out)
            # Resolve from actual execution locations, not expected status or return number.
            resolved = {(60,60):(0,'ok'),(85,79):(3,'input'),(43,43):(4,'overflow'),
                        (85,81):(5,'fuel'),(85,83):(6,'capacity'),(85,85):(7,'refusal'),
                        (85,87):(8,'scratch')}.get((outer,mid))
            check(resolved and resolved[0]==c.status,name,'unknown site',out)
            cause = 'application.'+resolved[1]
        row['cause'] = cause
        check((status==0 and len(out)==10+staged) or (status!=0 and len(out)==10),name,'partial commit')
        if c.key in ('first','restore') and layout==2:
            return ticket, out

    def run(self):
        self.prepare()
        shutil.copyfile(BOUND,self.s0/'bound.cclng')
        vm = parse(VM.read_bytes())
        check(digest(VM)=='a058564b3b9a97eb6f60839f1650f7a60772fc7099c4ad84fb0042122d5f0e32'
              and digest(self.exe)==json.loads((OLD/'identity.json').read_bytes())['executables']['ccl.exe'],
              'identity')
        rejected = check_scope(vm)
        events = []
        for c in cases():
            name = c.key
            code = list(c.code)
            frame = [len(code),c.app,c.cap,c.slots,*code,*c.data]
            st, body = self.execute(name+'/direct',encode(code),list(c.data),8,c.slots,c.app,c.cap)
            check(st==c.status and parse(body)==list(c.result),name,'hand prediction')
            self.execute(name+'/single',VM.read_bytes(),frame,8,16+c.slots,c.middle,c.cap)
            expanded = [352,c.middle,c.cap,16+c.slots,*vm,*frame]
            expected = oracle.replay(vm,expanded,8,c.outer,c.cap,32+c.slots)[0]
            for layout in range(3):
                event = self.nested(c,vm,layout,expected)
                if event:
                    events.append(event)
        (early,x),(late,y) = events
        check(early[1]==late[1] and x==y and not current(early,late),'same bytes, stale ticket')
        put(self.folder/'controls.json',dict(rejected=rejected,restored=True,
            delivery='simulated',identical_bytes=True,stale_accepted=current(early,late)))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('batch')
    parser.add_argument('--ccl',type=Path,required=True)
    args = parser.parse_args()
    check(args.batch.isascii() and args.batch.replace('-','').isalnum(),'directory')
    pre = json.loads((BASE/'precheck.json').read_bytes())
    check(pre['proceed'] and all(digest(ROOT/p)==h for p,h in pre['inputs'].items()),'precheck')
    prior = Counter()
    for p in [BASE/'precheck.json',*BASE.glob('public-*/final.json')]:
        j = json.loads(p.read_bytes())
        prior.update({k:j[k] for k in ('cpu','wall','calls')})
    check(prior['cpu']<115 and prior['wall']<285 and prior['calls']<120,'budget')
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
        with tempfile.TemporaryDirectory(dir=ROOT/'target',prefix='b3-') as temp:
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
