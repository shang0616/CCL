"""Read-only derivation of F0-defined metrics; no new grading, training or trials."""
from collections import Counter,defaultdict
from pathlib import Path
import hashlib
import json
import statistics

BASE=Path(__file__).parent
def load(p):return json.loads(Path(p).read_text('utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,value):
    with Path(p).open('x',encoding='utf-8',newline='\n') as f:json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n')

train=load(BASE/'training-01/results.json');evaluation=load(BASE/'evaluation-01/results.json')
readonly=load(BASE/'readonly-01/results.json');f1=load(BASE/'freeze-states-01/freeze-states.json')
holdout=load(BASE/'evaluation-01/holdout-manifest.json')
permutation_audit=[]
for index,instance in enumerate(holdout['instances']):
    world=holdout['worlds'][instance['base_world']];mapping=instance['mapping'];n=world['nodes']
    start,target=world['targets'][instance['target_index']]
    valid=(sorted(mapping)==list(range(n)) and mapping==world['mappings'][instance['permutation']] and
        world['mappings'][0]!=world['mappings'][1] and instance['world']==dict(nodes=n,edges=sorted([[mapping[a],mapping[b]] for a,b in world['edges']])) and
        (instance['start'],instance['target'])==(mapping[start],mapping[target]) and instance['budget'] in (n//2,n) and instance['seed'] in (19,314159))
    permutation_audit.append(dict(instance=index,passed=valid))
assert all(a['passed'] for a in permutation_audit)

def total_processes(folder):
    totals={m:dict(runs=0,steps=0,allocation_attempts=0,allocations=0,freed_buffers=0,explicit_copy_elements=0,
        process_wall_ms=0,native_internal_ns=0,all_execution_array_peaks_sum_bytes=0,max_single_execution_array_peak_bytes=0,max_recorded_process_working_set_bytes=0,missing_working_set=0,cleaned=True,missing_statistics=0) for m in ['interpret','native']}
    for path in Path(folder).rglob('*.command.json'):
        mode=path.name.split('.')[0]
        if mode not in totals:continue
        meta=load(path);total=totals[mode];total['runs']+=1;total['process_wall_ms']+=meta['wall_ms']
        peak=meta.get('peak_working_set_bytes')
        if peak is None:total['missing_working_set']+=1
        else:total['max_recorded_process_working_set_bytes']=max(total['max_recorded_process_working_set_bytes'],peak)
        try:payload=load(path.parent/(mode+'.stdout.log'))
        except (OSError,ValueError):
            total['missing_statistics']+=1;continue
        stats=payload.get('stats')
        if not stats:total['missing_statistics']+=1;continue
        for key in ['steps','allocation_attempts','allocations','freed_buffers','explicit_copy_elements']:total[key]+=stats[key]
        total['all_execution_array_peaks_sum_bytes']+=stats['peak_bytes'];total['max_single_execution_array_peak_bytes']=max(total['max_single_execution_array_peak_bytes'],stats['peak_bytes'])
        total['native_internal_ns']+=payload.get('kernel_ns',0)
        total['cleaned']=total['cleaned'] and stats['live_buffers']==stats['live_bytes']==0
    return totals

components={}
def component(phase,name,ledger):
    group=components.setdefault(phase,{}).setdefault(name,{m:dict(calls=0,steps=0,allocations=0,process_wall_ms=0,max_trial_array_peak_bytes=0,all_execution_array_peaks_sum_bytes=0,cleaned=True) for m in ['interpret','native']})
    for mode,cost in ledger.items():
        total=group[mode];total['calls']+=1
        for key in ['steps','allocations','process_wall_ms']:total[key]+=cost[key]
        total['max_trial_array_peak_bytes']=max(total['max_trial_array_peak_bytes'],cost['array_peak_bytes'])
        total['all_execution_array_peaks_sum_bytes']+=cost['execution_peaks_sum_bytes']
        total['cleaned']=total['cleaned'] and cost['cleaned']

def recorded_commands():
    groups={}
    for path in sorted(BASE.rglob('*.command.json')):
        record=load(path);key=path.relative_to(BASE).parts[0]
        group=groups.setdefault(key,dict(commands=0,recorded_wall_ms=0,nonzero_or_timed_out=0,wall_metadata_missing=0))
        group['commands']+=1
        if 'wall_ms' in record:group['recorded_wall_ms']+=record['wall_ms']
        else:group['wall_metadata_missing']+=1
        group['nonzero_or_timed_out']+=record.get('exit_code',0)!=0 or record.get('timed_out',False)
    return groups

def trial_resources(selector,observer,updater=None):
    totals={}
    for mode in ['interpret','native']:
        parts=[r[mode] for r in [selector,observer,updater] if r]
        totals[mode]=dict(steps=sum(p['steps'] for p in parts),allocations=sum(p['allocations'] for p in parts),
            array_peak_bytes=max(p['array_peak_bytes'] for p in parts),execution_peaks_sum_bytes=sum(p['execution_peaks_sum_bytes'] for p in parts),
            process_wall_ms=sum(p['process_wall_ms'] for p in parts),cleaned=all(p['cleaned'] for p in parts))
    return totals

train_peaks={m:[] for m in ['interpret','native']};train_steps={m:[] for m in train_peaks};profiles=[]
for chain in train['chains']:
    r=chain['result'];root=BASE/'training-01/chains'/f'r{r["rep"]}-u{r["enabled"]}'
    profiles.append(dict(rep=r['rep'],enabled=r['enabled'],state=r['final_state'],commit_sha256=r['commit_sha256'],
        actual_attempts=chain['audit']['actual_attempts_by_policy'],actual_rewards=chain['audit']['actual_rewards_by_policy'],
        chain_wall_ms=r['wall_ms'],observations=sum(row['observations'] for row in r['rows']),trials_completed=r['committed']))
    for row in r['rows']:
        if not row['committed']:continue
        q=row['q'];transaction=root/'transactions'/f'{q:03}'
        selected=load(root/'selections'/f'{q:03}/service.json')['ledger']
        observed=load(transaction/'observer/round.json')['resources']
        updated=load(sorted(transaction.glob('apply-*/service.json'))[-1])['ledger']
        for name,ledger in [('SELECT',selected),('OBSERVE',observed),('APPLY',updated)]:component('training',name,ledger)
        cost=trial_resources(selected,observed,updated)
        for mode in cost:train_peaks[mode].append(cost[mode]['array_peak_bytes']);train_steps[mode].append(cost[mode]['steps'])

rows=[];input_audit=[];eval_peaks={m:[] for m in train_peaks};eval_steps={m:[] for m in train_peaks}
states={f'learned-{s["rep"]}':s['state'] for s in f1['states'] if s['enabled']}
controller_ids={**{f'learned-{i}':i for i in [1,2,3]},**{f'fixed-{i}':3+i for i in [1,2,3]}}
for entry in evaluation['evaluation']:
    path=BASE/'evaluation-01/rounds'/entry['controller']/f'{entry["instance"]:03}'
    row=load(path/'evaluation.json');cost=trial_resources(row['selector']['ledger'] if row['selector'] else None,row['observation']['resources'] if row['observation'] else None)
    instance=holdout['instances'][entry['instance']]
    expected_public=dict(round_id=1000000+1000*controller_ids[entry['controller']]+entry['instance']+1,nodes=instance['world']['nodes'],
        start=instance['start'],target=instance['target'],budget=instance['budget'],strategy=row['arm'],seed=instance['seed'])
    valid=row['task']=={k:instance[k] for k in ['start','target','budget','seed']} and row['metadata']=={k:instance[k] for k in ['base_world','target_index','permutation','mapping']} and row['observation']['public']==expected_public
    if row['selector']:
        state=states[entry['controller']]
        expected_input=[300,9,1,1,2,*state[1:5],0,state[5],310,13,*state,399,0]
        actual_input=[int(v) for v in (path/'select/input.txt').read_text('utf-8').splitlines()]
        valid=valid and actual_input==expected_input
    input_audit.append(dict(controller=entry['controller'],instance=entry['instance'],passed=valid))
    if row['selector']:component('evaluation','SELECT',row['selector']['ledger'])
    if row['observation']:component('evaluation','OBSERVE',row['observation']['resources'])
    for mode in cost:eval_peaks[mode].append(cost[mode]['array_peak_bytes']);eval_steps[mode].append(cost[mode]['steps'])
    rows.append(dict(controller=row['controller'],instance=row['instance'],metadata=row['metadata'],task=row['task'],started=row['started'],
        status=row['status'],arm=row.get('arm'),success=entry['grade'].get('success',False),failed=entry['grade'].get('failed',True),
        truth_reachable=(entry['grade'].get('observation') or {}).get('truth_reachable'),
        observations=row['observation']['observations'] if row['observation'] else 0,resources=cost,
        end_to_end_ms=row['end_to_end_ms'],select_input_sha256=row['selector']['input_sha256'] if row['selector'] else None))
assert all(a['passed'] for a in input_audit)

by_controller={};units={}
for name in sorted({r['controller'] for r in rows}):
    chosen=[r for r in rows if r['controller']==name];group=defaultdict(list)
    for r in chosen:group[(r['metadata']['base_world'],r['metadata']['target_index'],r['task']['budget'])].append(r)
    assert len(group)==32 and all(len(items)==4 and len({(r['metadata']['permutation'],r['task']['seed']) for r in items})==4 for items in group.values())
    u=[dict(base_world=k[0],target=k[1],budget=k[2],success=statistics.mean(r['success'] for r in items),observations=statistics.mean(r['observations'] for r in items)) for k,items in sorted(group.items())]
    units[name]=u;full=[r for r in chosen if r['truth_reachable'] and r['task']['budget']==holdout['instances'][r['instance']]['world']['nodes']]
    reachable=[r for r in chosen if r['truth_reachable']]
    by_controller[name]=dict(planned=128,started=sum(r['started'] for r in chosen),completed=sum(not r['failed'] for r in chosen),failed=sum(r['failed'] for r in chosen),
        success=sum(r['success'] for r in chosen),reachable=len(reachable),reachable_success=sum(r['success'] for r in reachable),
        success_rate=statistics.mean(r['success'] for r in chosen),weighted_success_rate=statistics.mean(r['success'] for r in u),
        mean_observations=statistics.mean(r['observations'] for r in u),observation_distribution=dict(Counter(r['observations'] for r in chosen)),
        status_counts=dict(Counter(r['status'] for r in chosen)),selected_policies=sorted(set(r['arm'] for r in chosen)),
        unique_select_input_hashes=len({r['select_input_sha256'] for r in chosen if r['select_input_sha256']}),
        full_budget_reachable=len(full),full_budget_completed=sum(r['success'] for r in full),paired_units=len(u))

differences={}
for name in [f'learned-{i}' for i in [1,2,3]]:
    samples=[]
    for r,b in zip(units[name],units['fixed-1']):
        assert (r['base_world'],r['target'],r['budget'])==(b['base_world'],b['target'],b['budget'])
        samples.append(dict(base_world=r['base_world'],target=r['target'],budget=r['budget'],success_difference=r['success']-b['success'],observation_difference=r['observations']-b['observations']))
    differences[name]=dict(mean_success_difference=statistics.mean(s['success_difference'] for s in samples),mean_observation_difference=statistics.mean(s['observation_difference'] for s in samples),unit_differences=samples)

unknown_reasons=Counter();unfounded=0
for entry in evaluation['evaluation']:
    row=load(BASE/'evaluation-01/rounds'/entry['controller']/f'{entry["instance"]:03}/evaluation.json')
    if row['status']=='unknown':unknown_reasons[str(row['observation']['reason'])]+=1
    unfounded+=(entry['grade'].get('observation') or {}).get('unfounded_positive',0)

result=dict(training_sha256=sha(BASE/'training-01/results.json'),evaluation_sha256=sha(BASE/'evaluation-01/results.json'),readonly_sha256=sha(BASE/'readonly-01/results.json'),
    new_trials=0,grading_rules_changed=False,base_worlds=len(holdout['worlds']),paired_units=32,main_evaluation_complete=evaluation['counts']['main_complete'],
    permutation_audit=permutation_audit,all_permutations_valid=all(a['passed'] for a in permutation_audit),evaluation_input_audit=input_audit,
    training_counts=train['counts'],evaluation_counts=evaluation['counts'],training_profiles=profiles,controllers=by_controller,
    training_proofs_by_update={str(enabled):sum(sum(p['actual_rewards'].values()) for p in profiles if p['enabled']==enabled) for enabled in [0,1]},
    versus_default_bfs=differences,units=units,actual_choice_changed=sum(by_controller[f'learned-{i}']['selected_policies']!=[1] for i in [1,2,3]),
    equal_mean_over_three_states=dict(success_rate=statistics.mean(by_controller[f'learned-{i}']['weighted_success_rate'] for i in [1,2,3]),success_difference_vs_bfs=statistics.mean(differences[f'learned-{i}']['mean_success_difference'] for i in [1,2,3]),observation_difference_vs_bfs=statistics.mean(differences[f'learned-{i}']['mean_observation_difference'] for i in [1,2,3])),
    selected_fixed_consistency=dict(comparisons=len(evaluation['consistency']),passed=sum(c['passed'] for c in evaluation['consistency'])),
    unknown_reasons=dict(unknown_reasons),unfounded_positive_actions=unfounded,
    training_process_totals=total_processes(BASE/'training-01/chains'),evaluation_process_totals=total_processes(BASE/'evaluation-01/rounds'),
    readonly_process_totals=total_processes(BASE/'readonly-01'),
    all_recorded_process_totals_including_development_failures=total_processes(BASE),
    recorded_command_wall_by_batch=recorded_commands(),
    recorded_phase_wall_ms={p.parent.name:load(p).get('wall_ms') for p in sorted(BASE.glob('*/results.json'))},
    early_development_timing_missing=['development-01','development-02','development-03','unit-development-01','protocol-development-01'],
    cost_completeness='Every recorded execution and failed batch is retained and included; early development has raw outputs but no complete enclosing wall-time metadata, so full engineering/human time is unavailable rather than zero.',
    training_trial_peak_bytes={m:dict(max=max(v),distribution=dict(Counter(v))) for m,v in train_peaks.items()},
    evaluation_trial_peak_bytes={m:dict(max=max(v),distribution=dict(Counter(v))) for m,v in eval_peaks.items()},
    max_training_trial_steps={m:max(v) for m,v in train_steps.items()},max_evaluation_trial_steps={m:max(v) for m,v in eval_steps.items()},
    training_trial_end_to_end_ms=sum(r['end_to_end_ms'] for c in train['chains'] for r in c['result']['rows']),
    evaluation_trial_end_to_end_ms=sum(r['end_to_end_ms'] for r in rows),
    phase_wall_ms=dict(training=train['wall_ms'],evaluation=evaluation['wall_ms'],readonly=readonly['wall_ms']),
    compilation={k:v['compilation'] for k,v in train['artifacts'].items()},
    process_resources_by_component=components,
    metric_scope='F0-defined equal world/target/budget units; seeds/permutations averaged within unit; 3 training states separately; 8 worlds not replicated world count',
    timing_scope='process wall separate from paired trial end-to-end, generation/audit/storage/build; native internal includes input/execution, not a pure learning kernel; no language ranking or assumed deployment amortization')
write(BASE/'measurement-summary.json',result)
print(json.dumps({k:result[k] for k in ['training_counts','evaluation_counts','actual_choice_changed','controllers','selected_fixed_consistency','unknown_reasons','unfounded_positive_actions']},ensure_ascii=False,indent=2))
