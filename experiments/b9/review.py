"""Read-only check of the B9 two-leaf AMD64 COFF layout.

Field definitions: https://learn.microsoft.com/en-us/windows/win32/debug/pe-format
B9 uses type-zero external .text labels with no auxiliary records. The
labels identify entries but carry no function sizes. The caller supplies
independently checked B8 bytes and their intended names in section order.
This checks correspondence only, without linking, loading or executing code.
"""

from struct import Struct


_HEADER = Struct("<HHIIIHH")
_SECTION = Struct("<8sIIIIIIHHI")
_SYMBOL = Struct("<8sIhHBB")
_TEXT = _HEADER.size + _SECTION.size


def _long_names(table: bytes) -> dict[int, bytes]:
    """Index only whole, disjoint strings, independently of symbol order."""
    if len(table) < 4 or int.from_bytes(table[:4], "little") != len(table):
        raise ValueError("invalid COFF string table size")
    names = {}
    start = 4
    while start < len(table):
        end = table.find(b"\0", start)
        if not 9 <= end - start <= 24:
            raise ValueError("invalid or unterminated long name")
        names[start] = table[start:end]
        start = end + 1
    return names


def check(blob: bytes, expected: list[tuple[str, bytes]]) -> dict:
    """Return verified section offsets, unpadded sizes and total NOP count."""
    if type(blob) is not bytes or type(expected) is not list or len(expected) != 2:
        raise ValueError("expected object bytes and two named B8 leaves")

    # Traverse from the fixed section start. No candidate offset or symbol
    # ordering determines the boundaries used to verify the code.
    offsets, sizes = {}, {}
    cursor = 0
    for pair in expected:
        if type(pair) is not tuple or len(pair) != 2:
            raise ValueError("invalid leaf descriptor")
        name, code = pair
        if (type(name) is not str or not 1 <= len(name) <= 24
                or not all("a" <= c <= "z" for c in name) or name in offsets):
            raise ValueError("invalid or duplicate leaf name")
        # B9 restricts each leaf to at most four 16-byte blocks.
        if type(code) is not bytes or not 1 <= len(code) <= 64:
            raise ValueError("leaf length outside B9 bounds")
        offsets[name], sizes[name] = cursor, len(code)
        end = cursor + len(code)
        if blob[_TEXT + cursor:_TEXT + end] != code:
            raise ValueError(f"wrong leaf bytes for {name}")
        cursor = end + (-end % 16)
        if blob[_TEXT + end:_TEXT + cursor] != b"\x90" * (cursor - end):
            raise ValueError(f"wrong alignment padding after {name}")

    symbols = _TEXT + cursor
    strings = symbols + 2 * _SYMBOL.size
    if not 4 <= len(blob) - strings <= 4 + 2 * (24 + 1):
        raise ValueError("truncated object or excess data")
    if _HEADER.unpack_from(blob) != (0x8664, 1, 0, symbols, 2, 0, 0):
        raise ValueError("invalid AMD64 file header or symbol table location")
    section = _SECTION.unpack_from(blob, _HEADER.size)
    if section != (b".text\0\0\0", 0, 0, cursor, _TEXT, 0, 0, 0, 0, 0x60500020):
        raise ValueError("invalid .text header")

    unused = _long_names(blob[strings:])
    entries = {}
    for field, value, section_id, kind, storage, aux in _SYMBOL.iter_unpack(blob[symbols:strings]):
        if (section_id, kind, storage, aux) != (1, 0, 2, 0):
            raise ValueError("invalid external .text label attributes")
        if field[:4] == bytes(4):
            raw = unused.pop(int.from_bytes(field[4:], "little"), None)
            if raw is None:
                raise ValueError("invalid or shared string reference")
        else:
            raw = field.rstrip(b"\0")
        name = raw.decode("ascii")
        if name in entries or offsets.get(name) != value:
            raise ValueError("duplicate, unexpected or misplaced entry label")
        entries[name] = value
    if unused or entries != offsets:
        raise ValueError("unreferenced strings or missing symbols")
    return {"offsets": offsets, "sizes": sizes, "padding": cursor - sum(sizes.values())}
