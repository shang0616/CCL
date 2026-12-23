"""Post-run counterexample. No new CCL calls or real publication.

Use two genuine equal-shape results, an identical retry, a changed permission
and a duplicate completion. Challenge the detached B4 shape check. An optional
trusted dispatcher keeps the original association until consumption; incoming
bytes never select the ticket. Reject stale and duplicate attempts. No claim
against a lying dispatcher or pre-capture corruption. Stop on disagreement.
"""
from base64 import b64decode
import gzip
import json
from dataclasses import replace
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from probe_b4 import BASE, Grant, receive, check, Meter, put


class Pending:
    """Serial host model. A ticket stays with the local call, outside guest data."""
    def __init__(self,active,image):
        self.grant = active
        self.image = image
        self.packet = active.frame(image)
        self.ticket = object()

    def take(self,active,completed):
        origin,out = completed
        if origin is not self.ticket or origin is None:
            return None
        self.ticket = None
        return receive(active,self.grant,self.packet,self.image,out)


def challenge():
    pairs = {}
    with gzip.open(BASE/'public-02/raw.jsonl.gz') as log:
        for line in log:
            row = json.loads(line)
            if row['name'] in ('check/pair','check/changed','check/restore'):
                raw = row['raw']
                packet = tuple(map(int,b64decode(raw['request.txt']).split()))
                out = tuple(map(int,json.loads(b64decode(raw['stdout']))['output']))
                pairs[row['name']] = packet,out
    packet,x = pairs['check/pair']
    other,y = pairs['check/changed']
    same,z = pairs['check/restore']
    check(packet==same and x==z and packet[:-1]==other[:-1] and packet!=other
          and x[:4]==y[:4] and x!=y,'controls')
    start = 8+packet[2]
    end = start+packet[3]
    img = packet[start:end]
    g = Grant(packet[8:start],packet[end:],*packet[5:8])
    a,b,retry = Pending(g,img),Pending(replace(g,data=other[end:]),img),Pending(g,img)
    # Capture is simulated from the original per-call request and response.
    check([a.packet,b.packet,retry.packet]==[packet,other,same],'identity')
    first,second,last = (a.ticket,x),(b.ticket,y),(retry.ticket,z)
    detached = receive(g,g,packet,img,y)
    check(detached==(-8,7) and tuple(x[4:])==(11,7),'detached counterexample')
    outcomes = dict(other_call=a.take(g,second),same_bytes=retry.take(g,first),
                    original=a.take(g,first),duplicate=a.take(g,first),
                    revoked=b.take(replace(b.grant,enabled=False),second),
                    after_regrant=b.take(b.grant,second),retry=retry.take(g,last))
    check({k:v for k,v in outcomes.items() if v is not None}==
          {'original':(11,7),'retry':(11,7)},'scope',outcomes)
    return dict(kind='saved-receipts-only',calls=0,header=x[:4],expected=x[4:],
                detached=detached,host_model=outcomes,trusted_capture_required=True)


if __name__=='__main__':
    path = BASE/'association.json'
    if sys.argv[1:]==['--record'] and not path.exists():
        meter = Meter()
        try:
            report = challenge()
            put(path,report)
        finally:
            with (BASE/'audit-meter.jsonl').open('a',encoding='utf8') as f:
                print(json.dumps(meter.sample()),file=f)
    elif len(sys.argv)==1:
        report = challenge()
        check(json.loads(json.dumps(report))==json.loads(path.read_bytes()),'drift')
    else:
        raise SystemExit('read-only after first recording')
    print(report)
