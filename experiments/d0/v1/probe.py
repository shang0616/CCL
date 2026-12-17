"""Development only. Inspect traces before the scored batches."""
import gzip
import sys
import base64
from engine import ROOT, packed, digest
from public import scripts
from dialog import Session
sys.path.insert(0,str(ROOT/'experiments/e1/v1'))
from meter import Meter

if __name__=='__main__':
    path=ROOT/'docs/evidence/d0-v0.2/probe-01'
    path.mkdir()
    meter=Meter()
    (path/'sources.json').write_bytes(packed({p.name:p.read_text('utf8') for p in (ROOT/'experiments/d0/v1').glob('*.py')}))
    with gzip.open(path/'probe.jsonl.gz','xb') as stream:
        for i,v,env,turns in scripts():
            s=Session(env,meter.sample)
            ans=[]
            for user in turns:
                tr=s.ask(user)
                stream.write(packed(dict(i=i,v=v,env=env,trace=tr))+b'\n')
                a=tr['answer']
                ans.append(tr.get('ir',{}).get('intent','?')+'/'+a['status']+'/'+str(a['value']))
                if a['status']=='fault' and i!=23:
                    print(i,user,a['body'],base64.b64decode(tr['ccl'][-1]['stdout64'])[:300] if tr['ccl'] else '')
            if v=='甲' or ans!=original: print(i,v,*ans)
            if v=='甲': original=ans
    (path/'meter.json').write_bytes(packed(meter.sample()))
