"""Normal local editing/running support. No participant IDs, scoring or study logs."""
from pathlib import Path
import json
import subprocess
import tempfile

ROOT=Path(__file__).resolve().parents[1]
COMPILER=ROOT/'target/debug/ccl.exe'


def project_for(path):
    directory=Path(path).resolve().parent
    while True:
        manifest=directory/'ccl.toml'
        if manifest.is_file():return manifest
        if (directory/'.git').exists() or directory.parent==directory:return None
        directory=directory.parent


def source_position(source,byte_offset):
    raw=source.encode('utf-8');offset=min(max(0,byte_offset),len(raw))
    prefix=raw[:offset].decode('utf-8',errors='ignore')
    line=prefix.count('\n')+1
    column_text=prefix.rsplit('\n',1)[-1]
    # Tk uses UTF-16 indices on Windows; the visible diagnostic uses characters.
    tk_column=len(column_text.encode('utf-16-le'))//2
    display_column=len(column_text.lstrip('\ufeff') if line==1 else column_text)+1
    return dict(line=line,column=display_column,tk_index=f'{line}.{tk_column}')


def run_buffer(source,original=None,compiler=COMPILER):
    if not Path(compiler).is_file():raise RuntimeError('还没有构建编译器。请从“启动CCL.cmd”打开。')
    extension=Path(original).suffix.lower() if original else '.cclng'
    if extension not in ('.cclng','.ccl'):raise ValueError('请选择 .cclng 源码；.ccir 是 IR 文件。')
    project=project_for(original) if original else None
    scratch=ROOT/'target/playground';scratch.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='buffer-',dir=scratch) as directory:
        if not Path(directory).resolve().is_relative_to(scratch.resolve()):raise RuntimeError('invalid scratch path')
        path=Path(directory)/('buffer'+extension)
        path.write_bytes(source.encode('utf-8'))
        command=[str(compiler),'run',str(path),'--json']+(['--project',str(project)] if project else ['--no-project'])
        p=subprocess.run(command,capture_output=True,timeout=20,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        stdout=p.stdout.decode('utf-8',errors='replace');stderr=p.stderr.decode('utf-8',errors='replace')
        try:payload=json.loads(stdout)
        except json.JSONDecodeError:raise RuntimeError('编译器没有返回可读结果：\n'+stderr+stdout)
    diagnostic=payload.get('diagnostic') or payload.get('fault')
    external=None
    if diagnostic and payload.get('file') and Path(payload['file']).resolve()!=path.resolve():
        external=dict(file=payload['file'],position=None)
        try:
            text=Path(payload['file']).read_bytes().decode('utf-8')
            external['position']=source_position(text,diagnostic['span']['start'])
        except (OSError,UnicodeError):pass
    return dict(exit_code=p.returncode,payload=payload,diagnostic=diagnostic,
        position=source_position(source,diagnostic['span']['start']) if diagnostic and not external else None,
        external_diagnostic=external,
        source=source,original=str(original) if original else None)


def display_result(result):
    text='\n'.join(result['payload'].get('output') or [])
    if result['diagnostic']:
        d=result['diagnostic'];p=result['position']
        external=result['external_diagnostic']
        if external:
            location=''
            if external['position']:location=f' 第 {external["position"]["line"]} 行，第 {external["position"]["column"]} 列'
            text+=f'\n配置文件 {external["file"]}{location}：{d["message"]}\n错误编号：{d["code"]}\n请在该配置文件中修复；代码编辑框没有标错位置。'
        else:
            text+=f'\n第 {p["line"]} 行，第 {p["column"]} 列：{d["message"]}\n错误编号：{d["code"]}\n点击“定位错误”回到这一处。'
    elif result['exit_code']==0:text+='\n运行完成。可以修改上面的代码，再运行。'
    return text.lstrip('\n')
