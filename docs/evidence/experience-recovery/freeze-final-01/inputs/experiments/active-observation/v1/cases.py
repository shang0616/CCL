"""Directed fixtures and frozen holdout generator; never a production policy."""
import random
import wire


def feedback(rid,number,node,neighbors,base=0,rng=7):
    result=[rid,number,number-1,number-1,number,node,number,rng,len(neighbors)]
    for i,target in enumerate(neighbors):result += [target,base+i,1]
    return result


def input_values(history=(),nodes=4,start=0,target=3,budget=3,strategy=1,seed=7,rid=10):
    return wire.public_input(rid,nodes,start,target,budget,strategy,seed,list(history))


def protocol_cases():
    result=[]
    def add(name,values,code=None,action=None,node=None,reason=None):
        result.append(dict(name=name,values=values,manual_code=code,manual_action=action,manual_node=node,manual_reason=reason))
    initial=input_values()
    add('initial-bfs',initial,action=1,node=0)
    for sid,node in [(1,1),(2,2)]:
        add('branch-policy-'+str(sid),input_values([feedback(10,1,0,[1,2])],strategy=sid),action=1,node=node)
    add('random-singleton-advances',input_values(strategy=3,seed=0),action=1,node=0)
    add('random-next-branch',input_values([feedback(10,1,0,[1,2],rng=12345)],strategy=3,seed=0),action=1,node=1)
    add('last-observation-proof',input_values([feedback(10,1,0,[3])],budget=1),action=2)
    add('self-without-basis',input_values(nodes=1,start=0,target=0,budget=0),action=3,reason=2)
    add('self-loop-proof',input_values([feedback(10,1,0,[0])],nodes=1,start=0,target=0,budget=1),action=2)
    add('empty-frontier-before-budget-stop',input_values([feedback(10,1,0,[])],budget=1),action=3,reason=1)
    add('ids-continue-across-empty-feedback',input_values([feedback(10,1,0,[1,2]),feedback(10,2,1,[],2),feedback(10,3,2,[3],2)]),action=2)
    ring=[feedback(10,i+1,i,[(i+1)%16],i) for i in range(16)]
    add('sixteen-node-nonempty-cycle',input_values(ring,nodes=16,start=0,target=0,budget=16),action=2)
    for name,values,code in [('truncated-header-tag',[100],11),('truncated-header',[100,14,1],11),
        ('unknown-tag',[101,14,*initial[2:16],199,1,0],11),('missing-end',initial[:-3],18),
        ('trailing-integer',initial+[42],18),('wrong-end-count',initial[:-1]+[1],18)]:add(name,values,code)
    for name,index,value,code in [('protocol-version',2,2,12),('negative-round',3,-1,12),('sequence-mismatch',4,1,13),
        ('version-mismatch',5,1,13),('nodes-zero',6,0,12),('nodes-17',6,17,12),('start-negative',7,-1,12),
        ('target-i64-max',8,9223372036854775807,12),('budget-over-nodes',9,5,12),('used-mismatch',10,1,14),
        ('remaining-mismatch',11,2,14),('strategy-range',12,4,12),('seed-negative',13,-1,12),('rng-mismatch',14,8,17)]:
        values=list(initial);values[index]=value;add(name,values,code)
    one=input_values([feedback(10,1,0,[1,2])])
    for name,index,value,code in [('feedback-round',18,11,13),('feedback-request',19,2,13),('feedback-decision',20,1,13),
        ('feedback-old-version',21,1,13),('feedback-new-version',22,2,13),('feedback-node-range',23,4,16),
        ('feedback-node-not-frontier',23,1,15),('feedback-used',24,0,14),('feedback-rng',25,8,17),
        ('degree-negative',26,-1,16),('degree-count-length',26,1,16),('target-range',27,4,16),
        ('evidence-gap-first',28,5,16),('evidence-version',29,2,16),('duplicate-target',30,1,16),
        ('duplicate-id',31,0,16)]:
        values=list(one);values[index]=value;add(name,values,code)
    add('truncated-feedback',one[:20],11)
    values=list(one);values[17]=-1;add('negative-frame-length',values,11)
    add('missing-feedback',wire.frame(100,[1,10,1,1,4,0,3,3,1,2,1,7,7,1])+wire.frame(199,[1]),18)
    add('unexpected-feedback',initial[:16]+one[16:-3]+initial[-3:],18)
    add('repeated-observation',input_values([feedback(10,1,0,[1]),feedback(10,2,0,[],1)]),15)
    add('future-does-not-justify-past',input_values([feedback(10,1,1,[2]),feedback(10,2,0,[1],1)]),15)
    add('history-continued-after-proof',input_values([feedback(10,1,0,[1,2]),feedback(10,2,2,[],2)],nodes=3,target=1,budget=2),15)
    add('id-reset-on-second-feedback',input_values([feedback(10,1,0,[1]),feedback(10,2,1,[2],0)]),16)
    excessive=[feedback(10,i+1,i,list(range(15)),i*15) for i in range(5)]
    add('total-evidence-over-64',input_values(excessive,nodes=16,target=15,budget=5),16)
    return result


