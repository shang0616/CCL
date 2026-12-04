"""Subprocess wall time and Windows peak working set, without timing inference."""
import ctypes
from ctypes import wintypes
import json
import os
from pathlib import Path
import subprocess
import time


def run(command, cwd, timeout=60, env=None):
    start=time.perf_counter_ns()
    p=subprocess.Popen([str(x) for x in command],cwd=cwd,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    try:
        stdout,stderr=p.communicate(timeout=timeout)
        timed_out=False
    except subprocess.TimeoutExpired:
        p.kill();stdout,stderr=p.communicate();timed_out=True
    elapsed=(time.perf_counter_ns()-start)/1e6
    peak=None
    if os.name=='nt':
        class Counters(ctypes.Structure):
            _fields_=[('cb',wintypes.DWORD),('PageFaultCount',wintypes.DWORD)]+[(name,ctypes.c_size_t) for name in ['PeakWorkingSetSize','WorkingSetSize','QuotaPeakPagedPoolUsage','QuotaPagedPoolUsage','QuotaPeakNonPagedPoolUsage','QuotaNonPagedPoolUsage','PagefileUsage','PeakPagefileUsage']]
        counters=Counters();counters.cb=ctypes.sizeof(counters)
        get=ctypes.windll.psapi.GetProcessMemoryInfo
        get.argtypes=[wintypes.HANDLE,ctypes.POINTER(Counters),wintypes.DWORD]
        get.restype=wintypes.BOOL
        if get(wintypes.HANDLE(int(p._handle)),ctypes.byref(counters),counters.cb): peak=counters.PeakWorkingSetSize
    return dict(command=[str(x) for x in command],exit_code=p.returncode,timed_out=timed_out,
                wall_ms=elapsed,peak_working_set_bytes=peak,stdout=stdout.decode('utf-8',errors='replace'),stderr=stderr.decode('utf-8',errors='replace'))


def save_record(folder,name,record):
    folder=Path(folder);folder.mkdir(parents=True,exist_ok=True)
    result={k:v for k,v in record.items() if k not in ['stdout','stderr']}
    for stream in ['stdout','stderr']:
        path=folder/(name+'.'+stream+'.log')
        path.write_text(record[stream],encoding='utf-8')
        try:
            display=path.relative_to(Path(__file__).resolve().parents[1])
        except ValueError:
            display=path
        result[stream+'_log']=str(display).replace('\\','/')
    return result
