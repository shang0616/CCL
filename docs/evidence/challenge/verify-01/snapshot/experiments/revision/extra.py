"""Adapters added after the two-operation development check. Never loaded by development."""
from operations import transfer,access,pair
from struct import pack_into,error

def fit12_and_index13(a,b,c):
    return transfer(a,b),access(a,c)

def fit12_and_pair13(a,b,c):
    return transfer(a,b),pair(a,c)

def fit12_and_index32(a,b,c):
    return transfer(a,b)[c]

def pair12(a,b,c):
    return pair(a,b)

def fit13(a,b,c):
    return transfer(a,c)

def fit12_or_fit13(a,b,c):
    try:
        return transfer(a,b)
    except ValueError:
        return transfer(a,c)

additional=[fit12_and_index13,fit12_and_pair13,fit12_and_index32,pair12,fit13,fit12_or_fit13]

def offset(a,b,c):
    block=bytearray(b)
    try:
        pack_into(str(a)+'s',block,c,b'x'*a)
    except error as exc:
        raise ValueError(str(exc)) from exc
    return bytes(block)
