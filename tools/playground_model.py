"""Normal local editing/running support. No participant IDs, scoring or study logs."""
from pathlib import Path
from functools import lru_cache
import importlib.util
import json
import os
import shutil
import subprocess
import tempfile

ROOT=Path(__file__).resolve().parents[1]
COMPILER=ROOT/'target/debug/ccl.exe'
NATIVE_FAULT_MESSAGES={
    'E_OVERFLOW':'整数运算结果超出I64范围。',
    'E_DIV_ZERO':'整数除数不能为0。',
    'E_BOUNDS':'数组下标超出范围；第一项的下标是0。',
    'E_QUOTA':'数组数据超过CCL配额。',
    'E_ALLOC':'检测到数组内存分配失败。',
    'E_STEPS':'程序已耗尽执行步数预算。',
    'E_DEPTH':'函数调用已耗尽深度预算。',
    'E_LIMIT_CONFIG':'当前执行预算配置超出S0实现边界。',
    'E_OUTPUT':'输出超过本次输出预算。',
    'E_IR_RUNTIME':'本机实验运行时遇到内部错误。',
    'E_INPUT_UNBOUND':'没有绑定输入文件；请先选择数据文件。',
    'E_INPUT_IO':'无法读取绑定的普通数据文件。',
    'E_INPUT_BYTES':'输入超过1048576字节上限。',
    'E_INPUT_ELEMENTS':'输入超过10000个元素上限。',
    'E_INPUT_ENCODING':'数据文件不是有效UTF-8。',
    'E_INPUT_EMPTY':'没有可统计的数据。',
    'E_INPUT_LINE':'数据行须为一个十进制整数，不能留空或含其他内容。',
    'E_INPUT_RANGE':'数据整数超出I64范围。',
}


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


def runtime_flags(input_path=None,limits=None):
    flags=['--input',str(Path(input_path).resolve())] if input_path is not None else []
    for name,value in (limits or {}).items():
        if name not in ('steps','quota_bytes','depth','output_bytes','fail_allocation') or not isinstance(value,int) or value<0:raise ValueError('无效运行预算：'+name)
        flags += ['--'+name.replace('_','-'),str(value)]
    return flags


