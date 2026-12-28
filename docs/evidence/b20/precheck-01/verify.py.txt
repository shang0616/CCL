"""Independent byte edits for trusted B20 source variants. No S0 execution."""
from pathlib import Path
import re

from experiments.b18.link import ENTRY


_VM = Path(__file__).resolve().parents[2] / "examples/b18/machine.cclng"
_HEADER = re.compile(rb"^fn[ \t]+([A-Za-z_]\w*)[ \t]*\(", re.M)
_CALL = re.compile(rb"\b([A-Za-z_]\w*)[ \t]*\(")
_GROUPING = {b"if", b"while", b"and", b"or", b"not", b"return"}
_BUILTINS = {b"len", b"set", b"print", b"read_ints"}


def plan(source: bytes, strategy: str) -> list[int]:
    """Check direct calls and tape conflicts within the admitted source family."""
    if strategy not in ("need", "all") or not source.isascii() or b"\r" in source:
        return [-1]
    # Mask comments one byte for one byte. Match positions stay in the original.
    code = re.sub(rb"#[^\n]*", lambda m: b" " * len(m[0]), source)
    headers = list(_HEADER.finditer(code))
    names = {h[1] for h in headers}
    if (len(names) != len(headers) or len(headers) != len(re.findall(rb"\bfn\b", code))
            or b"main" not in names or b"prefix" in names or names & _BUILTINS):
        return [-1]

    edges = {name: set() for name in names}
    sites = []
    conflicts = set()
    for i, h in enumerate(headers):
        owner = h[1]
        end = headers[i + 1].start() if i + 1 < len(headers) else len(code)
        close = code.find(b")", h.end(), end)
        if close < 0 or bool(code[h.end():close].strip()) == (owner == b"main"):
            return [-1]
        if re.search(rb"\btape\b", code[h.start():end]):
            conflicts.add(owner)
        sites.append((h.end(), 1, owner))
        for call in _CALL.finditer(code, close + 1, end):
            callee = call[1]
            if callee in _GROUPING or callee in _BUILTINS:
                continue
            if callee == b"main" or (callee not in names and callee != b"prefix"):
                return [-1]
            edges[owner].add(callee)
            sites.append((call.end(), 2, callee))

    # Search forward separately from every definition, including unused helpers.
    # Repeated calls share a graph edge but retain distinct source positions.
    def reaches_prefix(start):
        stack, seen = [start], set()
        while stack:
            name = stack.pop()
            if name == b"prefix":
                return True
            if name not in seen:
                seen.add(name)
                stack.extend(edges[name])
        return False

    needed = {name for name in names if reaches_prefix(name)}
    if b"main" not in needed:
        return [-1]
    selected = needed if strategy == "need" else names
    if selected & conflicts:
        return [-1]
    targets = (selected - {b"main"}) | {b"prefix"}
    edits = [(pos, kind) for pos, kind, name in sites if name in targets]
    return [1, len(edits), *(n for pair in edits for n in pair)]


def worker(source: bytes, edits: list[int]) -> bytes:
    """Apply a successful verifier plan. The caller must separately bind the input."""
    if len(edits) < 2 or edits[0] != 1 or len(edits) != 2 + 2 * edits[1]:
        raise ValueError("invalid plan")
    insert = {1: b"tape: Array<I64>, ", 2: b"tape,"}
    result = bytearray(source)
    limit = len(source) + 1
    for i in range(len(edits) - 2, 1, -2):
        pos, kind = edits[i:i + 2]
        if not (0 < pos < limit and source[pos - 1:pos] == b"(" and kind in insert):
            raise ValueError("invalid insertion")
        result[pos:pos] = insert[kind]
        limit = pos

    entry = ENTRY.replace("FRAME", "d").encode("ascii")
    body, count = re.subn(rb"^    let d = read_ints\(\)\n", entry, result, flags=re.M)
    machine = _VM.read_bytes()
    if count != 1 or machine.count(b"fn dispatch(") != 1:
        raise ValueError("missing or ambiguous entry")
    return body + b"\n" + machine.replace(b"fn dispatch(", b"fn prefix(")
