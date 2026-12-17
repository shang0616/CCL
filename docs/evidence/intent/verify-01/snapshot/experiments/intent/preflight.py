from itertools import product
from run import require,put
from market import original,calibration,source

def check(d):
    starts=original()
    require(len(set(starts))==4,'ownership')
    # Every bit of an individual's intent function can differ even given all other bits.
    sizes=[]
    for i in range(4):
        pairs={(r[i],r[3-i]) for r in product(range(2),repeat=4)}
        sizes.append(len(pairs))
    require(sizes==[4]*4,'complement')
    sample=source('pre-only','P')
    for group in sample['requests']:
        require(len(set(r['words'] for r in group))==1 and len({tuple(r['visible'][1:3])
                for r in group})==4,'packet')
    # With known target, P(send)=7/8. Compare guesses with a question costing three.
    costs=[]
    for loss in (8,24):
        send=(7*8-loss)/8
        costs.append([loss,send,8-3])
    require(costs[0][1]>5>costs[1][1],'consequence')
    # Purpose partitions {answer, send} even for the same known recipient.
    # Given an explicit send, only the target differentiates destinations.
    choices={0:'holder',1:'left',2:'right'}
    partitions=[[choices[0],choices[1]],[choices[1],choices[2]]]
    require(all(len(set(t))>1 for t in partitions),'questions')
    def options(purpose,grant):
        return {0:['answer'],1:['send'] if grant else [],-2:[]}[purpose]
    require(not options(-2,1) and not options(1,0),'hold')
    put(d/'opportunity.json',dict(owners=starts,calibration=calibration(),joint=sizes,
                                  costs=costs,partitions=partitions))
