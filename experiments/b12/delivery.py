"""Offline delivery checks. Nothing is published or executed; names alone never qualify a pair."""
from dataclasses import dataclass
from hashlib import sha256
import json
from struct import unpack_from

from protocol import CASES,HERE,need,verify,packet,unpack
from experiments.b10.review import inspect


@dataclass(frozen=True)
class Ticket:
    # IDs are local to a single archived run, assigned by the external recorder.
    seq: int
    request: str
    outputs: tuple


def digest(blob):
    return sha256(blob).hexdigest()


def projection(pair):
    """Resolve only the requested label. Do not look inside either adjacent cell or leaf."""
    a,b=pair
    slot,target,_=inspect(b)
    start,count=unpack_from('<II',a,8)
    labels={}
    for i in range(count):
        field,pos=unpack_from('<8sI',a,start+i*18)
        if field[:4]==bytes(4):
            off=start+18*count+int.from_bytes(field[4:],'little')
            field=a[off:a.index(b'\0',off)]
        labels[field.rstrip(b'\0').decode('ascii')]=pos
    return slot,target,labels[target]


def view(change,ticket,other):
    revoked=frozenset()
    if change=='drop-def':
        revoked=revoked|{(ticket.seq,0)}
    elif change=='drop-ref':
        revoked=revoked|{(ticket.seq,1)}
    elif change=='drop-else':
        revoked=revoked|{(other.seq,1)}
    elif change=='restore':
        checkpoint=revoked
        revoked=revoked|{(ticket.seq,1)}
        need((ticket.seq,1) in revoked,'withdraw first')
        revoked=checkpoint
    return revoked


def status(complete,ticket,ids,objects,revoked):
    if not complete:
        return 'content'
    if None in ids:
        return 'unknown'
    if ids!=(ticket.seq,ticket.seq):
        return 'other-call'
    if any((ticket.seq,i) in revoked for i in range(2)):
        return 'withdrawn'
    if tuple(map(digest,objects))!=ticket.outputs:
        return 'different-bytes'
    return 'eligible'


def examine(trial,receipts,tickets):
    label,required,d,r,change,local,whole,decision=trial
    ticket=tickets[required]
    decl=CASES['requests'][required]
    expected=unpack(receipts[required+'/joint'][2])
    a=unpack(receipts[d+'/joint'][2])[0]
    b=unpack(receipts[r+'/joint'][2])[1]
    ids=(tickets[d].seq,tickets[r].seq)
    if change=='segmented':
        left,right=(receipts[required+'/'+k] for k in ('define','refer'))
        a,b=bytes(left[2]),bytes(right[2])
        ids=(left[0],right[0])
    elif change=='unrecorded':
        ids=(None,None)
    elif change=='changed-order':
        p=int.from_bytes(a[8:12],'little')
        a=a[:p]+a[p+18:p+36]+a[p:p+18]+a[p+36:]
    def acceptable(x,y):
        try:
            verify(decl,x,y)
        except ValueError:
            return False
        return True
    members=[acceptable(a,expected[1]),acceptable(expected[0],b)]
    complete=acceptable(a,b)
    exact=projection((a,b))==projection(expected)
    revoked=view(change,ticket,tickets['again'])
    observed=status(complete,ticket,ids,(a,b),revoked)
    need((exact,complete,observed)==(local,whole,decision),label,'unexpected delivery',observed)
    need(complete==all(members),label,'separate vs joint')
    if change=='restore':
        need(status(complete,ticket,ids,(a,b),view('drop-ref',ticket,None))=='withdrawn','recovery')
    return dict(members=members,local_match=exact,whole=complete,eligibility=observed,
                expected_call=ticket.seq,received_calls=list(ids),byte_match=(a,b)==expected)


def delivery(receipts,encode):
    tickets={}
    for k,decl in CASES['requests'].items():
        seq,raw,words=receipts[k+'/joint']
        need(raw==encode(packet(decl)),'request',k)
        tickets[k]=Ticket(seq,digest(raw),tuple(map(digest,unpack(words))))
    trials=json.loads((HERE/'contract-cases.json').read_bytes())['trials']
    need([t[0] for t in trials]==CASES['checks'],'missing trial')
    def run(order):
        return {row[0]:examine(row,receipts,tickets) for row in order}
    first=run(trials)
    need(first==run(reversed(trials)),'order dependence')
    return dict(tickets={k:dict(seq=v.seq,request=v.request,outputs=list(v.outputs))
                         for k,v in tickets.items()},trials=first)
