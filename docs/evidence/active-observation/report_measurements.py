"""Read-only postprocessing of frozen metrics; no new grading or trials."""
from pathlib import Path
from collections import Counter
import hashlib
import json
import sys

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'experiments/active-observation/v1'))
import evaluator
from executor import write_json

folder=Path(__file__).parent
final=json.loads((folder/'final-01/results.json').read_text('utf-8'))
directed=json.loads((folder/'directed-01/results.json').read_text('utf-8'))
manifest=json.loads((folder/'final-01/holdout-manifest.json').read_text('utf-8'))
comparison=json.loads((folder/'final-01/strategy-comparison.json').read_text('utf-8'))
rows=final['rounds']
costs={}
for mode in ['interpret','native']:
    ledgers=[r['resources'][mode] for r in rows]
    fields=['steps','allocation_attempts','allocations','freed_buffers','explicit_copy_elements','process_wall_ms','runs','history_input_bytes','native_runtime_ns']
    costs[mode]={key:sum(s[key] for s in ledgers) for key in fields}
    costs[mode]['round_array_peak_bytes']={str(k):v for k,v in sorted(Counter(s['array_peak_bytes'] for s in ledgers).items())}
    costs[mode]['max_round_array_peak_bytes']=max(s['array_peak_bytes'] for s in ledgers)
    costs[mode]['all_execution_array_peaks_sum_bytes']=sum(s['execution_peaks_sum_bytes'] for s in ledgers)
    costs[mode]['max_round_steps']=max(s['steps'] for s in ledgers)
    costs[mode]['max_round_process_wall_ms']=max(s['process_wall_ms'] for s in ledgers)
    costs[mode]['all_cleaned']=all(s['cleaned'] and s['stats_complete'] for s in ledgers)
full=[r for r in rows if r['grade']['truth_reachable'] and r['public']['budget']==r['public']['nodes']]
permutations=[]
for record,row in zip(manifest['instances'],rows):
    instance=record['private'];base=manifest['worlds'][instance['base_world']];mapping=instance['mapping']
    s,t=base['targets'][instance['target_index']]
    expected=sorted([[mapping[u],mapping[v]] for u,v in base['edges']])
    mapped=instance['world']
    passed=(sorted(mapping)==list(range(base['nodes'])) and expected==mapped['edges']
        and (mapping[s],mapping[t])==(record['public']['start'],record['public']['target'])
        and evaluator.truth(base['nodes'],base['edges'],s,t)==row['grade']['truth_reachable'] and row['grade']['passed'])
    path=folder/'final-01/rounds'/row['name']/'step-00/public-input.txt'
    passed=passed and hashlib.sha256(path.read_bytes()).hexdigest()==record['initial_input_sha256']
    permutations.append(dict(index=record['index'],passed=passed))
result=dict(source='final-01 frozen results; only predeclared success/cost/permutation metrics derived',
    source_sha256=hashlib.sha256((folder/'final-01/results.json').read_bytes()).hexdigest(),
    success=final['metrics']['successful'],unknown_reasons=dict(Counter(str(r['reason']) for r in rows if r['status']=='unknown')),
    failures={name:sum(r['status']==name for r in rows) for name in ['protocol_failure','environment_failure','runtime_failure']},
    observations=sum(r['observations'] for r in rows),decisions=sum(r['decisions'] for r in rows),
    full_budget_reachable=len(full),full_budget_completed=sum(r['status']=='proved' for r in full),
    costs=costs,paired_round_end_to_end_ms=sum(r['end_to_end_ms'] for r in rows),
    independent_evaluation_ms=sum(r['evaluation_ms'] for r in rows),
    directed_rounds=len(directed['rounds']),directed_observations=sum(r['observations'] for r in directed['rounds']),
    strategies=comparison['strategies'],versus_bfs={k:{key:value for key,value in d.items() if key!='unit_differences'} for k,d in comparison['versus_bfs'].items()},
    node_sensitivity={str(s):dict(units=sum(r['strategy']==s for r in comparison['node_label_sensitivity']),
        success_sensitive_units=sum(r['strategy']==s and r['success_range']>0 for r in comparison['node_label_sensitivity']),
        observation_sensitive_units=sum(r['strategy']==s and r['observation_range']>0 for r in comparison['node_label_sensitivity']),
        max_observation_range=max(r['observation_range'] for r in comparison['node_label_sensitivity'] if r['strategy']==s)) for s in [1,2,3]},
    permutation_audit=permutations,all_permutations_valid=all(r['passed'] for r in permutations),
    executable_artifacts=final['artifacts']['identity'],compile_ms=final['compilation']['emit_ms']+final['compilation']['gcc_ms'],
    binary_bytes=final['compilation']['binary_bytes'],new_trials=0,grading_rules_changed=False)
write_json(folder/'final-01/measurement-summary.json',result)
print(json.dumps(result,ensure_ascii=False,indent=2))
raise SystemExit(0 if result['all_permutations_valid'] else 1)
