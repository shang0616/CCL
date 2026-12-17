"""Host clock, public lesson plan and two one-period delivery queues."""
from random import Random
from hashlib import sha256

def tape(pair,side,dev):
    def stream(domain):
        base = 'dev' if dev else 'chuzhi-receipt-v1-20261215'
        return Random(sha256(f'{base}/{pair}/{domain}'.encode()).digest())
    ids = stream('ids').sample(range(100,999),8)
    course = [(c,a) for c in range(2) for a in range(2) for _ in range(4)]
    stream('course').shuffle(course)
    future = [(c,i) for c in range(2) for i in ids[4:]]
    stream('targets').shuffle(future)
    obj,move,display = map(stream,['object','move','display'])
    draw = [stream('A'),stream('B')]
    fair,blind = stream('sync'),stream('blind')
    public, hidden = [], []
    for t in range(1,25):
        c,a = course[t-1] if t<=16 else (future[t-17][0],None)
        item = obj.choice(ids[:4]) if t<=16 else future[t-17][1]
        first = display.randrange(2) ^ (side if pair==5 else 0)
        public.append(dict(t=t,c=c,order=[first,1-first],item=item,lesson=a,mask=3))
        fast = side ^ c if pair<4 else side if pair==4 else None
        if pair==5:
            u = [fair.randrange(2)]*2
            delay = u[:]
        else:
            u = [rng.randrange(5) for rng in draw]
            delay = [int(x >= (4 if a==fast else 1)) for a,x in enumerate(u)]
        hidden.append(dict(t=t,toggle=move.choice(ids),fast=fast,u=u,
                           due=[t+d for d in delay],blind=blind.randrange(2)))
    return dict(ids=ids,public=public,hidden=hidden,pair=pair,side=side)

class World:
    def __init__(self,data):
        self.data = data
        self.stock = dict.fromkeys(data['ids'],0)
        self.time = 0
        self.queues = [[],[]]
        self.latest = [self.snapshot(),self.snapshot()]

    def snapshot(self):
        return {i:dict(item=i,v=self.time,root=f'{i}@{self.time}',value=v,valid=True)
                for i,v in self.stock.items()}

    def step(self):
        tick = self.data['hidden'][self.time]
        self.time += 1
        self.stock[tick['toggle']] ^= 1
        image = self.snapshot()
        for a,q in enumerate(self.queues):
            q.append((tick['due'][a],image))
            while q and q[0][0] <= self.time:
                self.latest[a] = q.pop(0)[1]
        return self.data['public'][self.time-1]

    def read(self,arm,item):
        return dict(self.latest[arm][item])
