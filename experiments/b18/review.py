"""Independent B18 static check. Only the selected prefix body is certified.

No source or tape is executed. Names and spacing are erased, but operand
order, both early returns, loop progress and absolute targets must match.
"""

import re


_HEADER = "fn prefix(d: Array<I64>, p: I64, key: Array<I64>) -> Bool:"
# S0 English keywords and builtins representable by a lowercase local name.
_RESERVED = frozenset(
    "d p key fn let var return if else while for in read mut take and or not "
    "true false main len length sum print get set clone process".split()
)
_TOKENS = re.compile(r"[a-z]+|[0-9]+|!=|>=|[^ ]")


def _body(source: bytes) -> list[str]:
    if type(source) is not bytes or not re.fullmatch(rb"[ -~\n]+", source):
        raise ValueError("expected printable ASCII and LF")
    lines = source.decode("ascii").split("\n")
    start, = (i for i, row in enumerate(lines) if re.match(r" *fn +prefix\b", row))
    end = start + 9  # declaration and eight physical statements
    if lines[start] != _HEADER or end > len(lines):
        raise ValueError("invalid or incomplete prefix")
    for row in lines[end:]:
        if row.strip() and not row.lstrip().startswith("#"):
            if row.startswith(" "):
                raise ValueError("extra statement in prefix")
            break
    return lines[start + 1:end]


def _choice(row: str, depth: int, *forms: str) -> int:
    """Compare whole tokens so inserting spaces cannot splice an identifier."""
    if len(row) - len(row.lstrip()) != 4 * depth:
        raise ValueError("wrong indentation")
    actual = _TOKENS.findall(row)
    for index, form in enumerate(forms):
        if actual == _TOKENS.findall(form):
            return index
    raise ValueError("outside prefix grammar")


def decode(source: bytes) -> list[int]:
    """Derive the unique permitted tape, raising ValueError outside the subset."""
    guard, fail, init, loop, a, b, c, done = _body(source)
    binding = re.fullmatch(r"    var +([a-z]{1,12}) *=.*", init)
    if not binding or binding[1] in _RESERVED:
        raise ValueError("invalid loop variable")
    j = binding[1]
    ge = _choice(guard, 1, "if p+len(key)>len(d):", "if p+len(key)>=len(d):")
    _choice(fail, 2, "return false")
    first = _choice(init, 1, f"var {j}=0", f"var {j}=1", f"var {j}=len(key)")
    reverse = first == 2
    if reverse:
        _choice(loop, 1, f"while {j}>0:")
        _choice(a, 2, f"{j}={j}-1")
        mismatch, stop = b, c
        update = [4, (0, 1), 9, 5]
    else:
        _choice(loop, 1, f"while {j}<len(key):")
        step = _choice(c, 2, f"{j}={j}+1", f"{j}={j}+2") + 1
        mismatch, stop = a, b
        update = [4, (0, step), 8, 5]
    left, right = f"d[p+{j}]", f"key[{j}]"
    swapped = _choice(mismatch, 2, f"if {left}!={right}:", f"if {right}!={left}:")
    _choice(stop, 3, "return false")
    _choice(done, 1, "return true")

    # Postorder fragments. Bare opcodes carry a zero argument.
    data_read, key_read = [1, 4, 8, 6], [4, 7]
    reads = key_read + data_read if swapped else data_read + key_read
    test = reads + [13, 14]
    body = update + test if reverse else test + update
    code = [1, 3, 8, 2, 11 if ge else 10, 14, 3 if reverse else (0, first), 5]
    head = len(code)
    code += [4, (0, 0), 10] if reverse else [4, 3, 12]
    exit_pc = len(code) + 1 + len(body) + 1
    code += [(15, exit_pc), *body, (16, head), 17]
    tape = [1, len(code)]
    for op in code:
        tape.extend(op if isinstance(op, tuple) else (op, 0))
    return tape


def certify(source: bytes, tape: list[int]) -> bool:
    """Reject even numerically equal non-integer words such as True and 1.0."""
    if type(tape) is not list or not all(type(x) is int for x in tape):
        return False
    try:
        return decode(source) == tape
    except ValueError:
        return False
