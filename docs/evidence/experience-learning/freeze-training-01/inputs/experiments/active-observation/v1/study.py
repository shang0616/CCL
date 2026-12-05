"""Paired episode evaluation and predeclared weighted comparisons."""
from collections import Counter,defaultdict
from pathlib import Path
import time
from coordinator import run_round,DEFAULT
from environment import StaticGraph
import evaluator
from executor import write_json


def execute_episode(executor,out,name,world,public,metadata=None,config=None,environment=None,flags=()):
    folder=Path(out)/name
    result=run_round(executor,environment or StaticGraph(world['nodes'],world['edges']),folder,public,config,flags)
    write_json(folder/'private-world.json',world)
    start=time.perf_counter()
    grade=evaluator.grade_round(world,result,folder)
    evaluation_ms=(time.perf_counter()-start)*1000
    status=result['status']
    if status in ('proved','unknown') and not grade['passed']:
        status='environment_failure' if not grade['environment_integrity_valid'] else 'protocol_failure'
    row=dict(name=name,metadata=metadata or {},public=public,status=status,reason=result['reason'],observations=result['observations'],
        decisions=result['decisions'],resources=result['resources'],end_to_end_ms=result['end_to_end_ms'],evaluation_ms=evaluation_ms,
        grade=grade,passed=grade['passed'],actual_host_status=result['status'],artifact_identity=executor.identity)
    write_json(folder/'assessment.json',row)
    return row


def summary(rows):
    counts=Counter(r['status'] for r in rows)
    reachable=[r for r in rows if r['grade']['truth_reachable']]
    successful=[r for r in rows if r['passed'] and r['status']=='proved']
    output=dict(logical_rounds=len(rows),status_counts=dict(counts),successful=len(successful),reachable_rounds=len(reachable),
        success_rate=len(successful)/len(rows) if rows else None,
        reachable_success_rate=sum(r['passed'] and r['status']=='proved' for r in reachable)/len(reachable) if reachable else None,
        unfounded_positives=sum(r['grade']['unfounded_positive'] for r in rows),
        observation_distribution={str(v):n for v,n in sorted(Counter(r['observations'] for r in rows).items())},
        observations_by_status={status:[r['observations'] for r in rows if r['status']==status] for status in counts})
    for strategy in [1,2,3]:
        selected=[r for r in rows if r['public']['strategy']==strategy]
        output.setdefault('strategies',{})[str(strategy)]=dict(rounds=len(selected),success=sum(r['passed'] and r['status']=='proved' for r in selected),
            observations=[r['observations'] for r in selected])
    return output


def weighted_comparison(rows):
    # Random repetitions -> permutation instances -> base-world/target/budget
    # units. Equal frozen weight at each level, never count replicates as worlds.
    groups=defaultdict(list)
    for row in rows:
        m=row['metadata'];p=row['public']
        key=(m['base_world'],m['target_index'],p['budget'],p['strategy'],m['permutation'])
        groups[key].append(row)
    instances=[]
    for key,items in sorted(groups.items()):
        instances.append(dict(base_world=key[0],target=key[1],budget=key[2],strategy=key[3],permutation=key[4],
            success=sum(r['passed'] and r['status']=='proved' for r in items)/len(items),
            observations=sum(r['observations'] for r in items)/len(items),repetitions=len(items)))
    unit_groups=defaultdict(list)
    for r in instances:unit_groups[(r['base_world'],r['target'],r['budget'],r['strategy'])].append(r)
    units=[]
    for key,items in sorted(unit_groups.items()):
        units.append(dict(base_world=key[0],target=key[1],budget=key[2],strategy=key[3],
            success=sum(r['success'] for r in items)/len(items),observations=sum(r['observations'] for r in items)/len(items)))
    strategies={}
    for strategy in [1,2,3]:
        selected=[r for r in units if r['strategy']==strategy]
        strategies[str(strategy)]=dict(units=len(selected),success_rate=sum(r['success'] for r in selected)/len(selected),
            mean_observations=sum(r['observations'] for r in selected)/len(selected))
    differences={}
    for strategy in [2,3]:
        samples=[]
        for r in (x for x in units if x['strategy']==strategy):
            baseline=next(x for x in units if x['strategy']==1 and (x['base_world'],x['target'],x['budget'])==(r['base_world'],r['target'],r['budget']))
            samples.append(dict(base_world=r['base_world'],target=r['target'],budget=r['budget'],
                success_difference=r['success']-baseline['success'],observation_difference=r['observations']-baseline['observations']))
        differences[str(strategy)]=dict(unit_differences=samples,mean_success_difference=sum(s['success_difference'] for s in samples)/len(samples),
            mean_observation_difference=sum(s['observation_difference'] for s in samples)/len(samples))
    sensitivity=[]
    for key,items in sorted(unit_groups.items()):
        sensitivity.append(dict(base_world=key[0],target=key[1],budget=key[2],strategy=key[3],
            success_range=max(r['success'] for r in items)-min(r['success'] for r in items),
            observation_range=max(r['observations'] for r in items)-min(r['observations'] for r in items)))
    return dict(base_worlds=len({r['metadata']['base_world'] for r in rows}),units_per_strategy=len(units)//3,
        method='mean repetitions within permutation; mean permutations within unit; equal world/target/budget weights',
        instances=instances,units=units,strategies=strategies,versus_bfs=differences,node_label_sensitivity=sensitivity,
        architecture_advantage_claim=None,learning_claim=False)
