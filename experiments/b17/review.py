"""B17 source reference. Only the guard prefix of a valid B15-style driver.

Both checks share the source grammar. The oracle assumes the original unsigned
little-endian word and non-overflowing arithmetic. It never runs the emitted table.
"""

import ast
import operator
import re

from experiments.b16.review import decode as decode_word


def _integer(text, names):
    if not re.fullmatch(r"[a-z0-9+(), -]+", text):
        raise ValueError("unsupported expression")
    # Keep local identifiers distinct from Python keywords and the two calls.
    text = re.sub(r"\blen\(b\)", "L", text.strip())
    text = re.sub(r"\bword\(b, *", "W(", text)
    if "(" in text.replace("W(", ""):
        raise ValueError("unsupported parentheses")
    root = ast.parse(re.sub(r"[a-z]+", r"_\g<0>", text), mode="eval").body

    def check(node):
        match node:
            case ast.Constant(value=v) if type(v) is int and 0 <= v < 100_000_000:
                if node.end_col_offset - node.col_offset == len(str(v)):
                    return
            case ast.Name(id=s) if s == "L" or s in names:
                return
            case ast.BinOp(left=a, op=ast.Add() | ast.Sub(), right=b):
                check(a)
                return check(b)
            case ast.Call(func=ast.Name(id="W"), args=[i], keywords=[]):
                return check(i)
        raise ValueError("unsupported operand")

    check(root)
    return root


def _guards(source, name):
    lines = source.decode("ascii").split("\n")
    (start,) = (i for i, line in enumerate(lines) if line.startswith(f"fn {name}("))
    if lines[start] != f"fn {name}(b: Array<I64>, ref: Bool) -> Bool:":
        raise ValueError("wrong signature")
    names = set()
    body = iter(lines[start + 1:])
    for line in body:
        if line == "    if ref:":
            return
        if match := re.fullmatch(r"    let ([a-z]+) = (.+)", line):
            key = "_" + match[1]
            if key in names or key in ("_b", "_ref"):
                raise ValueError("repeated name")
            value = _integer(match[2], names)
            names.add(key)
            yield key, value
        elif match := re.fullmatch(r"    if (.+):", line):
            if next(body, None) != "        return false":
                raise ValueError("wrong guard exit")
            tests = []
            for term in re.split(" +or +", match[1]):
                a, op, b = re.split(r"(==|!=|<|>)", term)
                tests.append((_integer(a, names), op, _integer(b, names)))
            yield None, tests
        else:
            raise ValueError("unsupported statement")
    raise ValueError("missing guard boundary")


def decode(source: bytes, name: str) -> list[int]:
    slots, words = {}, []

    def emit(node):
        match node:
            case ast.Constant(value=v):
                words.extend((0, v))
            case ast.Name(id="L"):
                words.extend((1, 0))
            case ast.Name(id=s):
                words.extend((2, slots[s]))
            case ast.BinOp(left=a, op=op, right=b):
                emit(a)
                emit(b)
                words.extend((3 if isinstance(op, ast.Add) else 4, 0))
            case ast.Call(args=[index]):
                emit(index)
                words.extend((5, 0))

    for key, item in _guards(source, name):
        if key is not None:
            emit(item)
            slots[key] = len(slots)
            words.extend((6, slots[key]))
        else:
            for a, op, b in item:
                emit(a)
                emit(b)
                words.extend(({"<": 7, ">": 8, "!=": 9, "==": 10}[op], 0))
    return [*decode_word(source, "word"), len(words) // 2, *words]


def oracle(source: bytes, name: str, data: list[int], mode="normal") -> tuple[str, list[int]]:
    if mode not in ("normal", "eager", "fixed"):
        raise ValueError("unsupported control")
    compare = {"<": operator.lt, ">": operator.gt, "!=": operator.ne, "==": operator.eq}
    env, attempts = {"L": len(data)}, []

    def read(i):
        attempts.append(i)
        if not 0 <= i < len(data):
            raise IndexError
        return data[i]

    def value(node):
        match node:
            case ast.Constant(value=v):
                return v
            case ast.Name(id=s):
                return env[s]
            case ast.BinOp(left=a, op=op, right=b):
                fn = operator.add if isinstance(op, ast.Add) else operator.sub
                return fn(value(a), value(b))
            case ast.Call(args=[index]):
                at = value(index)
                if mode == "fixed" and any(isinstance(n, ast.Name) and n.id.startswith("_")
                                           for n in ast.walk(index)):
                    at = 128
                return int.from_bytes(bytes(read(i) for i in range(at, at + 4)), "little")

    # Preserve source-line grouping for eager. It is lost in the postfix table.
    guards = list(_guards(source, name))
    try:
        for key, item in guards:
            if key is not None:
                env[key] = value(item)
                continue
            reject = False
            for a, op, b in item:
                if compare[op](value(a), value(b)):
                    reject = True
                    if mode != "eager":
                        break
            if reject:
                return "REJECT", attempts
    except IndexError:
        return "E_BOUNDS", attempts
    return "PASS", attempts
