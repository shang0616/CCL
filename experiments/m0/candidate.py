"""M0. Trusted finite public constructors, controlled same-type row edits. No world data."""
from struct import Struct
from time import perf_counter_ns as now

# I64, fact, flag, add, conjunction, disjunction, select
KINDS = b'ippippi'
SIG = (b'', b'', b'', b'ii', b'pp', b'pp', b'pii')
ARITY = (1, 2, 1, 2, 2, 2, 3)
FIXED = Struct('<IBqqq')
EDGE = Struct('<IBqqq3s')
NAMES = ('int', 'fact', 'flag', 'add', 'and', 'or', 'if')
MAX = 2**63 - 1


class Reject(Exception):
    pass


class Packed:
    """Fixed stride instruction stream with stable handle to byte offset."""
    def encode(self, k, row):
        return FIXED.pack(k, *row, *([0] * (4-len(row))))

    def decode(self, wire):
        k, op, *args = FIXED.unpack(wire)
        return k, (op, *args[:ARITY[op]])

    def build(self, records):
        self.data = bytearray().join(wire for k, row, wire in records)
        self.index = {k: i*FIXED.size for i, (k, _, _) in enumerate(records)}

    def put(self, k, row, wire):
        start = self.index[k]
        self.data[start:start+FIXED.size] = wire

    def fetch(self, k):
        _, op, *args = FIXED.unpack_from(self.data, self.index[k])
        return (op, *args[:ARITY[op]])

    def row(self, k):
        return self.fetch(k)

    @staticmethod
    def link(k):
        return k


class Port:
    __slots__ = ('key', 'kind', 'args')

    def __init__(self, k, op):
        self.key = k
        self.kind = KINDS[op]


class Graph:
    """Shared nodes; operands are direct typed port references, not table offsets."""
    def encode(self, k, row):
        return EDGE.pack(k, *row, *([0] * (4-len(row))), SIG[row[0]])

    def decode(self, wire):
        k, op, a, b, c, sig = EDGE.unpack(wire)
        if sig.rstrip(b'\0') != SIG[op]:
            raise Reject("type")
        return k, (op, *(a, b, c)[:ARITY[op]])

    def build(self, records):
        self.index = {k: Port(k, row[0]) for k, row, wire in records}
        for k, row, wire in records:
            self.put(k, row, wire)

    def put(self, k, row, wire):
        op = row[0]
        self.index[k].args = row if op < 3 else (op, *(self.index[j] for j in row[1:]))

    def link(self, k):
        return self.index[k]

    @staticmethod
    def fetch(port):
        return port.args

    def row(self, k):
        row = self.index[k].args
        return row if row[0] < 3 else (row[0], *(p.key for p in row[1:]))


class Text:
    """Line-addressed source; cached parse tree per line, no full lex on a local write."""
    def encode(self, k, row):
        return (' '.join([str(k), NAMES[row[0]], *map(str, row[1:])]) + '\n').encode('ascii')

    def decode(self, wire):
        k, op, *args = wire.split()
        return int(k), (NAMES.index(op.decode('ascii')), *map(int, args))

    def build(self, records):
        self.index = {k: i for i, (k, _, _) in enumerate(records)}
        self.lines = [(wire, row) for _, row, wire in records]

    def put(self, k, row, wire):
        self.lines[self.index[k]] = (wire, row)

    def fetch(self, k):
        return self.lines[self.index[k]][1]

    row = fetch
    link = staticmethod(Packed.link)


def dependencies(row):
    return row[1:] if row[0] >= 3 else ()


