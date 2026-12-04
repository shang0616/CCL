"""Finite automatic lowering of freshly compiler-produced S0 Core IR to C.
No external IR execution interface. This is an experiment, not the official backend.
"""
from pathlib import Path
import argparse
import json
import subprocess

ROOT = Path(__file__).resolve().parents[3]
CTYPES = {"I64":"int64_t", "F64":"double", "Bool":"bool", "Unit":"uint8_t", "ArrayI64":"Ref"}


class Unsupported(ValueError):
    pass


def lower(p):
    if p["schema"] != "ccl.core.s0.v1" or len(p["functions"]) != 1 or p["entry"] != 0:
        raise Unsupported("one compiler-verified Unit main function only")
    f=p["functions"][0]
    if f["params"] or f["result"]!="Unit" or len(f["registers"])>2048 or len(f["slots"])>512 or len(f["blocks"])>256:
        raise Unsupported("unsupported signature or experimental IR size")
    registers=f["registers"]; slots=f["slots"]
    lines=['/* AUTOMATIC Core IR subset lowering; runtime helpers are handwritten. */','#include "runtime.h"','static void entry(Context *c) {']
    arrays=[]
    for prefix,values in [("r",registers),("s",slots)]:
        for i,v in enumerate(values):
            ty=v["ty"]
            if ty not in CTYPES: raise Unsupported("unsupported type: "+ty)
            name=prefix+str(i)
            lines.append(f'    {CTYPES[ty]} {name} = '+('{NULL,false};' if ty=="ArrayI64" else '0;'))
            if ty=="ArrayI64": arrays.append(name)
    lines.append('    goto b0;')
    def emit(s): lines.append('    '+s)
    def assign(dst,expr):
        emit(f'put_ref(c,&r{dst},{expr});' if registers[dst]["ty"]=="ArrayI64" else f'r{dst} = {expr};')
    def guard(): emit('if(c->fault) goto cleanup;')
    def clear(names):
        if names: emit('clear_refs(c,(Ref*[]){'+','.join('&'+n for n in names)+'},'+str(len(names))+');')
    for b,block in enumerate(f["blocks"]):
        lines.append(f'b{b}: ;')
        for instruction in block["instructions"]:
            span=instruction["span"]
            emit(f'c->span_start={int(span["start"])}; c->span_end={int(span["end"])}; if(!tick(c)) goto cleanup;')
            op=instruction["op"]
            name,v=next(iter(op.items()))
            if name=="Constant":
                literal=v["value"]; dst=v["dst"]
                if literal=="Unit": assign(dst,'0')
                else:
                    tag,value=next(iter(literal.items()))
                    if tag=="I64": assign(dst,f'from_i64_bits(UINT64_C({int(value) % (1<<64)}))')
                    elif tag=="F64Bits": assign(dst,f'from_f64_bits(UINT64_C({int(value)}))')
                    elif tag=="Bool": assign(dst,'true' if value else 'false')
                    else: raise Unsupported("literal outside native subset")
            elif name=="Load":
                src='s'+str(v["slot"])
                expr=('move_ref(&'+src+')' if v["mode"]=="Take" else 'borrow_ref('+src+')') if registers[v["dst"]]["ty"]=="ArrayI64" else src
                assign(v["dst"],expr)
            elif name=="Store":
                emit(f'put_ref(c,&s{v["slot"]},move_ref(&r{v["src"]}));' if slots[v["slot"]]["ty"]=="ArrayI64" else f's{v["slot"]}=r{v["src"]};')
            elif name=="Array":
                dst=v["dst"]; assign(dst,f'allocate_ref(c,{len(v["items"])})'); guard()
                for i,r in enumerate(v["items"]): emit(f'if(!tick(c)) goto cleanup; r{dst}.buffer->data[{i}]=r{r};')
            elif name=="Range":
                d,a,z=v["dst"],v["start"],v["end"]
                assign(d,f'allocate_ref(c,r{a}>=r{z} ? 0 : (uint64_t)r{z}-(uint64_t)r{a})'); guard()
                emit(f'for(size_t i=0;i<r{d}.buffer->len;++i) {{ if(!tick(c)) goto cleanup; r{d}.buffer->data[i]=from_i64_bits((uint64_t)r{a}+i); }}')
            elif name=="Unary":
                d,a,o=v["dst"],v["value"],v["operator"]
                if o=="not": assign(d,f'!r{a}')
                elif o=="-": assign(d,f'sub_i64(c,0,r{a})' if registers[d]["ty"]=="I64" else f'-r{a}')
                else: raise Unsupported("unary")
            elif name=="Binary":
                d,a,z,o=v["dst"],v["left"],v["right"],v["operator"]
                if o not in ['+','-','*','/','%','==','!=','<','<=','>','>=']: raise Unsupported("binary")
                if o in ['==','!=','<','<=','>','>=']: expr=f'r{a} {o} r{z}'
                elif registers[a]["ty"]=="I64":
                    fn={'+':'add_i64','-':'sub_i64','*':'mul_i64','/':'div_i64','%':'div_i64'}[o]
                    expr=f'{fn}(c,r{a},r{z}'+(',true)' if o=='%' else ',false)' if o=='/' else ')')
                elif o=='%': expr=f'fmod(r{a},r{z})'
                else: expr=f'r{a} {o} r{z}'
                assign(d,expr)
            elif name=="Call":
                target=v["target"]
                if 'Builtin' not in target: raise Unsupported("user calls not supported")
                fn=target['Builtin']; a=v['args']; d=v['dst']
                if fn=='core.array.len': assign(d,f'(int64_t)r{a[0]}.buffer->len')
                elif fn=='core.array.sum': assign(d,f'sum_ref(c,r{a[0]})')
                elif fn=='core.array.get': assign(d,f'get_i64(c,r{a[0]},r{a[1]})')
                elif fn=='core.array.set': emit(f'set_i64(c,r{a[0]},r{a[1]},r{a[2]});')
                elif fn=='core.array.clone': assign(d,f'clone_ref(c,r{a[0]})')
                elif fn=='core.io.print':
                    ty=registers[a[0]]['ty']
                    if ty=='I64': emit(f'print_i64(c,r{a[0]});')
                    elif ty=='Bool': emit(f'print_bool(c,r{a[0]});')
                    elif ty=='Unit': emit('append_line(c,"()");')
                    else: raise Unsupported("print supports I64/Bool/Unit; numeric F64 tested via comparisons")
                else: raise Unsupported("builtin outside subset: "+fn)
                for r in a:
                    if registers[r]['ty']=='ArrayI64': emit(f'drop_ref(c,&r{r});')
            elif name=="Drop":
                if registers[v['reg']]['ty']=='ArrayI64': emit(f'drop_ref(c,&r{v["reg"]});')
            elif name=="Clear": clear(['s'+str(s) for s in v['slots'] if slots[s]['ty']=='ArrayI64'])
            else: raise Unsupported("operation outside subset: "+name)
            guard()
        emit('c->span_start=0; c->span_end=0; if(!tick(c)) goto cleanup;')
        term=block['terminator']
        if term=='Unreachable': emit('fail(c,"E_IR_RUNTIME"); goto cleanup;')
        elif 'Jump' in term: emit(f'goto b{term["Jump"]};')
        elif 'Branch' in term:
            v=term['Branch']; emit(f'if(r{v["condition"]}) goto b{v["yes"]}; else goto b{v["no"]};')
        elif 'Return' in term:
            if term['Return'] is not None: raise Unsupported("Unit return only")
            emit('goto cleanup;')
        else: raise Unsupported("terminator")
    lines.append('cleanup: ;'); clear(arrays); lines += ['}',
        'int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;',
        'fesetround(FE_TONEAREST); double start=now_ns(); entry(&c); double elapsed=now_ns()-start;',
        'emit_result(&c,elapsed); return c.fault ? 1 : 0; }']
    return '\n'.join(lines)+'\n'


def compile_source(source, compiler):
    result=subprocess.run([str(compiler),'emit-ir',str(source)],capture_output=True,encoding='utf-8',timeout=30)
    if result.returncode: raise Unsupported('CCL compilation failed: '+result.stderr+result.stdout)
    return json.loads(result.stdout)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--compiler',type=Path,default=ROOT/'target/release/ccl.exe')
    args=parser.parse_args()
    try:
        generated=lower(compile_source(args.source,args.compiler))
        with args.output.open('x',encoding='utf-8') as stream: stream.write(generated)
    except (Unsupported,OSError) as e:
        print('E_NATIVE_SUBSET:',e)
        raise SystemExit(1)
