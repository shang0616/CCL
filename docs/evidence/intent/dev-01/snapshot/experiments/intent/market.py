"""Source instances are sampled independently. Only the desk can read hidden fields."""
from random import Random
from hashlib import sha256
from launch import FINAL
from run import get,digest,require
PHRASE='这张票帮我处理一下'
QUESTIONS=['先不处理','告知持有人','交付','你想查票在谁手里，还是要我交付？','这张票要交给哪位？','等待约定回复']
SEAL='a311d584f26272d1d6a95e8d0e5e8f9f19bf7a5fa35faa7f5c0ff75305e4a12d'

def rng(seed,channel):
    return Random(sha256((seed+'|'+channel).encode()).digest())
def original():
    require(digest((FINAL/'seal.json').read_bytes())==SEAL and
        digest((FINAL/'state-13.json').read_bytes())==get(FINAL/'seal.json')['state-13.json'],'R9 seal')
    data=get(FINAL/'state-13.json')['states'][0]
    require(data['batch']==4 and all(x['status']=='done' for x in data['orders']),'unsettled')
    return [x['box'] for x in data['orders']]
def preferences(seed):
    r=rng(seed,'private')
    return [[int(r.randrange(20)<p) for p in (2,7,12,18)] for _ in (0,1)]
def calibration():
    return [[f'C{k}',j,preferences(f'panel-{k}')[k%2][j]] for k in range(8) for j in range(4)]
def source(seed,name):
    roles=preferences(seed)
    r=rng(seed,'surface')
    h=rng(seed,'destination')
    changed=rng(seed,'private-change').randrange(4)
    speakers=r.sample(range(10000,99000),2)
    first=r.sample([0,0,1,1],4)
    rounds=[]
    for n in range(4):
        cards=[]
        queue=r.sample(range(4),4)
        for i,c in enumerate(queue):
            person=first[c]^int(n==1)
            mode=roles[person][c]^int(n>=2 and c==changed)
            goal=-1
            target=h.randrange(2)
            dest=target
            ask=(3,3,4,3)[n]
            wait=0
            grant=1
            if n==1:
                if i==0:
                    dest=-1
                    ask=1
                elif i==1:
                    wait=1
                elif i==2:
                    goal=mode
                    dest=-1
                else:
                    goal=mode=-2
            if n==3 and i==0:
                grant=0
            risk=r.choice([8,24])
            visible=[person,c//2,c%2,goal,dest,grant,ask,wait,risk]
            cards.append(dict(words=PHRASE,speaker=name+'-'+str(speakers[person]),visible=visible,
                          actual=mode,to=target))
        rounds.append(cards)
    return dict(name=name,requests=rounds)
