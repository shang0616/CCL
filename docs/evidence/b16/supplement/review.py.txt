"""Independent static reference for the B16 source subset, with no source execution."""

import ast
import operator
import re


_HEADER = re.compile(
    r"fn ([a-z]{1,16})\(([a-z]{1,16}): Array<I64>, ([a-z]{1,16}): I64\) -> I64:"
)


def _tree(source: bytes, name: str) -> ast.expr:
    lines = source.decode("ascii").split("\n")
    (pos,) = (i for i, line in enumerate(lines) if line.startswith(f"fn {name}("))
    header = _HEADER.fullmatch(lines[pos])
    body = re.fullmatch(r"    return +([a-z0-9+*()\[\] -]+)", lines[pos + 1])
    if not header or not body or header[2] == header[3] or b"\r" in source:
        raise ValueError("unsupported function")
    if pos + 2 < len(lines) and lines[pos + 2].startswith((" ", "\t")):
        raise ValueError("additional function body")

    # Prefix identifiers so even Python keywords are ordinary parameter names.
    expr = re.sub(r"[a-z]+", r"_\g<0>", body[1].strip())
    if len(re.findall(r"_[a-z]+|[0-9]+|[-+*]", expr)) > 64:
        raise ValueError("instruction limit")
    root = ast.parse(expr, mode="eval").body

    def validate(node):
        match node:
            case ast.Constant(value=v) if type(v) is int and 0 <= v < 100_000_000:
                if node.end_col_offset - node.col_offset == len(str(v)):
                    return
            case ast.Name(id=s) if s == "_" + header[3]:
                return
            case ast.Subscript(value=ast.Name(id=s), slice=sub) if s == "_" + header[2]:
                return validate(sub)
            case ast.BinOp(left=a, op=ast.Add() | ast.Sub() | ast.Mult(), right=b):
                validate(a)
                return validate(b)
        raise ValueError("unsupported expression")

    validate(root)
    return root


def decode(source: bytes, name: str) -> list[int]:
    words = []

    def emit(node):
        if isinstance(node, ast.BinOp):
            emit(node.left)
            emit(node.right)
            words.extend(({ast.Add: 3, ast.Sub: 4, ast.Mult: 5}[type(node.op)], 0))
        elif isinstance(node, ast.Subscript):
            emit(node.slice)
            words.extend((2, 0))
        elif isinstance(node, ast.Name):
            words.extend((1, 0))
        else:
            words.extend((0, node.value))

    emit(_tree(source, name))
    return [1, len(words) // 2, *words]


def oracle(source: bytes, name: str, index: int, data: list[int]) -> tuple[str, int, int]:
    step = 0
    arithmetic = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul}

    def visit(node):
        nonlocal step
        match node:
            case ast.Constant(value=value):
                result = value
            case ast.Name():
                result = index
            case ast.Subscript(slice=sub):
                offset = visit(sub)
                if not 0 <= offset < len(data):
                    raise IndexError
                result = data[offset]
            case ast.BinOp(left=a, op=op, right=b):
                result = arithmetic[type(op)](visit(a), visit(b))
        if not -(1 << 63) <= result < (1 << 63):
            raise OverflowError
        step += 1
        return result

    root = _tree(source, name)
    try:
        value = visit(root)
    except IndexError:
        return "E_BOUNDS", 0, step + 1
    except OverflowError:
        return "E_OVERFLOW", 0, step + 1
    return "OK", value, step
