"""Independent expression semantics and byte-level linkage. No CCL code generation for the candidate."""
import ast
import operator
import re

from experiments.b18.link import need


def parse(raw,name):
    head, = re.finditer(rb'^fn '+name.encode()+rb'\(([a-z]+): Array<I64>((?:, [a-z]+: I64){1,3})\) -> I64:\n    return ([a-z0-9 +*()\[\]-]+)\n',raw,re.M)
    names = [head[1].decode(),*re.findall(r', ([a-z]+):',head[2].decode())]
    need(len(set(names))==len(names) and all(0<len(n)<=16 for n in names),'signature')
    need(len(re.findall(rb'^fn '+name.encode()+rb'\(',raw,re.M))==1 and
         not raw[head.end():].lstrip(b'\n').startswith(b' '),'function boundary')
    expression = re.sub(r'[a-z]+',r'_\g<0>',head[3].decode().strip())
    return names,ast.parse(expression,mode='eval').body,head.span(3)


def oracle(raw,name,scalars=None,data=None):
    names,tree,_ = parse(raw,name)
    arity = len(names)-1
    need(scalars is None or arity==len(scalars),'argument count')
    table,reads = [],[]
    def visit(node):
        match node:
            case ast.Constant(value=v) if type(v) is int and 0<=v<100000000:
                op,arg,value = 0,v,v
            case ast.Name(id=n):
                slot = names[1:].index(n[1:])
                op,arg,value = 1,slot,0 if scalars is None else scalars[slot]
            case ast.Subscript(value=ast.Name(id=n),slice=idx) if n=='_'+names[0]:
                pos = visit(idx)
                op,arg,value = 2,0,0
                if scalars is not None:
                    reads.append(pos)
                    if pos<0 or pos>=len(data):
                        raise IndexError
                    value = data[pos]
            case ast.BinOp(left=a,op=kind,right=b):
                op,fn = {ast.Add:(3,operator.add),ast.Sub:(4,operator.sub),ast.Mult:(5,operator.mul)}[type(kind)]
                value,arg = fn(visit(a),visit(b)),0
            case _:
                raise ValueError('not an ordered read expression')
        if scalars is not None and not -(2**63)<=value<2**63:
            raise OverflowError
        table.extend((op,arg))
        return value
    try:
        result = visit(tree)
    except (IndexError,OverflowError) as err:
        if scalars is None:
            raise
        return ('E_BOUNDS' if isinstance(err,IndexError) else 'E_OVERFLOW'),reads,len(table)//2+1
    return [2,arity,len(table)//2,*table] if scalars is None else (result,reads,len(table)//2)


def binding(src,name,code,receipt):
    if receipt!=(src,name,tuple(code)):
        return 'source'
    if oracle(src,name)!=code:
        return 'translation'
    return 'allow'


def whole(src,name,code,lib,image,receipt):
    # Compare the unchanged regions separately. In the hole, require the
    # complete call, with the declared parameters, in their original order.
    gate = binding(src,name,code,receipt)
    if gate!='allow':
        return gate
    names,_,(lo,hi) = parse(src,name)
    if not image.startswith(src[:lo]) or not image.endswith(b'\n'+lib):
        return 'outer'
    end = len(image)-len(lib)-1
    cut = end-len(src)+hi
    if cut<=lo or image[cut:end]!=src[hi:]:
        return 'outer'
    want = 'readop(['+','.join(map(str,code))+'],'+names[0]+',['+','.join(names[1:])+'])'
    if image[lo:cut]!=want.encode() or image.count(b'readop(')!=2:
        return 'binding'
    return 'allow'
