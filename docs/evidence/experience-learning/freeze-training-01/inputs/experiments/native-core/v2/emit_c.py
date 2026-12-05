"""Finite automatic lowering of freshly compiler-produced S0 Core IR to C.
No external IR execution interface. This is an experiment, not the official backend.
"""
from pathlib import Path
import argparse
import json
import os
import subprocess

ROOT = Path(__file__).resolve().parents[3]
CTYPES = {"I64":"int64_t", "F64":"double", "Bool":"bool", "Unit":"uint8_t", "ArrayI64":"Ref"}
STRICT_C_FLAGS = ['-std=c11','-O2','-fno-fast-math','-ffp-contract=off','-fexcess-precision=standard'] + (['-Wl,--stack,8388608'] if os.name=='nt' else [])


class Unsupported(ValueError):
    def __init__(self,message,span=None,function=None):
        super().__init__(message)
        self.span=span
        self.function=function


def uses_input(p):
    return any(ins['op'].get('Call',{}).get('target',{}).get('Builtin')=='core.input.read_i64'
        for f in p['functions'] for block in f['blocks'] for ins in block['instructions'])


def flags_for(p):
    return STRICT_C_FLAGS + (['-municode'] if os.name=='nt' and uses_input(p) else [])


def lower(p, span_strategy="eager"):
    if p["schema"] != "ccl.core.s0.v1" or not 0 < len(p["functions"]) <= 256:
        raise Unsupported("compiler-verified S0 functions only")
    if span_strategy not in ("eager", "cold"):
        raise Unsupported("span strategy must be eager or cold")
    entry=p["functions"][p["entry"]]
    if entry["params"] or entry["result"] != "Unit":
        raise Unsupported("entry must be () -> Unit")
    def signature(index, f):
        args=[f'{CTYPES[f["slots"][s]["ty"]]} a{i}' for i,s in enumerate(f["params"])]
        return f'static bool fn{index}(Context *c, size_t depth, size_t site_start, size_t site_end, {CTYPES[f["result"]]} *result'+('' if not args else ', '+', '.join(args))+')'
    for f in p["functions"]:
        if f["result"] not in CTYPES or any(v["ty"] not in CTYPES for v in f["slots"]+f["registers"]):
            anchor=next((ins['span'] for block in f['blocks'] for ins in block['instructions'] if 'Constant' in ins['op'] and isinstance(ins['op']['Constant']['value'],dict) and 'Text' in ins['op']['Constant']['value']),None)
            raise Unsupported("当前本机子集不支持文本值；supported types: I64/F64/Bool/Unit/ArrayI64; no Text。可显式选择解释运行。",anchor,f['display'])
        if len(f["registers"])>512 or len(f["slots"])>128 or len(f["blocks"])>256:
            anchor=next((ins['span'] for block in f['blocks'] for ins in block['instructions']),None)
            raise Unsupported("experimental per-function size limit (512 registers/128 slots/256 blocks)；当前函数超出本机实验规模。",anchor,f['display'])
    bound=uses_input(p)
    if bound and p.get('registry_version')!='s0-bound-input-v1':raise Unsupported('host input requires versioned registry')
    lines=['/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */']
    if bound:lines.append('#define CCL_HOST_INPUT 1')
    lines.append('#include "runtime.h"')
    lines += [signature(i,f)+';' for i,f in enumerate(p["functions"])]
    for i,f in enumerate(p["functions"]):
        lines.extend(lower_function(p, i, f, signature(i,f), span_strategy))
    lines += [('static int host_run' if bound else 'int main')+'(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;',
        'fesetround(FE_TONEAREST); double start=now_ns(); uint8_t unit=0;',
        'if(c.depth_limit>64) fail(&c,"E_LIMIT_CONFIG"); else fn'+str(p['entry'])+'(&c,0,0,0,&unit);',
        'double elapsed=now_ns()-start; '+('release_input(&c); ' if bound else '')+'emit_result(&c,elapsed); return c.fault ? 1 : 0; }']
    if bound:lines += ['#ifdef _WIN32','int wmain(int argc,wchar_t **argv) { return input_windows_entry(argc,argv,host_run); }','#else','int main(int argc,char **argv) { return host_run(argc,argv); }','#endif']
    return '\n'.join(lines)+'\n'