def directed_worlds():
    return [
        dict(name='direct',nodes=3,edges=[[0,2]],start=0,target=2,budgets=[0,1,3]),
        dict(name='chain',nodes=6,edges=[[i,i+1] for i in range(5)],start=0,target=5,budgets=[2,5,6]),
        dict(name='branch-dead-end',nodes=5,edges=[[0,1],[0,2],[2,3],[3,4]],start=0,target=4,budgets=[3,5]),
        dict(name='alternative',nodes=5,edges=[[0,1],[1,4],[0,2],[2,3],[3,4]],start=0,target=4,budgets=[2,5]),
        dict(name='empty',nodes=2,edges=[],start=0,target=1,budgets=[0,2]),
        dict(name='unreachable',nodes=5,edges=[[0,1],[1,2],[2,0],[3,4]],start=0,target=4,budgets=[2,5]),
        dict(name='self-loop',nodes=1,edges=[[0,0]],start=0,target=0,budgets=[0,1]),
        dict(name='self-no-edge',nodes=1,edges=[],start=0,target=0,budgets=[0,1]),
        dict(name='sixteen-cycle',nodes=16,edges=[[i,(i+1)%16] for i in range(16)],start=0,target=0,budgets=[8,16]),
        dict(name='all-64-edges',nodes=16,edges=[[u,v] for u in range(8) for v in range(8)],start=0,target=15,budgets=[4,16]),
    ]


def heldout_worlds(seed):
    rng=random.Random(seed)
    worlds=[]
    for i in range(8):
        n=[7,16,8,9,10,8,6,12][i]
        if i==0:edges={(0,n-1),(0,1),(1,2)}
        elif i==1:edges={(u,u+1) for u in range(n-1)}
        elif i==2:edges={(0,1),(0,2),(2,3),(3,n-1),(1,4),(4,5)}
        elif i==3:edges={(0,1),(1,n-1),(0,2),(2,3),(3,n-1)}
        elif i==4:edges={(u,(u+1)%n) for u in range(n)}
        elif i==5:edges={(u,u+1) for u in range(n//2-1)}|{(n-2,n-1)}
        elif i==6:edges={(0,0),(0,1),(1,2)}
        else:edges=set(rng.sample([(u,v) for u in range(n) for v in range(n) if v!=n-1],40))
        # Variability belongs to private world generation, not node hints.
        if i in (2,3):
            candidates=[(u,v) for u in range(n-1) for v in range(n-1) if (u,v) not in edges]
            edges.update(rng.sample(candidates,rng.randint(0,3)))
        worlds.append(dict(base_world=i,nodes=n,edges=sorted(map(list,edges)),targets=[[0,n-1],[0,0]]))
    return worlds


def evaluation_instances(worlds,permutation_seed):
    rng=random.Random(permutation_seed)
    instances=[]
    for world in worlds:
        n=world['nodes']
        for permutation in range(2):
            mapping=rng.sample(range(n),n)
            mapped=dict(nodes=n,edges=sorted([[mapping[u],mapping[v]] for u,v in world['edges']]))
            for target_index,(s,t) in enumerate(world['targets']):
                for budget in [max(0,n//2),n]:
                    for strategy,seed,repeat in [(1,7,0),(2,7,0),(3,19,0),(3,314159,1)]:
                        instances.append(dict(world=mapped,start=mapping[s],target=mapping[t],budget=budget,strategy=strategy,seed=seed,
                            base_world=world['base_world'],target_index=target_index,permutation=permutation,repeat=repeat,mapping=mapping))
    return instances
