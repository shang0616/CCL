"""Small in-memory actions. Return either a concrete product or an exception."""
def transfer(n,size):
    target=bytearray(size)
    memoryview(target)[:n]=bytes([7])*n
    return bytes(target)

def access(i,n):
    return bytes(n)[i]

def pair(a,b):
    return tuple(zip(bytes(a),bytes(b),strict=True))

def relay(a,b,c):
    block=transfer(a,b)
    return transfer(len(block),c)

def at(a,b,c):
    return access(a,b)

def perform(fn,x):
    try:
        value=fn(*x)
    except (IndexError,ValueError) as e:
        return [0,type(e).__name__,str(e)]
    return [1,type(value).__name__,repr(value)]