def validate(patch, get, fresh):
    """Validate all changed edges against the trial overlay before touching live state."""
    done, active = set(), set()

    def visit(k):
        if k in active:
            raise Reject("cycle")
        if k in done:
            return
        active.add(k)
        for j in dependencies(get(k)):
            visit(j)
        done.add(k)
        active.remove(k)

    for k, row in patch.items():
        op = row[0]
        if len(row) != ARITY[op] + 1:
            raise Reject("type")
        if fresh is not None and KINDS[op] != KINDS[fresh(k)[0]]:
            raise Reject("type")
        if op == 0 and not -2**63 <= row[1] <= MAX:
            raise Reject("range")
        if op == 1 and (row[1] <= 0 or row[1] & (row[1]-1) or row[2] not in (0, 1)):
            raise Reject("type")
        if op == 2 and row[1] not in (0, 1):
            raise Reject("type")
        for j, kind in zip(dependencies(row), SIG[op], strict=True):
            if KINDS[get(j)[0]] != kind:
                raise Reject("type")
    try:
        for k in patch:
            visit(k)
    finally:
        visit = None  # release recursive closure including overlay before the next edit


def minimal(items):
    ordered = sorted(set(items))
    result = []
    for v in ordered:
        if not any((v & s) == s for s in result):
            result.append(v)
    return result


class Engine:
    def __init__(self, method, public, metrics):
        self.store = {'A': Packed, 'B': Graph, 'T': Text}[method[0]]()
        self.local = method[1] == 'I'
        self.roots = public['roots']
        self.version = 0
        self.m = metrics
        self.m['wire'] += len(self.roots) * 4
        self.load({k: tuple(row) for k, *row in public['rows']}, True)

    def read(self, k):
        self.m['reads'] += 1
        return self.store.row(k)

    def load(self, changes, initial=False):
        full = initial or not self.local
        if not initial and not self.local:
            changes = {k: changes[k] if k in changes else self.read(k) for k in self.store.index}
        packets = []
        for k, row in changes.items():
            packet = self.store.encode(k, row)
            self.m['wire'] += len(packet)
            packets.append((*self.store.decode(packet), packet))
        patch = {k: row for k, row, wire in packets}

        def lookup(k):
            if k in patch:
                return patch[k]
            if full or k not in self.store.index:
                raise Reject("range")
            return self.read(k)

        validate(patch, lookup, None if initial else self.read)
        if full:
            self.store.build(packets)
            self.memo = {}
            if self.local:
                self.users = {k: set() for k in patch}
                for k, row in patch.items():
                    for j in dependencies(row):
                        self.users[j].add(k)
            return
        dirty = set(patch)
        stack = list(dirty)
        while stack:
            for parent in self.users[stack.pop()]:
                if parent not in dirty:
                    stack.append(parent)
                    dirty.add(parent)
        for k in dirty:
            self.memo.pop(self.store.link(k), None)
        for k, row, wire in packets:
            for j in set(dependencies(self.read(k))):
                self.users[j].remove(k)
            for j in dependencies(row):
                self.users[j].add(k)
            self.store.put(k, row, wire)

    def evaluate(self, ref):
        if ref in self.memo:
            return self.memo[ref]
        self.m['recomputed'] += 1
        self.m['reads'] += 1
        op, *args = self.store.fetch(ref)
        if op == 0:
            value = args[0]
        elif op == 1:
            value = [args[0]] if args[1] else []
        elif op == 2:
            value = [0] if args[0] else []
        elif op == 6:
            port = 1 if self.evaluate(args[0]) else 2
            value = self.evaluate(args[port])
            if isinstance(value, str):
                value = str(port) + value
        else:
            left = self.evaluate(args[0])
            if isinstance(left, str):
                value = '0' + left
            else:
                right = self.evaluate(args[1])
                if isinstance(right, str):
                    value = '1' + right
                elif op == 3:
                    value = left + right
                    if not -2**63 <= value <= MAX:
                        value = ''
                elif op == 4:
                    value = minimal(a | b for a in left for b in right)
                else:
                    value = minimal(left + right)
        self.memo[ref] = value
        return value

    def observe(self):
        values = [self.evaluate(self.store.link(k)) for k in self.roots]
        return [['E_OVERFLOW', v] if isinstance(v, str) else v for v in values]

    def commit(self, rows, expected, allowed):
        if not allowed:
            raise Reject("permission")
        if expected != self.version:
            raise Reject("stale")
        if not all(k in self.store.index for k in rows):
            raise Reject("range")
        self.load(rows)
        self.version += 1

    def project(self):
        # Probe the guard's selected operation, without reading evaluation labels.
        root = self.roots[3]
        node = self.read(root)
        flag = self.read(node[1])
        chosen = node[2] if flag[1] else node[3]
        cause = self.read(chosen)
        path = [(root, node), (node[1], flag), (chosen, cause)]
        path.extend((j, self.read(j)) for j in dependencies(cause))
        self.m['queries'] += len(path)
        self.m['project_bytes'] += sum(len(self.store.encode(k, r)) for k, r in path)
        return path


