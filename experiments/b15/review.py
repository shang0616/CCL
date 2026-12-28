"""Static B15 reference for a valid B12 declaration and two I32 arguments."""

from struct import error, unpack_from

from experiments.b9.review import check as check_definition
from experiments.b11.review import check as check_reference
from experiments.b14.protocol import inspect


def _spans(blob, names):
    # Propose a split from the two symbol values, independent of table order.
    # B9 then verifies the entire envelope, including each name at its offset.
    size, = unpack_from("<I", blob, 36)
    symbols = 60 + size
    a, b = unpack_from("<I14xI", blob, symbols + 8)
    split = max(a, b)
    if any(n not in (16, 32, 48, 64) for n in (split, size - split)):
        raise ValueError("invalid aligned spans")
    spans = (blob[60:60 + split], blob[60 + split:symbols])
    # Keep padding in these opaque spans. Its validity belongs to each leaf.
    offsets = check_definition(blob, list(zip(names, spans, strict=True)))["offsets"]
    return spans, offsets


def _reference(blob, export, cells):
    # Normalize only the literal for B11. The original eight bytes, including
    # the high word, independently determine the literal verdict.
    literal_ok = True
    for i, cell in enumerate(cells):
        if type(cell) is int:
            pos = 60 + 8 * i
            expected = cell.to_bytes(8, "little")
            literal_ok = blob[pos:pos + 8] == expected
            blob = blob[:pos] + expected + blob[pos + 8:]
    slot, target, _ = check_reference(blob, export, cells)
    return slot, target, int(literal_ok)


def _leaf(source, span):
    body = span.rstrip(b"\x90")
    if not body or len(span) - len(body) >= 16:
        return [3]
    return inspect(source[1:], body)  # generation mode is not observable


def _first_overflow(trace, x, y):
    value = (x, y)[trace[1]]
    bound = 1 << 31
    for i in range(3, len(trace), 5):
        pc, reg, delta, exit_pc, ordinal = trace[i:i + 5]
        value += {-2: -y, -1: -x, 0: delta, 1: x, 2: y}[reg]
        if not -bound <= value < bound:
            # The branch is taken even when its actual return code is zero.
            return [1, pc, exit_pc, ordinal, bound + ordinal]
    return [0, -1, -1, 0, value]


def verify(decl, definition: bytes, reference: bytes, x: int, y: int) -> list[int]:
    """Resolve the actual reference and compare both leaves without executing them."""
    if not definition or not reference:
        return [0]
    names = [name for name, _ in decl[:2]]
    try:
        spans, offsets = _spans(definition, names)
        slot, target, literal_ok = _reference(reference, *decl[2:])
        index = names.index(target)
    except (ValueError, error):
        return [3]
    selected = _leaf(decl[index][1], spans[index])
    other = _leaf(decl[1 - index][1], spans[1 - index])
    whole_ok = int(selected[0] == other[0] == literal_ok == 1)
    result = [1, slot, index, offsets[target], selected[0], other[0], literal_ok, whole_ok]
    if selected[0] in (1, 2):
        result.extend(_first_overflow(selected, x, y))
    return result