def lower_function(program, index, f, signature, span_strategy):
    registers=f["registers"]; slots=f["slots"]
    lines=[signature+' {']
    arrays=[]
    for prefix,values in [("r",registers),("s",slots)]:
        for i,v in enumerate(values):
            ty=v["ty"]
            if ty not in CTYPES: raise Unsupported("unsupported type: "+ty)
            name=prefix+str(i)
            lines.append(f'    {CTYPES[ty]} {name} = '+('{NULL,false};' if ty=="ArrayI64" else '0;'))
            if ty=="ArrayI64": arrays.append(name)
    for i,s in enumerate(f['params']):
        lines.append(f'    s{s}=a{i};')
    lines.append('    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }')
    lines.append('    goto b0;')
    def emit(s): lines.append('    '+s)
    def assign(dst,expr):
        emit(f'put_ref(c,&r{dst},{expr});' if registers[dst]["ty"]=="ArrayI64" else f'r{dst} = {expr};')
    def guard(): emit('if(c->fault) goto cleanup;')
    def clear(names):
        if names: emit('clear_refs(c,(Ref*[]){'+','.join('&'+n for n in names)+'},'+str(len(names))+');')
    def tick_at(start,end,may_fault=False):
        # Keep every tick and its failure point. Only avoid location stores when
        # the instruction body cannot raise a controlled fault for verified IR.
        if span_strategy=='eager':
            emit(f'MARK_SPAN(c,{start},{end}); if(!tick(c)) goto cleanup;')
        else:
            emit(f'if(!tick(c)) {{ MARK_SPAN(c,{start},{end}); goto cleanup; }}')
            if may_fault:emit(f'MARK_SPAN(c,{start},{end});')
    for b,block in enumerate(f["blocks"]):
        lines.append(f'b{b}: ;')
        for instruction in block["instructions"]:
            span=instruction["span"]
            op=instruction["op"]
            name,v=next(iter(op.items()))
            may_fault=(name in ('Array','Range') or
                (name=='Unary' and v['operator']=='-' and registers[v['dst']]['ty']=='I64') or
                (name=='Binary' and v['operator'] in ('+','-','*','/','%') and registers[v['left']]['ty']=='I64') or
                (name=='Call' and 'Builtin' in v['target'] and v['target']['Builtin']!='core.array.len'))
            tick_at(int(span['start']),int(span['end']),may_fault)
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
                if 'User' in target:
                    callee=program['functions'][target['User']]
                    values=[]
                    for r,slot in zip(v['args'],callee['params']):
                        mode=callee['slots'][slot]['mode']
                        values.append(('move_ref(&r'+str(r)+')' if mode=='Take' else 'borrow_ref(r'+str(r)+')') if registers[r]['ty']=='ArrayI64' else 'r'+str(r))
                    d=v['dst']; ty=registers[d]['ty']
                    emit(f'{CTYPES[ty]} returned{d} = '+('{NULL,false};' if ty=='ArrayI64' else '0;'))
                    emit(f'bool ok{d} = fn{target["User"]}(c,depth+1,{span["start"]},{span["end"]},&returned{d}'+('' if not values else ','+','.join(values))+');')
                    for r in v['args']:
                        if registers[r]['ty']=='ArrayI64':emit(f'drop_ref(c,&r{r});')
                    emit(f'if(!ok{d}) {{ trace_site(c,{span["start"]},{span["end"]}); goto cleanup; }}')
                    assign(d,f'returned{d}')
                    continue
                if 'Builtin' not in target:raise Unsupported('unknown call target')
                fn=target['Builtin']; a=v['args']; d=v['dst']
                if fn=='core.input.read_i64': assign(d,'read_bound_i64(c)')
                elif fn=='core.array.len': assign(d,f'(int64_t)r{a[0]}.buffer->len')
                elif fn=='core.array.sum': assign(d,f'sum_ref(c,r{a[0]})')
                elif fn=='core.array.get': assign(d,f'get_i64(c,r{a[0]},r{a[1]})')
                elif fn=='core.array.set': emit(f'set_i64(c,r{a[0]},r{a[1]},r{a[2]});')
                elif fn=='core.array.clone': assign(d,f'clone_ref(c,r{a[0]})')
                elif fn=='core.io.print':
                    ty=registers[a[0]]['ty']
                    if ty=='I64': emit(f'print_i64(c,r{a[0]});')
                    elif ty=='Bool': emit(f'print_bool(c,r{a[0]});')
                    elif ty=='Unit': emit('append_line(c,"()");')
                    else: raise Unsupported("本机子集暂不支持直接输出"+{'F64':'浮点数','ArrayI64':'整个数组'}.get(ty,ty)+"；print supports I64/Bool/Unit; numeric F64 tested via comparisons。可显式选择解释运行。",span,f['display'])
                else: raise Unsupported("builtin outside subset: "+fn)
                for r in a:
                    if registers[r]['ty']=='ArrayI64': emit(f'drop_ref(c,&r{r});')
            elif name=="Drop":
                if registers[v['reg']]['ty']=='ArrayI64': emit(f'drop_ref(c,&r{v["reg"]});')
            elif name=="Clear": clear(['s'+str(s) for s in v['slots'] if slots[s]['ty']=='ArrayI64'])
            else: raise Unsupported("operation outside subset: "+name)
            guard()
        tick_at(0,0)
        term=block['terminator']
        if term=='Unreachable': emit('MARK_SPAN(c,0,0); fail(c,"E_IR_RUNTIME"); goto cleanup;')
        elif 'Jump' in term: emit(f'goto b{term["Jump"]};')
        elif 'Branch' in term:
            v=term['Branch']; emit(f'if(r{v["condition"]}) goto b{v["yes"]}; else goto b{v["no"]};')
        elif 'Return' in term:
            r=term['Return']
            emit('*result = '+('0' if r is None else f'move_ref(&r{r})' if f['result']=='ArrayI64' else f'r{r}')+';')
            emit('goto cleanup;')
        else: raise Unsupported("terminator")
    lines.append('cleanup: ;'); clear(arrays); lines += ['    return !c->fault;', '}']
    return lines


def compile_source(source, compiler):
    result=subprocess.run([str(compiler),'emit-ir',str(source)],capture_output=True,encoding='utf-8',timeout=30)
    if result.returncode: raise Unsupported('CCL compilation failed: '+result.stderr+result.stdout)
    return json.loads(result.stdout)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--span-strategy',choices=['eager','cold'],default='eager')
    parser.add_argument('--compiler',type=Path,default=ROOT/'target/release/ccl.exe')
    args=parser.parse_args()
    try:
        generated=lower(compile_source(args.source,args.compiler),args.span_strategy)
        with args.output.open('xb') as stream: stream.write(generated.encode('utf-8'))
    except (Unsupported,OSError) as e:
        print('E_NATIVE_SUBSET:',e)
        raise SystemExit(1)
