"""Single-writer immutable state/feedback journal. No reward or policy computation."""
from pathlib import Path
from contextlib import contextmanager
import hashlib
import json
import os
import time
import learning_wire as wire

class JournalError(RuntimeError):pass
class Interrupted(JournalError):pass

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def canonical(value):return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')
def digest(value):return hashlib.sha256(canonical(value)).hexdigest()
def durable(path,data):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
def save(path,value):durable(path,canonical(value)+b'\n')
def read(path):return json.loads(Path(path).read_text('utf-8'))

def freeze_identity(frozen,freeze_sha256):
    """Expected identity comes from the supplied freeze, never the target chain."""
    return dict(learner=frozen['artifacts']['learner']['identity'],
        observer=frozen['artifacts']['observer']['identity'],training_freeze_sha256=freeze_sha256)

@contextmanager
def lock(folder):
    if os.name!='nt':raise JournalError('this experiment validates Windows locking only')
    import msvcrt
    path=Path(folder)/'writer.lock';path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('a+b') as f:
        if f.seek(0,2)==0:f.write(b'0');f.flush()
        f.seek(0)
        try:msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
        except OSError as e:raise JournalError('single writer already held') from e
        try:yield
        finally:f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)

class Journal:
    def __init__(self,root,identity):self.root=Path(root);self.identity=identity;self._held=False
    @contextmanager
    def writer(self):
        with lock(self.root):
            if self._held:raise JournalError('writer reentry')
            self._held=True
            try:yield self
            finally:self._held=False
    def require_writer(self):
        if not self._held:raise JournalError('writer required')
    def initialize(self,state):
        self.require_writer()
        if (self.root/'identity.json').exists():raise JournalError('chain exists; refusing overwrite')
        if state[5]!=0:raise JournalError('initial state is not v0')
        save(self.root/'identity.json',self.identity)
        path=self.root/'states/000.txt';durable(path,wire.encode(wire.frame(310,state)))
        save(self.root/'commit-000.json',dict(version=0,state='states/000.txt',state_sha256=sha(path),parent=None,identity_digest=digest(self.identity)))
    def recover(self,verify_references=True):
        if read(self.root/'identity.json')!=self.identity:raise JournalError('source/config identity changed')
        commits=sorted(self.root.glob('commit-*.json'))
        if not commits:raise JournalError('no committed state')
        parent=None;state=None;records=[]
        for version,path in enumerate(commits):
            if path.name!=f'commit-{version:03}.json':raise JournalError('commit gap, branch or invalid name')
            c=read(path)
            if c['version']!=version or c['parent']!=parent or c['identity_digest']!=digest(self.identity):raise JournalError('commit parent/identity conflict')
            target=(self.root/c['state']).resolve()
            if not target.is_relative_to(self.root.resolve()) or sha(target)!=c['state_sha256']:raise JournalError('state corrupted')
            values=[int(v) for v in target.read_text('utf-8').splitlines()]
            if len(values)!=15 or values[:2]!=[310,13] or values[7]!=version or values[8]!=version:raise JournalError('state version/frame')
            state=values[2:]
            if version and verify_references:
                for ref in c['references']:
                    p=(self.root/ref['path']).resolve()
                    if not p.is_relative_to(self.root.resolve()) or sha(p)!=ref['sha256']:raise JournalError('committed event corrupted')
            parent=sha(path);records.append(c)
        return dict(state=state,version=len(commits)-1,commit_sha256=parent,records=records,complete=len(commits)==49)
    def current(self):
        self.require_writer()
        return self.recover(False)
    def pending(self):
        current=self.recover(False)['version']
        unresolved=[]
        for p in sorted((self.root/'transactions').glob('*/pending.json')):
            q=int(p.parent.name)
            if not (self.root/f'commit-{q:03}.json').exists():unresolved.append(p.parent)
        if len(unresolved)>1:raise JournalError('multiple pending transactions')
        if unresolved and int(unresolved[0].name)!=current+1:raise JournalError('pending transaction is not next')
        return unresolved[0] if unresolved else None
    def prepare(self,selection,task,selection_folder=None,deadline_ns=None):
        self.require_writer()
        current=self.current()
        if self.pending():raise JournalError('one pending transaction only')
        state=current['state'];d=wire.decision(selection)
        if selection['kind']!='result' or selection['header']!=wire.header(state) or selection['state']!=state:
            raise JournalError('selection does not refer to current parent')
        folder=self.root/'transactions'/f'{current["version"]+1:03}'
        folder.mkdir(parents=True,exist_ok=False)
        selection_files=[]
        if selection_folder is not None:
            for p in sorted(Path(selection_folder).rglob('*')):
                if p.is_file():selection_files.append(dict(path=p.relative_to(self.root).as_posix(),sha256=sha(p)))
        save(folder/'task.json',task);save(folder/'selection.json',selection)
        save(folder/'pending.json',dict(schema='ccl.learning.pending.v2',parent=current['commit_sha256'],state_sha256=current['records'][-1]['state_sha256'],selection_files=selection_files,
            task_source='task.json',task_sha256=sha(folder/'task.json'),selection_source='selection.json',selection_sha256=sha(folder/'selection.json'),
            decision=d,task_digest=digest(task),created_ns=time.time_ns(),deadline_ns=deadline_ns if deadline_ns is not None else time.time_ns()+210000000000))
        return folder
    def pending_sources(self,folder):
        """Bind the pending records to the actual committed parent before execution."""
        self.require_writer();folder=Path(folder).resolve();current=self.current()
        active=self.pending()
        if active is None or folder!=active.resolve():raise JournalError('pending is not current or already committed')
        p=read(folder/'pending.json')
        if p.get('schema')!='ccl.learning.pending.v2':raise JournalError('pending source snapshots required; no implicit legacy migration')
        if p['parent']!=current['commit_sha256']:raise JournalError('pending parent commit mismatch')
        if p['state_sha256']!=current['records'][-1]['state_sha256']:raise JournalError('pending parent state digest mismatch')
        for name in ['task','selection']:
            if p[name+'_source']!=name+'.json' or sha(folder/(name+'.json'))!=p[name+'_sha256']:
                raise JournalError(name+' source digest mismatch')
        task=read(folder/'task.json');selected=read(folder/'selection.json')
        if digest(task)!=p['task_digest']:raise JournalError('task digest differs from recorded source')
        if selected['kind']!='result' or selected['header']!=wire.header(current['state']) or selected['state']!=current['state'] or wire.decision(selected)!=p['decision']:
            raise JournalError('saved selection differs from committed parent or pending choice')
        sources=[]
        for ref in p['selection_files']:
            path=(self.root/ref['path']).resolve()
            if not path.is_relative_to(self.root.resolve()) or sha(path)!=ref['sha256']:raise JournalError('selection evidence changed')
            if path.name=='service.json':sources.append(path)
        if len(sources)!=1:raise JournalError('one recorded SELECT source required')
        source=read(sources[0])
        if not source['passed'] or source['identity']!=self.identity['learner'] or any(source['parsed'].get(m)!=selected for m in ['interpret','native']):
            raise JournalError('SELECT source identity or result mismatch')
        raw=wire.encode(wire.request(current['state']))
        if (sources[0].parent/'input.txt').read_bytes()!=raw or source['input_sha256']!=hashlib.sha256(raw).hexdigest():raise JournalError('SELECT source parent input mismatch')
        return current,p,selected,task
    def reject(self,stage,error,folder):
        """Append refusal evidence outside immutable transaction references."""
        attempts=[]
        for attempt in sorted(p for p in Path(folder).glob('apply-*') if p.is_dir()):
            path=attempt/'service.json'
            try:
                r=read(path);attempts.append(dict(path=str(path),sha256=sha(path),wall_ms=r.get('wall_ms'),
                    input_sha256=r.get('input_sha256'),executions={m:dict(steps=((e.get('payload') or {}).get('stats') or {}).get('steps'),wall_ms=e.get('wall_ms')) for m,e in r.get('executions',{}).items()}))
            except (OSError,ValueError,TypeError,AttributeError):attempts.append(dict(path=str(path),cost='unreadable; not reset to zero'))
        save(self.root/'rejections'/f'{time.time_ns()}.json',dict(stage=stage,reason=str(error),transaction=str(folder),
            expected_identity=self.identity,attempt_records=attempts,new_experience_version=False))
    def start(self,folder):
        self.require_writer();save(Path(folder)/'start-intent.json',dict(attempted_ns=time.time_ns()))
    def feedback(self,folder,values,receipt):
        self.require_writer();folder=Path(folder)
        if not (folder/'start-intent.json').exists():raise JournalError('no launch intent')
        save(folder/'launch-receipt.json',receipt['launch'])
        save(folder/'terminal-receipt.json',receipt)
        durable(folder/'feedback.txt',wire.encode(wire.frame(330,values)))
        before=self.current()['state'];selected=read(folder/'pending.json')['decision']
        durable(folder/'apply-input.txt',wire.encode(wire.request(before,2,1,selected,values)))
    def commit(self,folder,response,service_record,crash=None):
        self.require_writer();folder=Path(folder);current=self.current();p=read(folder/'pending.json')
        q=current['version']+1
        if folder!=self.pending() or p['parent']!=current['commit_sha256']:raise JournalError('stale parent or already committed')
        if not service_record['passed'] or response['kind']!='result' or response['header']!=wire.header(current['state'],2,1):raise JournalError('update execution not accepted')
        state=response['state']
        if len(state)!=13 or state[:5]!=current['state'][:5] or state[5:7]!=[q,q]:raise JournalError('candidate version/identity')
        attempts=folder/'commit-attempts';attempts.mkdir(exist_ok=True)
        index=len(list(attempts.glob('*.json')))
        record=attempts/f'{index:02}.json';save(record,service_record)
        candidate=self.root/'states'/f'{q:03}-{index:02}.txt';durable(candidate,wire.encode(wire.frame(310,state)))
        if crash=='candidate':raise Interrupted('injected after candidate, before commit')
        refs=[p for p in sorted(folder.rglob('*')) if p.is_file()]
        for ref in p['selection_files']:
            file=self.root/ref['path']
            if sha(file)!=ref['sha256']:raise JournalError('selection evidence changed')
            refs.append(file)
        references=[dict(path=p.relative_to(self.root).as_posix(),sha256=sha(p)) for p in refs]
        commit=dict(version=q,parent=current['commit_sha256'],state=candidate.relative_to(self.root).as_posix(),state_sha256=sha(candidate),
            identity_digest=digest(self.identity),references=references)
        temporary=self.root/f'commit-{q:03}-{index:02}.tmp';save(temporary,commit)
        destination=self.root/f'commit-{q:03}.json'
        if destination.exists():raise JournalError('unique commit exists')
        os.rename(temporary,destination)
        if crash=='published':raise Interrupted('injected after commit publication')
        return self.current()
