"""Cargo-backed source-workspace entry. Identity records never decide cache reuse."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import uuid

ROOT=Path(__file__).resolve().parents[1]
SCHEMA='ccl.entry-build.v1'
ENTRY_FILES=['tools/entry_build.py','tools/launch_playground.py','tools/playground.ps1',
             'tools/cargo.ps1','tools/playground.py','tools/playground_model.py','tools/run_program.py','启动CCL.cmd']
BUILD_FILES=['Cargo.toml','Cargo.lock','rust-toolchain.toml','build.rs']
BUILD_DIRS=['compiler','runtime','locales','.cargo']
ENV_KEYS=['RUSTFLAGS','CARGO_ENCODED_RUSTFLAGS','CARGO_BUILD_TARGET','CARGO_TARGET_DIR',
          'CARGO_INCREMENTAL','RUSTUP_TOOLCHAIN','RUSTC','RUSTC_WRAPPER','RUSTC_WORKSPACE_WRAPPER']
NO_WINDOW=getattr(subprocess,'CREATE_NO_WINDOW',0)


class EntryError(RuntimeError):
    def __init__(self,code,message,receipt=None):
        super().__init__(message);self.code=code;self.receipt=receipt


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json(path,value):
    with Path(path).open('x',encoding='utf-8',newline='\n') as file:
        json.dump(value,file,ensure_ascii=False,indent=2);file.write('\n')


def git_identity(workspace,paths):
    def git(*args):return subprocess.check_output(['git','-C',str(workspace),*args],stderr=subprocess.PIPE,env=os.environ.copy(),creationflags=NO_WINDOW).decode('utf-8')
    try:
        if Path(git('rev-parse','--show-toplevel').strip()).resolve()!=workspace:return dict(available=False,reason='not a Git checkout root')
        status=git('status','--porcelain=v1','-z','--untracked-files=all','--',*paths)
        return dict(available=True,commit=git('rev-parse','HEAD').strip(),dirty=bool(status),status_porcelain_z=status)
    except (OSError,subprocess.CalledProcessError) as error:
        return dict(available=False,reason='Git identity unavailable; file digests remain recorded',
            command=getattr(error,'cmd',None),exit_code=getattr(error,'returncode',None),
            error=(getattr(error,'stderr',None) or str(error).encode()).decode('utf-8',errors='replace')[:3000])


def source_identity(workspace=ROOT):
    workspace=Path(workspace).resolve()
    files=[workspace/name for name in BUILD_FILES if (workspace/name).is_file()]
    files += [p for name in BUILD_DIRS for p in (workspace/name).rglob('*') if p.is_file() and '__pycache__' not in p.parts]
    build={p.relative_to(workspace).as_posix():sha(p) for p in sorted(files)}
    entry={name:sha(ROOT/name) for name in ENTRY_FILES}
    inventory=dict(build=build,entry=entry)
    digest=hashlib.sha256(json.dumps(inventory,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    return dict(inventory_sha256=digest,files=inventory,git=git_identity(workspace,BUILD_FILES+BUILD_DIRS),entry_git=git_identity(ROOT,ENTRY_FILES))


def build_env():
    env=os.environ.copy();env['RUSTUP_HOME']=str(ROOT/'.tools/rustup');env['CARGO_HOME']=str(ROOT/'.tools/cargo')
    env['PATH']=str(ROOT/'.tools/cargo/bin')+os.pathsep+env.get('PATH','')
    return env


def recorded_run(folder,name,command,cwd,env,timeout=None):
    metadata=dict(command=[str(x) for x in command],cwd=str(cwd),exit_code=None,timed_out=False)
    stdout=stderr=b'';process=None
    try:
        process=subprocess.run(metadata['command'],cwd=cwd,env=env,capture_output=True,timeout=timeout,creationflags=NO_WINDOW)
        stdout,stderr=process.stdout,process.stderr;metadata['exit_code']=process.returncode
    except subprocess.TimeoutExpired as error:
        stdout=error.stdout or b'';stderr=error.stderr or b'';metadata['timed_out']=True
    except OSError as error:metadata['start_error']=str(error);stderr=str(error).encode('utf-8')
    for stream,data in [('stdout',stdout),('stderr',stderr)]:
        path=folder/(name+'.'+stream+'.log')
        with path.open('xb') as file:file.write(data)
        metadata[stream+'_log']=path.name
    write_json(folder/(name+'.command.json'),metadata)
    return process,metadata


def prepare_build(workspace=ROOT,run_id=None,attempt_root=None):
    workspace=Path(workspace).resolve()
    run_id=run_id or datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S-')+uuid.uuid4().hex
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,79}',run_id):raise EntryError('E_ENTRY_BATCH','构建批次名须为单个ASCII名称。')
    folder=Path(attempt_root or workspace/'target/entry-build').resolve()/run_id
    try:folder.mkdir(parents=True,exist_ok=False)
    except FileExistsError:raise EntryError('E_ENTRY_BATCH','构建批次已存在，拒绝覆盖：'+str(folder))
    receipt=folder/'receipt.json'
    record=dict(schema=SCHEMA,workspace=str(workspace),attempt=run_id,status='failed',stage='source_before')
    try:
        env=build_env();record['source_before']=source_identity(workspace)
        record['environment_sha256']={key:hashlib.sha256(env[key].encode()).hexdigest() if key in env else None for key in ENV_KEYS}
        record['stage']='toolchain'
        powershell=shutil.which('powershell.exe')
        if not powershell:raise EntryError('E_ENTRY_TOOLCHAIN','未找到Windows PowerShell，未启动窗口。')
        cargo=[powershell,'-NoProfile','-File',ROOT/'tools/cargo.ps1']
        tools={}
        for name,command in [('cargo-version',[*cargo,'--version','--verbose']),('rustc-version',[ROOT/'.tools/cargo/bin/rustc.exe','--version','--verbose'])]:
            _,tools[name]=recorded_run(folder,name,command,workspace,env,15)
        gcc=shutil.which('gcc',path=env['PATH']);tools['gcc_path']=gcc
        if gcc:_,tools['gcc-version']=recorded_run(folder,'gcc-version',[gcc,'--version'],workspace,env,15)
        record['toolchain']=tools
        record['stage']='cargo_build'
        built,record['build']=recorded_run(folder,'cargo-build',
            [*cargo,'build','--locked','--bin','ccl','--message-format=json-render-diagnostics','--manifest-path',workspace/'Cargo.toml'],workspace,env)
        record['source_after']=source_identity(workspace)
        if built is None or built.returncode:
            code=record['build']['exit_code']
            raise EntryError('E_ENTRY_BUILD',f'CCL构建失败（退出状态 {code}），未启动窗口。请查看 {folder / "cargo-build.stderr.log"}')
        record['stage']='source_after'
        if record['source_before']['inventory_sha256']!=record['source_after']['inventory_sha256']:
            raise EntryError('E_ENTRY_SOURCE_CHANGED','构建期间源码输入变化，未启动窗口；请重新启动以构建新版本。')
        record['stage']='artifact'
        events=[json.loads(line) for line in built.stdout.decode('utf-8').splitlines() if line.strip()]
        artifacts=[e for e in events if e.get('reason')=='compiler-artifact' and e['target']['name']=='ccl' and 'bin' in e['target']['kind'] and e.get('executable')]
        if len(artifacts)!=1 or not any(e.get('reason')=='build-finished' and e.get('success') is True for e in events):
            raise EntryError('E_ENTRY_ARTIFACT','Cargo没有唯一报告本次成功构建的ccl产物，未启动窗口。')
        artifact=artifacts[0];executable=Path(artifact['executable']).resolve()
        if not executable.is_file():raise EntryError('E_ENTRY_ARTIFACT','Cargo报告的可执行文件不存在，未启动窗口。')
        record['stage']='snapshot'
        digest=sha(executable);destination=folder/'bin/ccl.exe';destination.parent.mkdir()
        with executable.open('rb') as src,destination.open('xb') as dest:shutil.copyfileobj(src,dest)
        if sha(destination)!=digest or sha(executable)!=digest:
            raise EntryError('E_ENTRY_ARTIFACT','构建产物复制时发生变化，未启动窗口。')
        record['binary']=dict(cargo_path=str(executable),snapshot_path=str(destination),sha256=digest,bytes=destination.stat().st_size,cargo_fresh=artifact.get('fresh'))
        record.update(status='built',stage='ready')
    except (EntryError,OSError,ValueError) as error:
        failure=error if isinstance(error,EntryError) else EntryError('E_ENTRY_BUILD',str(error))
        record['failure']=dict(code=failure.code,message=str(failure));write_json(receipt,record)
        failure.receipt=receipt;raise failure
    write_json(receipt,record)
    return receipt


def validate_receipt(path,workspace=ROOT):
    path=Path(path).resolve();workspace=Path(workspace).resolve()
    try:
        record=json.loads(path.read_text('utf-8'))
        if record['schema']!=SCHEMA or record['status']!='built' or record['build']['exit_code']!=0 or Path(record['workspace']).resolve()!=workspace:
            raise ValueError('记录不是当前工作区的成功构建')
        if record['source_before']['inventory_sha256']!=record['source_after']['inventory_sha256'] or source_identity(workspace)['inventory_sha256']!=record['source_after']['inventory_sha256']:
            raise ValueError('源码与该次构建不一致')
        compiler=Path(record['binary']['snapshot_path']).resolve()
        if compiler!=path.parent/'bin/ccl.exe' or sha(compiler)!=record['binary']['sha256']:
            raise ValueError('编译器副本身份不一致')
        return compiler,record
    except (OSError,ValueError,KeyError,TypeError) as error:
        raise EntryError('E_ENTRY_IDENTITY','构建记录校验失败，未运行CCL：'+str(error),path)


def spawn_gui(receipt,smoke_test=False):
    validate_receipt(receipt)
    folder=Path(receipt).parent
    python=sys.executable if smoke_test else shutil.which('pythonw.exe')
    if not python:raise EntryError('E_ENTRY_GUI','未找到pythonw.exe，未启动窗口。',receipt)
    command=[python,str(ROOT/'tools/playground.py'),'--build-receipt',str(receipt)]+(['--smoke-test'] if smoke_test else [])
    record=dict(command=command,process_started=False,gui_ready=None,smoke_test=smoke_test)
    try:
        with (folder/'gui.stdout.log').open('xb') as stdout,(folder/'gui.stderr.log').open('xb') as stderr:
            child=subprocess.Popen(command,cwd=ROOT,stdout=stdout,stderr=stderr,creationflags=NO_WINDOW)
        record.update(process_started=True,pid=child.pid)
        if smoke_test:
            record['exit_code']=child.wait(timeout=90)
            record['gui_ready']=(folder/'window-ready.json').is_file()
            if record['exit_code'] or not record['gui_ready']:raise EntryError('E_ENTRY_GUI','窗口定向检查失败，请查看该批次gui.stderr.log。',receipt)
    except (OSError,subprocess.TimeoutExpired,EntryError) as error:
        if isinstance(error,subprocess.TimeoutExpired):
            try:
                child.kill();record['terminated_gui_exit_code']=child.wait(timeout=5)
            except (OSError,subprocess.TimeoutExpired) as cleanup_error:record['cleanup_error']=str(cleanup_error)
        record['error']=str(error);write_json(folder/'launch.json',record)
        raise EntryError('E_ENTRY_GUI',str(error),receipt)
    write_json(folder/'launch.json',record)
    return record


def build_and_launch(workspace=ROOT,run_id=None,attempt_root=None,starter=None):
    receipt=prepare_build(workspace,run_id,attempt_root)
    return receipt,(starter or spawn_gui)(receipt)