def _run_interpreted(source,original=None,compiler=COMPILER,input_path=None,limits=None):
    extension=Path(original).suffix.lower() if original else '.cclng'
    if extension not in ('.cclng','.ccl'):raise ValueError('请选择 .cclng 源码；.ccir 是 IR 文件。')
    project=project_for(original) if original else None
    scratch=ROOT/'target/playground';scratch.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='buffer-',dir=scratch) as directory:
        if not Path(directory).resolve().is_relative_to(scratch.resolve()):raise RuntimeError('invalid scratch path')
        path=Path(directory)/('buffer'+extension)
        def failure(message):return failure_result(source,original,path,'interpret','E_COMPILER',message)
        if not Path(compiler).is_file():return failure('还没有构建CCL编译器；请从“启动CCL.cmd”打开。')
        path.write_bytes(source.encode('utf-8'))
        command=[str(compiler),'run',str(path),'--json']+(['--project',str(project)] if project else ['--no-project'])+runtime_flags(input_path,limits)
        try:p=subprocess.run(command,capture_output=True,timeout=20,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        except (OSError,subprocess.TimeoutExpired) as e:return failure('CCL解释执行未完成：'+str(e))
        try:payload=json.loads(p.stdout.decode('utf-8'))
        except (UnicodeError,json.JSONDecodeError):return failure(compiler_response_message(p,'解释执行'))
    return finish_result(source,original,path,payload,p.returncode,'interpret')


def finish_result(source,original,path,payload,exit_code,mode):
    diagnostic=payload.get('diagnostic') or payload.get('fault')
    external=None
    if diagnostic and payload.get('file') and Path(payload['file']).resolve()!=path.resolve():
        external=dict(file=payload['file'],position=None)
        try:
            text=Path(payload['file']).read_bytes().decode('utf-8')
            external['position']=source_position(text,diagnostic['span']['start'])
        except (OSError,UnicodeError):pass
    return dict(exit_code=exit_code,payload=payload,diagnostic=diagnostic,mode=mode,
        position=source_position(source,diagnostic['span']['start']) if diagnostic and diagnostic.get('span') and not external else None,
        external_diagnostic=external,
        source=source,original=str(original) if original else None)


def failure_result(source,original,path,mode,code,message,span=None,function=None):
    payload=dict(output=[],diagnostic=dict(code=code,message=message,span=span,trace=[],function=function))
    return finish_result(source,original,path,payload,1,mode)


def compiler_response_message(process,stage):
    detail=(process.stderr.decode('utf-8',errors='replace')+'\n'+process.stdout.decode('utf-8',errors='replace')).strip()
    return f'CCL{stage}没有返回可读结果（退出状态 {process.returncode}）。'+('\n'+detail[:3000] if detail else '')


@lru_cache(maxsize=1)
def native_emitter():
    path=ROOT/'experiments/native-core/v2/emit_c.py'
    spec=importlib.util.spec_from_file_location('ccl_playground_native_v2',path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module


def _native_in_directory(source,original,compiler,directory,input_path=None,limits=None):
    extension=Path(original).suffix.lower() if original else '.cclng'
    if extension not in ('.cclng','.ccl'):raise ValueError('请选择 .cclng 源码；.ccir 是 IR 文件。')
    path=directory/('buffer'+extension);path.write_bytes(source.encode('utf-8'))
    project=project_for(original) if original else None
    flags=['--project',str(project)] if project else ['--no-project']
    def failure(code,message,span=None,function=None):
        return failure_result(source,original,path,'native',code,message,span,function)
    def invoke(name,command,timeout):
        p=subprocess.run([str(x) for x in command],capture_output=True,timeout=timeout,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        (directory/(name+'.stdout.log')).write_bytes(p.stdout);(directory/(name+'.stderr.log')).write_bytes(p.stderr)
        return p
    if not Path(compiler).is_file():return failure('E_COMPILER','还没有构建CCL编译器；请从“启动CCL.cmd”打开。')
    try:compiled=invoke('emit-ir',[compiler,'emit-ir',path,'--json',*flags],20)
    except (OSError,subprocess.TimeoutExpired) as e:return failure('E_COMPILER','CCL前端未完成：'+str(e))
    try:program=json.loads(compiled.stdout.decode('utf-8'))
    except (UnicodeError,json.JSONDecodeError):return failure('E_COMPILER',compiler_response_message(compiled,'前端'))
    if compiled.returncode:return finish_result(source,original,path,program,compiled.returncode,'native')
    (directory/'program.ccir').write_bytes(compiled.stdout)
    emitter=native_emitter()
    try:generated=emitter.lower(program)  # Existing v2 default remains eager.
    except emitter.Unsupported as e:return failure('E_NATIVE_SUBSET',str(e),e.span,e.function)
    cpath=directory/'program.c';cpath.write_bytes(generated.encode('utf-8'))
    gcc=shutil.which('gcc')
    if not gcc:return failure('E_NATIVE_TOOLCHAIN','未找到GCC，未执行程序。本机运行需要现有GCC工具链；也可显式选择“解释运行”。')
    exe=directory/('program.exe' if os.name=='nt' else 'program')
    try:built=invoke('gcc',[gcc,*emitter.flags_for(program),'-I',ROOT/'experiments/native-core/v2',cpath,'-o',exe,'-lm'],60)
    except (OSError,subprocess.TimeoutExpired) as e:return failure('E_NATIVE_BUILD','本机编译未完成：'+str(e))
    if built.returncode:
        detail=built.stderr.decode('utf-8',errors='replace')[:3000]
        return failure('E_NATIVE_BUILD','GCC本机编译失败，未执行程序。\n'+detail)
    try:executed=invoke('native',[exe,*runtime_flags(input_path if emitter.uses_input(program) else None,limits)],20)
    except (OSError,subprocess.TimeoutExpired) as e:return failure('E_NATIVE_RUN','本机程序未正常完成：'+str(e))
    try:outcome=json.loads(executed.stdout.decode('utf-8'))
    except (UnicodeError,json.JSONDecodeError):return failure('E_NATIVE_RUN',f'本机程序没有返回有效结果（退出状态 {executed.returncode}）。')
    if outcome.get('fault'):
        fault=outcome['fault'];fault.setdefault('message',NATIVE_FAULT_MESSAGES.get(fault.get('code'),'本机执行发生受控错误。'))
    return finish_result(source,original,path,outcome,executed.returncode,'native')


def run_buffer(source,original=None,compiler=COMPILER,mode='interpret',artifact_dir=None,input_path=None,limits=None):
    if mode=='interpret':return _run_interpreted(source,original,compiler,input_path,limits)
    if mode!='native':raise ValueError('执行方式只能是 interpret 或 native。')
    if artifact_dir is not None:
        directory=Path(artifact_dir).resolve();directory.mkdir(parents=True,exist_ok=False)
        return _native_in_directory(source,original,compiler,directory,input_path,limits)
    scratch=ROOT/'target/playground';scratch.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='native-',dir=scratch) as folder:
        directory=Path(folder).resolve()
        if not directory.is_relative_to(scratch.resolve()):raise RuntimeError('invalid scratch path')
        return _native_in_directory(source,original,compiler,directory,input_path,limits)


def display_result(result):
    label='本机运行（有限子集，实验）' if result.get('mode')=='native' else '解释执行'
    text='执行方式：'+label+'\n'+'\n'.join(result['payload'].get('output') or [])
    if result['diagnostic']:
        d=result['diagnostic'];p=result['position']
        external=result['external_diagnostic']
        data=d.get('input') or {}
        if data.get('file'):
            text+='\n数据文件 '+data['file']
            if data.get('line') is not None:text+=' 第 '+str(data['line'])+' 行'
            text+='（数据位置，独立于下方CCL源码位置）'
        if d.get('function') and not external:text+=f'\n函数“{d["function"]}”'
        if external:
            location=''
            if external['position']:location=f' 第 {external["position"]["line"]} 行，第 {external["position"]["column"]} 列'
            text+=f'\n配置文件 {external["file"]}{location}：{d["message"]}\n错误编号：{d["code"]}\n请在该配置文件中修复；代码编辑框没有标错位置。'
        elif p:
            text+=f'\n第 {p["line"]} 行，第 {p["column"]} 列：{d["message"]}\n错误编号：{d["code"]}\n点击“定位错误”回到这一处。'
        else:text+=f'\n{d["message"]}\n错误编号：{d["code"]}'
    elif result['exit_code']==0:text+='\n运行完成。可以修改上面的代码，再运行。'
    return text.lstrip('\n')
