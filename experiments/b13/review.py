"""Read a bounded B13 transcript independently of both framing and generation code."""

from experiments.b12.review import verify as verify_pair


def _word(stream):
    value = next(stream, None)
    if type(value) is not int or not -(1 << 63) <= value < 1 << 63:
        raise ValueError("truncated or non-I64 stream")
    return value


def _field(stream, limit=134):
    length = _word(stream)
    if not 0 <= length <= limit:
        raise ValueError("field length")
    return [_word(stream) for _ in range(length)]


def _declaration(data):
    stream = iter(data)

    def name():
        return bytes(_field(stream)).decode("ascii")

    leaves = [[name(), _field(stream)] for _ in range(2)]
    export = name()
    cells = []
    count = _word(stream)
    if not 0 <= count <= len(data):
        raise ValueError("cell count")
    for _ in range(count):
        tag = _word(stream)
        if tag not in (0, 1):
            raise ValueError("cell tag")
        cells.append(name() if tag else _word(stream))
    if list(stream):
        raise ValueError("trailing declaration data")
    return [*leaves, export, cells]


def _same(a, b):
    # In particular a boolean in the request is not an integer in the frame.
    if type(a) is not type(b):
        return False
    if type(a) is list:
        return len(a) == len(b) and all(_same(x, y) for x, y in zip(a, b))
    return a == b


def _valid(decl):
    # Decide whether rejection is required before looking at the response.
    (a, first), (b, second), export, cells = decl
    if len({a, b, export}) != 3:
        return False
    for name in (a, b, export):
        if not 1 <= len(name) <= 24 or not all("a" <= c <= "z" for c in name):
            return False
    for source in (first, second):
        if len(source) not in (5, 8, 11, 14) or any(x not in (0, 1) for x in source[:2]):
            return False
        for i in range(2, len(source), 3):
            sign, operand, k = source[i:i + 3]
            if sign not in (-1, 1) or operand not in (0, 1, 2):
                return False
            if not -(1 << 31) <= k < 1 << 31 or (operand != 2 and k != 0):
                return False
    refs = [cell for cell in cells if type(cell) is str]
    return (len(cells) in (1, 2) and len(refs) == 1 and refs[0] in (a, b)
            and all(0 <= cell < 1 << 32 for cell in cells if type(cell) is int))


def _origin(history, mode, part):
    # Find the beginning of the uninterrupted run of identical inputs.
    # Never search past rejection or a change, even when old bytes reappear.
    i = len(history) - 1
    if mode:
        key = slice(None) if mode == 1 else (slice(0, 2), slice(2, 4))[part]
        while i and history[i - 1] is not None and history[i - 1][key] == history[i][key]:
            i -= 1
    return i + 1


def verify(series, mode, frame, words) -> list[dict]:
    """Check reported origins against input history. The transcript cannot prove execution."""
    if type(series) is not list or not 1 <= len(series) <= 8:
        raise ValueError("version count")
    if type(mode) is not int or mode not in (0, 1, 2):
        raise ValueError("reuse mode")
    if type(frame) is not list or type(words) is not list:
        raise ValueError("expected integer lists")
    inputs, outputs = iter(frame), iter(words)
    if (_word(inputs), _word(inputs)) != (mode, len(series)):
        raise ValueError("series header")

    history, rows = [], []
    for version, requested in enumerate(series, 1):
        decl = _declaration(_field(inputs))
        if not _same(decl, requested):
            raise ValueError("wrong input declaration", version)
        history.append(decl if _valid(decl) else None)
        if _word(outputs) != version:
            raise ValueError("output version", version)
        if history[-1] is None:
            if _word(outputs) != -1:
                raise ValueError("expected rejection", version)
            rows.append(dict(rejected=True))
            continue

        origins = [_origin(history, mode, part) for part in (0, 1)]
        if [_word(outputs), _word(outputs)] != origins:
            raise ValueError("wrong generation versions", version)
        definition = bytes(_field(outputs, 278))
        reference = bytes(_field(outputs, 176))
        for role, origin, blob in zip(("definition", "reference"), origins, (definition, reference)):
            if origin != version and blob != rows[origin - 1][role]:
                raise ValueError("changed reused object", version, role)
        # A reused reference can now point to a different section offset.
        details = verify_pair(decl, definition, reference)
        rows.append(dict(origins=origins, definition=definition, reference=reference, **details))
    if list(inputs) or list(outputs):
        raise ValueError("trailing transcript data")
    return rows
