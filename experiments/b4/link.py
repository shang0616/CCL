"""Adversarial follow-up within the same B4 cap. No unverified first generation."""
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import threading
import traceback
import zipfile

from probe_b4 import (BASE, BOUND, HERE, ROOT, TABLE, T, INPUTS, Grant, Trial, Meter, parse, put,
                      digest, check, change)


def link(b):
    b.prepare()
    shutil.copyfile(BOUND,b.s0/BOUND.name)
    t = tuple(parse(T.read_bytes()))
    original = tuple(parse(TABLE.read_bytes()))
    revised = list(original)
    revised[:4],revised[8:12] = revised[8:12],revised[:4]
    for i in range(0,len(revised),4):
        if revised[i] in (0,4):
            j = i+(1 if revised[i]==0 else 3)
            revised[j] += 400
    correct = tuple(revised)
    check(correct[404:408]==(3,12,2,0),'fault site')
    defect = change(correct,406,1)

    def build(source,data):
        return Grant(source,data,65536,512,300)

    a = b.handoff('start-a',build(original,correct),t)
    z = b.handoff('start-z',build(original,defect),t)
    program = (4,1,0,4, 5,1,0,0, 0,4,0,0, 2,2,1,0, 6,2,0,0, 5,1,0,0)
    b.handoff('swap',build(correct,program),z,9)
    first = b.handoff('emit-a',build(correct,program),a)
    lost = b.handoff('emit-z',build(defect,program),z)
    task = Grant(program,(37,-1))
    check(b.paired('read-a',task,first)==(37,),'read')
    b.handoff('read-z',task,lost,9)
    check(b.direct('read-z',task,lost,False)==(),'isolated direct')
    alias = change(change(program,3,2),9,2)
    coincidental = b.handoff('mask',build(defect,alias),z)
    check(b.handoff('masked',Grant(alias,task.data),coincidental)==(37,),'mask')


def main(exe):
    meter = Meter()
    prior = dict(cpu=0,wall=0,calls=0)
    spent = [json.loads(p.read_bytes()) for p in BASE.glob('*/final.json')]
    if (BASE/'audit-meter.jsonl').is_file():
        spent.extend(map(json.loads,(BASE/'audit-meter.jsonl').read_bytes().splitlines()))
    for sample in spent:
        for key in prior:
            prior[key] += sample.get(key,0)
    check(prior['calls']<=97 and prior['cpu']<105 and prior['wall']<255,'remaining')
    folder = BASE/'link-01'
    folder.mkdir(parents=True,exist_ok=False)
    b = None
    done = threading.Event()
    def guard():
        while not done.wait(.1):
            t = meter.sample()
            if (t['cpu']>14 or t['wall']>43 or sum(p.stat().st_size for p in folder.iterdir())>1800000):
                put(folder/'stop.json',t)
                os._exit(2)
    threading.Thread(target=guard,daemon=True).start()
    verdict = 'failed'
    try:
        sources = INPUTS + [HERE/'link.py',HERE/'link.json',HERE/'review.py',HERE/'check_link.py']
        files = {p.relative_to(ROOT).as_posix():digest(p) for p in sources}
        put(folder/'sources.json',files)
        with zipfile.ZipFile(folder/'snapshot.zip','x',compression=zipfile.ZIP_DEFLATED) as z:
            for p in files:
                z.write(ROOT/p,p)
        with tempfile.TemporaryDirectory(dir=ROOT/'target',prefix='b4-link-') as temp:
            b = Trial(Path(temp),meter,folder,exe,prior)
            try:
                link(b)
            finally:
                b.log.close()
                put(folder/'rows.json',b.table)
        check(b.calls==11 and all(digest(ROOT/p)==v for p,v in files.items()),'inputs')
        verdict = 'complete'
    except BaseException:
        put(folder/'failure.json',dict(error=traceback.format_exc(),**meter.sample()))
        raise
    finally:
        done.set()
        result = dict(verdict=verdict,calls=b.calls if b else 0,**meter.sample())
        put(folder/'final.json',result)
        print(result)


if __name__=='__main__':
    main(Path(sys.argv[1]))
