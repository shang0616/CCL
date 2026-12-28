"""Independent static check of one B8 Windows x64 leaf, with no loader.

Assume entry at byte zero, 32-bit integer arguments in ECX/EDX and a
valid caller stack for plain RET. Only JO observes arithmetic flags.
The check covers the selected encodings and the first-overflow contract,
not native execution, exception handling or the origin of the bytes.

Instruction reference: AMD64 Architecture Programmer's Manual, vol. 3,
24594, chapters 1 and 3. No encoder tables or candidate metadata as input.
"""

from typing import NamedTuple


class _Instruction(NamedTuple):
    pc: int
    kind: str
    operand: int = 0


def _decode(blob: bytes) -> list[_Instruction]:
    # At most MOV, four (arithmetic, JO) pairs, CDQE, RET and four
    # (MOV imm32, RET) pairs. Longest arithmetic and MOV imm32 are 6 bytes.
    if type(blob) is not bytes or not 1 <= len(blob) <= 2 + 4 * 8 + 3 + 4 * 7:
        raise ValueError("invalid leaf container or length")

    pc = 0
    code = []

    def read(size: int = 1, *, signed: bool = False) -> int:
        nonlocal pc
        end = pc + size
        if end > len(blob):
            raise ValueError(f"truncated instruction at {start}")
        value = int.from_bytes(blob[pc:end], "little", signed=signed)
        pc = end
        return value

    while pc < len(blob):
        start = pc
        op = read()
        if op in (0x89, 0x8B, 0x01, 0x03, 0x29, 0x2B):
            modrm = read()
            reg, rm = (modrm >> 3) & 7, modrm & 7
            dst, src = (reg, rm) if op & 2 else (rm, reg)
            if modrm >> 6 != 3 or dst != 0 or src not in (1, 2):
                raise ValueError(f"expected EAX destination and ECX/EDX source at {start}")
            kind = {0x89: "seed", 0x01: "add", 0x29: "sub"}[op & ~2]
            ins = _Instruction(start, kind, src)
        elif op in (0x05, 0x2D, 0x81, 0x83):
            if op in (0x81, 0x83):
                modrm = read()
                if modrm not in (0xC0, 0xE8):  # /0 and /5, register EAX only
                    raise ValueError(f"invalid immediate arithmetic at {start}")
                subtract = modrm == 0xE8
            else:
                subtract = op == 0x2D
            k = read(1 if op == 0x83 else 4, signed=True)
            # Keep the mathematical change. Subtracting INT_MIN adds 2**31.
            ins = _Instruction(start, "delta", -k if subtract else k)
        elif op == 0x70:
            displacement = read(signed=True)
            ins = _Instruction(start, "jo", pc + displacement)
        elif op == 0x48 and read() == 0x98:
            ins = _Instruction(start, "cdqe")
        elif op == 0xB8 or (op == 0xC7 and read() == 0xC0):
            # EAX writes clear the upper half of RAX, including for error tags.
            ins = _Instruction(start, "tag", read(4))
        elif op == 0xC3:
            ins = _Instruction(start, "ret")
        else:
            raise ValueError(f"unsupported encoding at {start}")
        code.append(ins)
    return code


def check(program: list[int], blob: bytes) -> dict:
    """Return static instruction and JO counts. Reject mismatches with ValueError."""
    if (type(program) is not list or len(program) not in (4, 7, 10, 13)
            or any(type(v) is not int for v in program) or program[0] not in (0, 1)):
        raise ValueError("invalid program shape or seed")
    effects = []
    for i in range(1, len(program), 3):
        sign, src, k = program[i:i + 3]
        if sign not in (-1, 1) or src not in (0, 1, 2) or not -(1 << 31) <= k < 1 << 31:
            raise ValueError("invalid operation")
        if src == 2:
            effects.append(("delta", sign * k))
        elif k == 0:
            effects.append(("add" if sign == 1 else "sub", src + 1))
        else:
            raise ValueError("nonzero unused register operand")

    code = _decode(blob)
    if code[0][1:] != ("seed", program[0] + 1):
        raise ValueError("wrong accumulator initialization")
    pairs = []
    pos = 1
    while pos < len(code) and code[pos].kind in ("add", "sub", "delta"):
        if pos + 1 >= len(code) or code[pos + 1].kind != "jo":
            raise ValueError(f"missing JO after arithmetic at {code[pos].pc}")
        pairs.append((code[pos], code[pos + 1]))
        pos += 2
    if [ins.kind for ins in code[pos:pos + 2]] != ["cdqe", "ret"]:
        raise ValueError("missing sign-extended normal return")
    pos += 2

    # Only exact starts of independently decoded error blocks are legal targets.
    if len(code) - pos != 2 * len(pairs):
        raise ValueError("wrong error block count or extra instructions")
    targets = {}
    for i in range(pos, len(code), 2):
        tag, end = code[i:i + 2]
        if tag.kind != "tag" or end.kind != "ret":
            raise ValueError(f"invalid error block at {tag.pc}")
        targets[tag.pc] = tag.operand - (1 << 31)

    # Original ordinals disambiguate adjacent optional zeros. A matching
    # signed delta preserves both the result and the OF predicate at each step.
    last = 0
    for ins, branch in pairs:
        step = targets.pop(branch.operand, None)
        if step is None or not last < step <= len(effects):
            raise ValueError(f"invalid target, reused block or wrong step at {branch.pc}")
        if any(e != ("delta", 0) for e in effects[last:step - 1]):
            raise ValueError(f"missing operation before step {step}")
        if ins[1:] != effects[step - 1]:
            raise ValueError(f"wrong signed operation at step {step}")
        last = step
    if any(e != ("delta", 0) for e in effects[last:]):
        raise ValueError("missing final operation")
    return {"instructions": len(code), "branches": len(pairs)}
