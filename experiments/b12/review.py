"""Check a B12 pair against a declaration, without inferring its provenance."""

from experiments.b8 import review as b8
from experiments.b9 import review as b9
from experiments.b11 import review as b11


def _policy(mode, program, body):
    # B8 checks effects and original error ordinals, but permits optional
    # zero operations and several semantically equivalent immediate forms.
    code = b8._decode(body)
    actual = [(body[op.pc], branch.pc - op.pc)
              for op, branch in zip(code, code[1:]) if branch.kind == "jo"]
    steps = [(sign, src, k) for sign, src, k in zip(program[1::3], program[2::3], program[3::3])
             if not (mode == 1 and src == 2 and k == 0)]
    if len(actual) != len(steps):
        raise ValueError("wrong zero elimination")
    for (opcode, width), (sign, src, k) in zip(actual, steps):
        if src != 2:
            continue
        if mode == 0 and opcode != (0x05 if sign == 1 else 0x2D):
            raise ValueError("wrong fixed immediate form")
        # +128 is representable by subtracting the signed byte -128.
        if width != (3 if mode == 1 and abs(k) <= 128 else 5):
            raise ValueError("wrong immediate width")


def _leaf(blob, start, source):
    if type(source) is not list or len(source) not in (5, 8, 11, 14):
        raise ValueError("leaf source")
    mode, *program = source
    if type(mode) is not int or mode not in (0, 1):
        raise ValueError("mode")
    # B9 labels carry no sizes. Every complete B8 leaf ends in RET and
    # admits no further instructions. Only alignment NOPs may follow it.
    for span in (16, 32, 48, 64):
        body = blob[start:start + span].rstrip(b"\x90")
        if not body.endswith(b"\xc3"):
            continue
        try:
            b8.check(program, body)
        except ValueError:
            continue
        _policy(mode, program, body)
        return body, start + span
    raise ValueError("no matching B8 leaf")


def verify(declaration, definition: bytes, reference: bytes) -> dict:
    """Verify both whole objects and resolve one reference to a section offset."""
    if type(declaration) is not list or len(declaration) != 4 or type(definition) is not bytes:
        raise ValueError("declaration or definition")
    first, second, export, cells = declaration
    slot, target, _ = b11.check(reference, export, cells)
    leaves = []
    start = 20 + 40  # fixed B9 file and section headers
    for entry in (first, second):
        if type(entry) is not list or len(entry) != 2:
            raise ValueError("leaf declaration")
        name, source = entry
        body, start = _leaf(definition, start, source)
        leaves.append((name, body))
    offsets = b9.check(definition, leaves)["offsets"]
    if export in offsets or target not in offsets:
        raise ValueError("duplicate export or missing definition")
    return {"target": target, "offset": offsets[target], "slot": slot,
            "sizes": [len(body) for _, body in leaves]}
