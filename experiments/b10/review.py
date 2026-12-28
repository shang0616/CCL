"""Independent B10 reference for GNU AMD64 COFF data and direct provider tables."""

import re
import struct


def inspect(blob: bytes) -> tuple[int, str, int]:
    def fields(at, fmt):
        try:
            return struct.unpack_from("<" + fmt, blob, at)
        except struct.error as exc:
            raise ValueError("truncated COFF") from exc

    machine, sections, symbols, count, optional = fields(0, "HH4xIIH2x")
    headers = 20 + 40 * sections
    strings = symbols + 18 * count
    if machine != 0x8664 or optional or not headers <= symbols <= strings <= len(blob):
        raise ValueError("COFF header")
    length, = fields(strings, "I")
    if length < 4 or strings + length > len(blob):
        raise ValueError("string table")

    section, = (p for p in range(20, headers, 40) if blob[p:p+8] == b".rdata\0\0")
    size, data, reloc, nrel, flags = fields(section, "16xIII4xH2xI")
    if nrel != 1 or flags & 0xE1000040 != 0x40000040:  # read-only data, no overflow
        raise ValueError("section attributes")
    if not (headers <= data and data + size <= reloc and reloc + 10 <= symbols):
        raise ValueError("section layout")
    slot, index, kind = fields(reloc, "IIH")
    if kind != 1 or slot not in (0, 8) or slot + 8 > size or fields(data + slot, "Q") != (0,):
        raise ValueError("ADDR64 reference")

    # Relocations count auxiliary records in their index, but cannot name one.
    name = None
    i = 0
    while i < count:
        raw, value, number, storage, aux = fields(symbols + 18 * i, "8sIh2xBB")
        if i == index:
            if (value, number, storage, aux) != (0, 0, 2, 0):
                raise ValueError("expected undefined external")
            if raw[:4] == bytes(4):
                offset = int.from_bytes(raw[4:], "little")
                if not 4 <= offset < length:
                    raise ValueError("long name offset")
                start = strings + offset
                name = blob[start:blob.index(b"\0", start, strings + length)]
            else:
                name = raw.rstrip(b"\0")
        i += 1 + aux
    if i != count or name is None or not re.fullmatch(rb"[a-z]{1,24}", name):
        raise ValueError("symbol index or name")
    return slot, name.decode("ascii"), index


def decide(slot, name, want, query, providers) -> list[int]:
    if query[:2] != (slot, name):
        return [1]
    hits = [(i, table[name]) for i, table in enumerate(providers) if name in table]
    if not hits:
        return [2]
    if len(hits) > 1:
        return [3]
    provider, (offset, source) = hits[0]
    if source is None:
        return [4]
    return [0, provider, offset] if source == want else [5]
