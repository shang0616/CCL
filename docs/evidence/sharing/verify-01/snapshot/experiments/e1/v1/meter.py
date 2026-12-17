"""Windows x64 Job Object: wrapper + all serial child processes."""
import ctypes as c
import struct
import time
from ctypes import wintypes as w

def bind(name,ret,*args):
    api=getattr(c.WinDLL('kernel32',use_last_error=True),name)
    api.argtypes=args
    api.restype=ret
    return api

H=w.HANDLE
P=c.c_void_p
D=w.DWORD
def check(value):
    if not value:
        raise c.WinError(c.get_last_error())
    return value

class Meter:
    def __init__(self):
        self.start=time.perf_counter()
        if c.sizeof(P)!=8:
            raise RuntimeError('x64 Python required')
        self.h=check(bind('CreateJobObjectW',H,P,P)(None,None))
        self.query=bind('QueryInformationJobObject',w.BOOL,H,D,P,D,P)
        buf=c.create_string_buffer(144)
        struct.pack_into('<I',buf,16,0x200)  # JOB_OBJECT_LIMIT_JOB_MEMORY
        struct.pack_into('<Q',buf,120,512*1024**2)
        check(bind('SetInformationJobObject',w.BOOL,H,D,P,D)(self.h,9,buf,144))
        check(bind('AssignProcessToJobObject',w.BOOL,H,H)(self.h,bind('GetCurrentProcess',H)()))

    def sample(self):
        buf=c.create_string_buffer(144)
        check(self.query(self.h,1,buf,48,None))
        cpu=sum(struct.unpack_from('<qq',buf))/1e7
        check(self.query(self.h,9,buf,144,None))
        peak=struct.unpack_from('<Q',buf,136)[0]
        return dict(cpu=cpu,wall=time.perf_counter()-self.start,peak_commit=peak)
