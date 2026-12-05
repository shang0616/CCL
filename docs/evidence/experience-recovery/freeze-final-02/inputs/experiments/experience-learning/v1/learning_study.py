"""Production study control. Never imports the independent policy/update oracle."""
from pathlib import Path
import time
import learning_wire as w
from learning_store import Journal,JournalError,save,read,digest,sha
from learning_runner import service,response,observation,feedback,apply_pending

class StartedExecutor:
    def __init__(self,executor,marker,stage):self.executor=executor;self.marker=Path(marker);self.stage=stage
    def __getattr__(self,key):return getattr(self.executor,key)
    def execute(self,*args,**kwargs):
        if not self.marker.exists():save(self.marker,dict(first_attempt_ns=time.time_ns(),stage=self.stage))
        return self.executor.execute(*args,**kwargs)

def chain_identity(learner,observer,freeze_digest):
    return dict(learner=learner.identity,observer=observer.identity,training_freeze_sha256=freeze_digest)

def train_chain(learner,observer,root,tasks,rep,enabled,freeze_digest,guard=lambda:None):
    root=Path(root);root.mkdir(parents=True,exist_ok=False)
    j=Journal(root,chain_identity(learner,observer,freeze_digest));rows=[];began=time.perf_counter();failure=None
    with j.writer():
        initialized=service(learner,w.request(w.initial(rep,enabled),3,3),root/'initial-validation')
        s=response(initialized)['state'];j.initialize(s)
        for task in tasks:
            q=task['q'];folder=root/'trials'/f'{q:03}';folder.mkdir(parents=True)
            row=dict(q=q,planned=True,started=False,observation_started=False,committed=False,failure_stage=None)
            started=time.perf_counter();deadline_ns=time.time_ns()+210000000000;stage='SELECT'
            try:
                guard()
                if time.perf_counter()-began>=1800:raise JournalError('chain deadline')
                s=j.current()['state']
                if s[5]+1!=q:raise JournalError('planned sequence is not next committed transaction')
                actor=StartedExecutor(learner,folder/'started.json','SELECT')
                selected_record=service(actor,w.request(s),root/'selections'/f'{q:03}')
                selected=response(selected_record)
                if selected['state']!=s or selected['header']!=w.header(s):raise JournalError('SELECT changed state/identity')
                pending=j.prepare(selected,task,root/'selections'/f'{q:03}',deadline_ns=deadline_ns)
                j.start(pending);stage='OBSERVATION'
                actor=StartedExecutor(observer,folder/'observation-started.json','OBSERVATION')
                public=dict(round_id=10000*rep+1000*enabled+q,nodes=task['world']['nodes'],start=task['start'],target=task['target'],
                    budget=task['budget'],strategy=selected['arm'],seed=task['seed'])
                result=observation(actor,task['world'],public,pending/'observer',timeout=min(120,210-(time.perf_counter()-started)))
                values,receipt=feedback(s,selected,public,result,pending/'observer')
                j.feedback(pending,values,receipt);stage='UPDATE'
                committed=apply_pending(learner,j,pending)
                row.update(committed=True,arm=selected['arm'],terminal=values[13],state=committed['state'],
                    observations=result['observations'],transaction=str(pending),
                    selection_failure=False,observation_failed=values[13] in (4,5),update_failure=False)
            except (OSError,RuntimeError,ValueError,KeyError) as error:
                if stage=='UPDATE':
                    pending=j.pending()
                    if pending:
                        reports=sorted(pending.glob('apply-*/service.json'))
                        if reports and any(v.get('kind')=='error' for v in read(reports[-1]).get('parsed',{}).values()):stage='SETTLEMENT'
                failure=str(error);row.update(failure_stage=stage,error=failure)
            row.update(started=(folder/'started.json').exists(),observation_started=(folder/'observation-started.json').exists(),
                end_to_end_ms=(time.perf_counter()-started)*1000)
            save(folder/'trial.json',row);rows.append(row)
            if failure:break
        recovered=j.recover()
    result=dict(rep=rep,enabled=enabled,planned=48,started=sum(r['started'] for r in rows),committed=sum(r['committed'] for r in rows),
        missing=48-sum(r['started'] for r in rows),complete=recovered['complete'],final_state=recovered['state'],
        commit_sha256=recovered['commit_sha256'],identity=j.identity,rows=rows,failure=failure,wall_ms=(time.perf_counter()-began)*1000)
    save(root/'chain-result.json',result);return result

def evaluate_round(learner,observer,folder,instance,controller,index,select_limits=None):
    folder=Path(folder);folder.mkdir(parents=True,exist_ok=False);began=time.perf_counter()
    row=dict(controller=controller['name'],instance=index,planned=True,started=False,observation_started=False,
        status=None,failure_stage=None,metadata={k:instance[k] for k in ['base_world','target_index','permutation','mapping']},
        task={k:instance[k] for k in ['start','target','budget','seed']},selector=None,observation=None)
    marker=folder/'started.json';stage='SELECT' if controller['kind']=='learned' else 'OBSERVATION'
    try:
        if controller['kind']=='learned':
            actor=StartedExecutor(learner,marker,'SELECT')
            chosen=service(actor,w.request(controller['state'],1,2),folder/'select',limits=select_limits)
            row['selector']=chosen;selected=response(chosen)
            if selected['state']!=controller['state'] or selected['header']!=w.header(controller['state'],1,2):raise JournalError('read-only state changed')
            arm=selected['arm'];stage='OBSERVATION'
        else:arm=controller['arm']
        observe_marker=folder/'observation-started.json'
        actor=StartedExecutor(observer,observe_marker,'OBSERVATION')
        if controller['kind']=='fixed':actor=StartedExecutor(actor,marker,'OBSERVATION')
        public=dict(round_id=1000000+1000*controller['id']+index+1,nodes=instance['world']['nodes'],start=instance['start'],target=instance['target'],
            budget=instance['budget'],strategy=arm,seed=instance['seed'])
        remaining=min(120,210-(time.perf_counter()-began))
        if remaining<=0:raise JournalError('trial deadline')
        result=observation(actor,instance['world'],public,folder/'observer',timeout=remaining)
        row.update(arm=arm,observation=result,status=result['status'])
        if result['status'] not in ('proved','unknown'):row['failure_stage']='OBSERVATION'
    except (OSError,RuntimeError,ValueError,KeyError) as error:
        row.update(status='failed',failure_stage=stage,error=str(error))
    if time.perf_counter()-began>210:
        row.update(status='failed',failure_stage=stage,error='whole-trial deadline')
    row.update(started=marker.exists(),observation_started=(folder/'observation-started.json').exists(),
        end_to_end_ms=(time.perf_counter()-began)*1000)
    save(folder/'evaluation.json',row);return row
