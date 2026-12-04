"""Small read-only analysis of GNU disassembly; not a compiler/optimizer pass."""
from collections import Counter
import hashlib
import re


def branch_target(instruction):
    m=re.match(r'([0-9a-fA-F]+)\s+<',instruction['operands'])
    return int(m[1],16) if m else None


def basic_blocks(function):
    instructions=function['instructions'];addresses={i['address'] for i in instructions}
    if not instructions:return []
    boundaries={instructions[0]['address']}
    for index,ins in enumerate(instructions):
        if ins['mnemonic'].startswith('j') or ins['mnemonic'].startswith('ret'):
            target=branch_target(ins)
            if target in addresses:boundaries.add(target)
            if index+1<len(instructions):boundaries.add(instructions[index+1]['address'])
    blocks=[];current=None
    for ins in instructions:
        if ins['address'] in boundaries:
            current=dict(address=ins['address'],instructions=[],successors=[]);blocks.append(current)
        current['instructions'].append(ins)
    valid={b['address'] for b in blocks}
    for i,b in enumerate(blocks):
        last=b['instructions'][-1];op=last['mnemonic'];target=branch_target(last)
        if op.startswith('j') and target in valid:b['successors'].append(target)
        if not op.startswith('ret') and op not in ('jmp','jmpq') and i+1<len(blocks):b['successors'].append(blocks[i+1]['address'])
    return blocks


def cyclic_components(blocks):
    # Iterative Kosaraju: large disassembly must not consume the Python call stack.
    graph={b['address']:b['successors'] for b in blocks};reverse={v:[] for v in graph}
    for v,edges in graph.items():
        for w in edges:reverse[w].append(v)
    seen=set();order=[]
    for v in graph:
        if v in seen:continue
        stack=[(v,False)]
        while stack:
            node,done=stack.pop()
            if done:order.append(node);continue
            if node in seen:continue
            seen.add(node);stack.append((node,True))
            stack.extend((w,False) for w in reversed(graph[node]) if w not in seen)
    seen=set();result=[]
    for v in reversed(order):
        if v in seen:continue
        component=[];stack=[v];seen.add(v)
        while stack:
            node=stack.pop();component.append(node)
            for w in reverse[node]:
                if w not in seen:seen.add(w);stack.append(w)
        if len(component)>1 or v in graph[v]:result.append(sorted(component))
    return result


def span_offsets(gcc_assembly):
    result={}
    for field in ['span_start','span_end']:
        offsets=set()
        for line in gcc_assembly.splitlines():
            if not line.lstrip().startswith('#') and '#, c.'+field in line:
                offsets.update(int(x) for x in re.findall(r'(\d+)\[rsp\]',line))
        if len(offsets)!=1:raise ValueError('Cannot uniquely identify Context.'+field+' stack slot from GCC annotations')
        result[field]=offsets.pop()
    if result['span_end']!=result['span_start']+8:raise ValueError('Unexpected span layout')
    return result


def writes_span(ins,offsets):
    # The observed GCC main uses fixed rsp offsets. Refuse silent generalization
    # to aliases, other compilers, push/pop regions or arbitrary x86 stores.
    if ins['mnemonic'] not in ('mov','movups','movaps','movdqu','movdqa'):return False
    m=re.match(r'(XMMWORD|QWORD|DWORD|WORD|BYTE) PTR \[rsp\+0x([0-9a-f]+)\],',ins['operands'])
    if not m:return False
    size={'XMMWORD':16,'QWORD':8,'DWORD':4,'WORD':2,'BYTE':1}[m[1]];at=int(m[2],16)
    start=offsets['span_start'];return at<start+16 and at+size>start


def source_blocks(source):
    result={};current=None;in_function=False
    for i,line in enumerate(source.splitlines(),1):
        if line.startswith('static bool fn') and line.endswith(' {'):in_function=True
        if line.startswith('int main('):in_function=False;current=None
        m=re.fullmatch(r'(b\d+): ;',line)
        if m:current=m[1]
        if in_function:result[i]=current
    return result


def summarize_main(function,gcc_assembly,source):
    offsets=span_offsets(gcc_assembly);blocks=basic_blocks(function);index={b['address']:b for b in blocks};line_blocks=source_blocks(source)
    all_span=[i for i in function['instructions'] if writes_span(i,offsets)]
    # Cross-check with GCC's semantic annotation, not only a guessed stack offset.
    annotated=sum('&c + 8B' in line and not line.lstrip().startswith('#') for line in gcc_assembly.splitlines())
    if len(all_span)!=annotated:raise ValueError(f'Span store identification mismatch: disassembly {len(all_span)} vs annotations {annotated}')
    loops=[]
    for component in cyclic_components(blocks):
        instructions=[i for address in component for i in index[address]['instructions']]
        ir_blocks=sorted({line_blocks[i['source']['line']] for i in instructions if i['source'] and i['source']['file'].endswith('.c') and line_blocks.get(i['source']['line'])})
        calls=Counter((re.search(r'<([^>]+)>',i['operands']).group(1) if re.search(r'<([^>]+)>',i['operands']) else i['operands']) for i in instructions if i['mnemonic']=='call')
        loops.append(dict(block_addresses=component,ir_blocks=ir_blocks,instructions=len(instructions),code_bytes=sum(i['size'] for i in instructions),
            conditional_branches=sum(i['mnemonic'].startswith('j') and i['mnemonic'] not in ('jmp','jmpq') for i in instructions),
            span_store_sites=[i['address'] for i in instructions if writes_span(i,offsets)],calls=dict(calls)))
    return dict(code_bytes=function['code_bytes'],instruction_count=function['instruction_count'],basic_blocks=len(blocks),
        span_stack_offsets=offsets,span_store_sites=len(all_span),span_store_addresses=[i['address'] for i in all_span],
        gcc_annotated_span_stores=annotated,cyclic_regions=loops,
        caveat='Static sites/CFG regions, not dynamic counts or instruction time fractions; span matching is specific and cross-checked for this GCC build')


def instruction_roles(function,offsets):
    instructions=function['instructions'];roles={}
    for n,ins in enumerate(instructions):
        if writes_span(ins,offsets):roles[ins['address']]='span_store'
        if ins['mnemonic']=='call' and re.search(r'<tick>',ins['operands']):
            roles[ins['address']]='tick_call_or_continuation'
            for after in instructions[n+1:n+3]:
                if after['mnemonic'] in ('test','je','jne','jz','jnz'):roles[after['address']]='tick_call_or_continuation'
        if ins['mnemonic']=='cmp' and re.fullmatch(r'QWORD PTR \[rsp\+0x'+format(offsets['span_start']-8,'x')+r'\],0x0',ins['operands']):
            roles[ins['address']]='fault_guard'
            if n+1<len(instructions) and instructions[n+1]['mnemonic'].startswith('j'):roles[instructions[n+1]['address']]='fault_guard'
    return roles


def function_hash(function):return hashlib.sha256(bytes.fromhex(''.join(i['bytes'] for i in function['instructions']))).hexdigest()