def resolve(engine, goal, journal):
    # No numerical target ID, expected outcome, seed or future edit enters this controller.
    _, focus, shared, guard = engine.roots
    get = engine.read
    if goal in ('discard', 'undo', 'restore'):
        return journal
    if goal == 'fork':
        leaf = (1, 8, 1) if get(shared)[0] == 4 else (0, 0)
        alt, = [k for k in engine.store.index if get(k) == leaf]
        op, *ports = get(focus)
        return {focus: (op, *(alt if j == shared else j for j in ports))}
    if goal == 'revise':
        if get(shared)[0] == 4:
            return {k: (1, 1, 0) for k in engine.store.index if get(k) == (1, 1, 1)}
        low = min(get(shared)[1:], key=lambda j: get(j)[1])
        return {low: (0, get(low)[1]+7)}
    flag = get(guard)[1]
    if goal == 'trip':
        return {flag: (2, 1)}
    if goal == 'range':
        return {focus: (get(focus)[0], 0, shared)}
    if goal == 'type':
        op = get(focus)[0]
        return {focus: (op, guard if op == 5 else flag, shared)}
    if goal == 'cycle':
        return {focus: (get(focus)[0], focus, shared)}
    return {flag: (2, 1)}


GOALS = ('fork','discard','revise','undo','trip','restore','permission','stale','range','type','cycle')


def episode(method, public, audit=False):
    m = dict(wire=0, reads=0, recomputed=0, queries=0, project_bytes=0)
    split = dict(build=0, lookup=0, update=0, evaluate=0, project=0, release=0)
    start = now()
    engine = Engine(method, public, m)
    split['build'] = now()-start
    states, trail = [], []

    def observe(status, edits):
        t = now()
        values = engine.observe()
        split['evaluate'] += now()-t
        t = now()
        path = engine.project()
        split['project'] += now()-t
        states.append([status, sorted(edits), values])
        if audit:
            snapshot = {k: engine.store.row(k) for k in engine.store.index}
            trail.append(dict(version=engine.version, projection=path, snapshot=snapshot,
                              counters=m.copy(), cached=len(engine.memo)))

    observe('built', {})
    # Private branch: retain immutable parent content; release after verified rollback.
    t = now()
    parent = tuple((k, engine.read(k)) for k in engine.store.index)
    split['build'] += now()-t
    journal = {}
    for goal in GOALS:
        t = now()
        patch = resolve(engine, goal, journal)
        previous = {k: engine.read(k) for k in patch}
        split['lookup'] += now()-t
        t = now()
        try:
            engine.commit(patch, engine.version - int(goal == 'stale'), goal != 'permission')
        except Reject as exc:
            status, edits = str(exc), {}
        else:
            status, edits = goal, patch
            journal = previous
        if goal == "discard":
            if any(engine.read(k) != old for k, old in parent):
                raise RuntimeError("branch leaked")
            del parent
        split['update'] += now()-t
        observe(status, edits)
    t = now()
    del engine
    split['release'] += now()-t
    return states, trail, m, split
