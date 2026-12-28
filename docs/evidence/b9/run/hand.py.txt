"""Preflight on a single fixed two-slot fixture. Never part of the object writer."""
from argparse import ArgumentParser
import struct
from common import FILES, history, manifest, check, need, phase, write, options


def fixture(pair):
    (a,x),(b,y)=pair
    need((a,b)==('alpha','beta') and len(x)==len(y)==15,'fixture')
    header=struct.pack('<HHIIIHH',0x8664,1,0,92,2,0,0)
    section=struct.pack('<8sIIIIIIHHI',b'.text',0,0,32,60,0,0,0,0,0x60500020)
    code=x+b'\x90'+y+b'\x90'
    labels=struct.pack('<8sIhHBB8sIhHBBI',b'alpha',0,1,0,2,0,b'beta',16,1,0,2,0,4)
    return header+section+code+labels


def rejected(blob,pair):
    try:
        check(blob,pair)
    except ValueError as exc:
        return str(exc)
    raise ValueError('accepted bad binding')


def prepare(folder,batch):
    pair=manifest('base',history())
    blob=fixture(pair)
    correct=check(blob,pair)
    need(len(blob)==132 and correct['offsets']==dict(alpha=0,beta=16),'layout')
    swap=bytearray(blob)
    swap[100],swap[118]=swap[118],swap[100]
    reversed_table=blob[:92]+blob[110:128]+blob[92:110]+blob[128:]
    need(check(reversed_table,pair)==correct,'innocent order change')
    why=rejected(bytes(swap),pair)
    versions={k:batch.call('version/'+k,k,['--version']).decode().splitlines()[0] for k in batch.tools}
    for key,obj in [('hand',blob),('swap',bytes(swap))]:
        text=batch.llvm(key,obj)
        need(b'alpha' in text and b'beta' in text and b'.text' in text,key)
    write(folder/'result.json',dict(identity=correct,swap=why,versions=versions))
    batch.call('syntax','s0',['check','coff.cclng','--no-project','--json'])


if __name__=='__main__':
    args,base=options(ArgumentParser())
    with phase(base,'hand',1,FILES,args.ccl.resolve(strict=True)) as job:
        prepare(*job)
