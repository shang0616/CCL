"""Observation side only. No formulas from the grader."""
from struct import pack_into,error
from operations import relay
from extra import offset

def action(task,x):
    a,b,c=x
    try:
        if task=='offset':
            v=offset(a,b,c)
        elif task=='shorts':
            block=bytearray(b)
            pack_into(f'<{a}H',block,c,*range(a))
            v=block
        elif task=='second':
            v=range(a,b,c)[1]
        elif task=='relay':
            v=relay(a,b,c)
        else:
            raise ValueError('unknown action')
    except (ValueError,IndexError,error) as exc:
        return [0,type(exc).__name__,str(exc)]
    return [1,type(v).__name__,v if type(v)==int else len(v)]
