"""Evaluation side only. Structural diff, normalized replay, control mutations and S0 bridge."""
import copy
import json
from pathlib import Path
import subprocess
from time import perf_counter_ns

import candidate
import world

METHODS = ("AF","BI","TF","AI","BF","TI")


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def replay(rows, roots):
    """Common backend for normalized rows; no candidate store or caches."""
    def evaluate(k, path):
        op, *a = rows[k]
        if op == 0:
            return a[0]
        if op == 1:
            return [{a[0]}] if a[1] else []
        if op == 2:
            return bool(a[0])
        if op == 6:
            index = 1 if evaluate(a[0], path+'0') else 2
            return evaluate(a[index], path+str(index))
        l = evaluate(a[0], path+'0')
        r = evaluate(a[1], path+'1')
        if op == 3:
            if (l+r+2**63) >> 64:
                raise OverflowError(path)
            return l+r
        proofs = l+r if op == 5 else [x | y for x in l for y in r]
        return [x for x in proofs if not any(y < x for y in proofs)]

    answers = []
    for root in roots:
        try:
            value = evaluate(root, '')
            answers.append(sorted({sum(x) for x in value}) if isinstance(value, list) else value)
        except OverflowError as err:
            answers.append(['E_OVERFLOW', str(err)])
    return answers


def audit(public, roles, method, expected):
    wanted, snapshots = expected
    got, trail, counters, splits = candidate.episode(method, public, True)
    require(got == wanted, dict(method=method, actual=got, expected=wanted))
    steps, previous = [], snapshots[0]
    roots = public['roots']
    for i, (actual, target) in enumerate(zip(trail, snapshots, strict=True)):
        data = actual.pop('snapshot')
        require(data == target, ('content mismatch', method, i))
        require(actual['version'] == min(i, 6), 'version drift')
        guard = roots[-1]
        condition, yes, no = target[guard][1:]
        selected = yes if target[condition][1] else no
        path = [guard, condition, selected]
        if selected == yes:
            path.extend(target[yes][1:])
        require(actual['projection'] == [(k, target[k]) for k in path], 'wrong causal projection')
        start = perf_counter_ns()
        normalized = replay(data, roots)
        actual['replay_ns'] = perf_counter_ns()-start
        require(normalized == wanted[i][2], ('replay mismatch', method, i))
        actual['diff'] = [[k, previous[k], data[k]] for k in sorted(data) if previous[k] != data[k]]
        require([d[0] for d in actual['diff']] == got[i][1], 'incorrect change set')
        previous = data
        steps.append(actual)
    return dict(steps=steps, states=got, counts=counters, audit_wall_parts_ns=splits)


def controls():
    # Hand calculation: (a & b) | c. Witness also exposed. Disable root a.
    tests = []
    for kind, before, after in [('proof-alias',[1],[]), ('proof-independent',[3,4],[4]),
                                ('arithmetic-0',None,None)]:
        p, meta = world.make(987, 'fanout', 12, kind)
        expected = world.reference(p, meta)
        states = expected[0]
        if before is not None:
            require(states[0][2][1] == before and states[3][2][1] == after, "manual proof")
            require(states[1][2][2] == [3], 'fork affects witness')
        require(states[0][2][-1] == 42 and states[5][2][-1] == ["E_OVERFLOW","1"], "lazy")
        q, other = world.make(987, 'fanout', 12, kind, 2)
        renamed = world.reference(q, other)
        require([s[2] for s in states] == [s[2] for s in renamed[0]], 'order shortcut')
        mutations = []
        for mode in METHODS:
            for data, pos, gold in [(p,meta,expected),(q,other,renamed)]:
                audit(data, pos, mode, gold)
            for reason in ('lost_dependency','aliased_write','eager_fault'):
                # Feed a real candidate modified in memory; evaluator must reject it.
                class Mutant(candidate.Engine):
                    def commit(self, rows, version, allowed):
                        if reason == 'aliased_write' and self.version == 0:
                            self.saved = self.read(self.roots[2])
                            rows = {**rows, self.roots[2]: self.read(meta['alt'])}
                        elif reason == 'aliased_write' and self.version == 1:
                            rows = {**rows, self.roots[2]: self.saved}
                        saved = {k: self.memo[self.store.link(k)] for k in self.store.index
                                 if self.store.link(k) in self.memo}
                        super().commit(rows, version, allowed)
                        if reason == 'lost_dependency' and self.version == 3:
                            self.memo.update({self.store.link(k): v for k,v in saved.items()})

                    def observe(self):
                        values = super().observe()
                        if reason == 'eager_fault' and self.version == 0:
                            values[-1] = ['E_OVERFLOW','1']
                        return values

                base = candidate.Engine
                try:
                    candidate.Engine = Mutant
                    try:
                        audit(p, meta, mode, expected)
                    except ValueError as exc:
                        failure = exc.args[0]
                        require(isinstance(failure,dict) and 'actual' in failure, 'wrong rejection')
                        mismatch = next(j for j, (a,b) in enumerate(zip(failure['actual'],states))
                                        if a != b)
                        require(mismatch == {'lost_dependency':3,'aliased_write':1,'eager_fault':0}[reason],
                                'wrong rejection step')
                        mutations.append([mode, reason, mismatch, failure['actual'][mismatch]])
                    else:
                        raise AssertionError(('missed mutation',mode,reason))
                finally:
                    candidate.Engine = base
        # Wrong same-type hookup with equal record count.
        wrong = copy.deepcopy(p)
        for row in wrong['rows']:
            if row[0] == p['roots'][1]:
                row[row.index(p['roots'][2])] = meta['alt']
        for mode in METHODS:
            e = candidate.Engine(mode, wrong, dict(wire=0, reads=0, recomputed=0))
            require(e.observe() != states[0][2], "wrong wiring indistinguishable")
        tests.append(dict(kind=kind, public=p, expected=states, renamed=q,
                          wrong=wrong, mutations=mutations))
    return tests


def s0(exe, folder):
    # Exact intersection of guard laziness, checked arithmetic and the two shared outputs.
    records = []
    for enabled in (False, True):
        src = ("#!ccl locale=en\nfn main():\n    let w = -3 + 10\n    print(w)\n"
               "    print(w + 4)\n    if " + str(enabled).lower() + ":\n"
               "        print(9223372036854775807 + 1)\n        return\n    print(42)\n")
        path = folder / ("guard-" + str(int(enabled)) + ".cclng")
        path.write_text(src, encoding="utf-8")
        t = perf_counter_ns()
        proc = subprocess.run([exe,'run',path,'--no-project','--json'], capture_output=True, timeout=5)
        records.append(dict(program=src, process_inclusive_ns=perf_counter_ns()-t, code=proc.returncode,
                            stdout=proc.stdout.decode(), stderr=proc.stderr.decode()))
        (folder / 's0.json').write_text(json.dumps(records), encoding="utf-8")
        result = json.loads(proc.stdout)
        require(proc.returncode == int(enabled) and result['output'] == (['7','11'] if enabled else ['7','11','42'])
                and (result['fault']['code'] == 'E_OVERFLOW' if enabled else result['fault'] is None),
                'S0 differential')
    return records
