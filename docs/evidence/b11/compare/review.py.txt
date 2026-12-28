"""Independent static reader for the B11 single-reference COFF subset."""

import re
from struct import unpack_from


def _require(ok: bool, field: str) -> None:
    if not ok:
        raise ValueError(field)


def check(blob: bytes, export: str, cells: list) -> tuple[int, str, int]:
    """Return section offset, referenced name and raw symbol index."""
    _require(type(cells) is list and len(cells) in (1, 2), "cells")
    refs = [i for i, cell in enumerate(cells) if type(cell) is str]
    _require(len(refs) == 1, "reference count")
    target = cells[refs[0]]
    for name in (export, target):
        _require(type(name) is str and re.fullmatch("[a-z]{1,24}", name) is not None, "name")
    _require(export != target, "duplicate names")
    for i, cell in enumerate(cells):
        if i != refs[0]:
            _require(type(cell) is int and 0 <= cell < 2**32, "literal")

    size = 8 * len(cells)
    reloc = 60 + size
    sym = reloc + 10
    strings = sym + 2 * 18
    length = 4 + sum(len(s) + 1 for s in (export, target) if len(s) > 8)
    _require(type(blob) is bytes and len(blob) == strings + length, "file size")
    _require(unpack_from("<HHIIIHH", blob) == (0x8664, 1, 0, sym, 2, 0, 0), "COFF header")
    _require(unpack_from("<8s6IHHI", blob, 20) == (
        b".rdata\0\0", 0, 0, size, 60, reloc, 0, 1, 0, 0x40400040
    ), "section header")
    for i, cell in enumerate(cells):
        value, = unpack_from("<Q", blob, 60 + 8 * i)
        _require(value == (0 if i == refs[0] else cell), "section contents")
    offset, index, kind = unpack_from("<IIH", blob, reloc)
    _require(offset == refs[0] * 8 and index < 2 and kind == 1, "ADDR64")

    table = blob[strings:]
    _require(unpack_from("<I", table) == (length,), "string table length")
    spans = []
    symbols = []
    for i in range(2):
        field, value, section, typ, storage, aux = unpack_from("<8sIhHBB", blob, sym + 18 * i)
        _require((value, typ, storage, aux) == (0, 0, 2, 0), "external symbol")
        if field[:4] == bytes(4):
            start = int.from_bytes(field[4:], "little")
            end = table.index(0, start)
            _require(end - start > 8, "noncanonical long name")
            spans.append((start, end + 1))
            spelling = table[start:end]
        else:
            spelling = field.rstrip(b"\0")
        symbols.append((section, spelling.decode("ascii")))

    cursor = 4
    for start, end in sorted(spans):
        _require(start == cursor, "string table gap or overlap")
        cursor = end
    _require(cursor == length, "unused string data")
    _require(symbols[1 - index] == (1, export), "definition")
    _require(symbols[index] == (0, target), "relocation target")
    return offset, symbols[index][1], index
