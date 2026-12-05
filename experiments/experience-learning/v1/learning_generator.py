"""Private task generation. No policy outcomes, reachability, or best-arm labels."""
from pathlib import Path
import hashlib
import json
import random
import sys
import time

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'.tools/experience-python'))
import networkx as nx

def graph(world):
    g=nx.DiGraph();g.add_nodes_from(range(world['nodes']));g.add_edges_from(world['edges']);return g
def signature(g):return (len(g),g.number_of_edges(),tuple(sorted((g.in_degree(v),g.out_degree(v),g.has_edge(v,v)) for v in g)))

class Sampler:
    def __init__(self,excluded):
        if nx.__version__!='3.4.2' or sys.version_info[:3]!=(3,12,10):raise RuntimeError('frozen generator interpreter/dependency version')
        self.groups={};self.candidates=0;self.isomorphism_checks=0;self.started=time.perf_counter()
        for world in excluded:self.add(graph(world))
    def add(self,g):self.groups.setdefault(signature(g),[]).append(g)
    def next(self,rng):
        while True:
            if self.candidates>=10000 or time.perf_counter()-self.started>=600:raise RuntimeError('generation incomplete: candidate/time budget')
            self.candidates+=1;n=rng.choice([8,12,16]);m=rng.choice([n-1,2*n,3*n])
            world=dict(nodes=n,edges=sorted(map(list,rng.sample([(u,v) for u in range(n) for v in range(n)],m))))
            g=graph(world);duplicate=False
            for old in self.groups.get(signature(g),[]):
                self.isomorphism_checks+=1
                if nx.is_isomorphic(g,old):duplicate=True;break
                if time.perf_counter()-self.started>=600:raise RuntimeError('isomorphism audit timeout; not a novel graph')
            if not duplicate:self.add(g);return world
    def audit(self):return dict(candidates=self.candidates,isomorphism_checks=self.isomorphism_checks,wall_ms=(time.perf_counter()-self.started)*1000,networkx=nx.__version__)

def exclusions():
    sys.path.insert(0,str(ROOT/'experiments/active-observation/v1'))
    import cases
    worlds=cases.directed_worlds()
    worlds+=json.loads((ROOT/'docs/evidence/active-observation/final-01/holdout-manifest.json').read_text('utf-8'))['worlds']
    worlds+=[dict(nodes=4,edges=[[0,1],[0,2],[2,3]]),dict(nodes=5,edges=[[0,1],[0,2],[2,3],[3,4]])]
    return worlds

def training_tables():
    sampler=Sampler(exclusions());tables={}
    for repeat in range(1,4):
        rg=random.Random(0x53010000+repeat);rt=random.Random(0x53020000+repeat)
        rp=random.Random(0x53030000+repeat);ro=random.Random(0x53040000+repeat);rs=random.Random(0x53050000+repeat)
        tasks=[]
        for _ in range(48):
            world=sampler.next(rg);n=world['nodes'];s=rt.randrange(n);mode=rt.randrange(2)
            t=s if mode==0 else (s+1+rt.randrange(n-1))%n
            budget=[n//2,n][rt.randrange(2)];mapping=rp.sample(range(n),n)
            mapped=dict(nodes=n,edges=sorted([[mapping[a],mapping[b]] for a,b in world['edges']]))
            tasks.append(dict(base_world=world,world=mapped,start=mapping[s],target=mapping[t],budget=budget,mapping=mapping))
        ro.shuffle(tasks);seeds=[19]*24+[314159]*24;rs.shuffle(seeds)
        tables[str(repeat)]=[dict(task,q=q+1,seed=seeds[q]) for q,task in enumerate(tasks)]
    return dict(tables=tables,audit=sampler.audit(),seeds='0x53010000+i/20000+i/30000+i/40000+i/50000+i',planned=288)

def holdouts(training):
    # Called only after F1; no training or development import invokes this.
    old=exclusions()+[t['base_world'] for tasks in training['tables'].values() for t in tasks]
    sampler=Sampler(old);rg=random.Random(0x54010001);rt=random.Random(0x54020001);rp=random.Random(0x54030001)
    worlds=[];instances=[]
    for index in range(8):
        world=sampler.next(rg);n=world['nodes'];s=rt.randrange(n);t=(s+1+rt.randrange(n-1))%n;s1=rt.randrange(n)
        targets=[[s,t],[s1,s1]];mappings=[]
        for _ in range(2):
            while True:
                if time.perf_counter()-sampler.started>=600:raise RuntimeError('permutation generation timeout')
                mapping=rp.sample(range(n),n)
                if mapping not in mappings:break
            mappings.append(mapping)
        worlds.append(dict(world,base_world=index,targets=targets,mappings=mappings))
        for pi,mapping in enumerate(mappings):
            mapped=dict(nodes=n,edges=sorted([[mapping[a],mapping[b]] for a,b in world['edges']]))
            for ti,(start,target) in enumerate(targets):
                for budget in [n//2,n]:
                    for seed in [19,314159]:
                        instances.append(dict(base_world=index,target_index=ti,permutation=pi,mapping=mapping,world=mapped,
                            start=mapping[start],target=mapping[target],budget=budget,seed=seed))
    return dict(worlds=worlds,instances=instances,audit=sampler.audit(),planned=768,
        generated_after_state_freeze=True,used_for_debugging=False,cryptographically_blinded=False)
