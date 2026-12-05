"""Independent written-rule evaluator. Never imported by the production CCL host.

Queries recompute a non-reflexively initialized transitive closure. No CCL
search/update/checker source is imported, translated or executed here.
"""
from copy import deepcopy
from pathlib import Path
import argparse
import json
import re


class ProtocolError(Exception):
    def __init__(self, code, event, position, epoch):
        self.payload = [code, event, position, epoch]


def check_path(bases, start, end, refs):
    """Return (reason, bad reference, inspected), independently of CCL layout."""
    if not refs:
        return 1, 0, 0
    cursor = start
    for index, (identity, version) in enumerate(refs, 1):
        evidence = bases.get(identity)
        if evidence is None:
            return 2, index, index
        if not evidence['active']:
            return 3, index, index
        if evidence['version'] != version:
            return 4, index, index
        if evidence['sign'] != 1:
            return 5, index, index
        if evidence['start'] != cursor:
            return 6, index, index
        cursor = evidence['end']
    return (0 if cursor == end else 7), 0, len(refs)


def support(bases, entities, start, end):
    # Recompute from scratch on every query; do not seed R(x,x).
    closure = [[False for _ in range(entities)] for _ in range(entities)]
    for evidence in bases.values():
        if evidence['active'] and evidence['sign'] == 1:
            closure[evidence['start']][evidence['end']] = True
    for middle in range(entities):
        for left in range(entities):
            for right in range(entities):
                closure[left][right] = closure[left][right] or (closure[left][middle] and closure[middle][right])
    negative = sorted((identity, e['version']) for identity, e in bases.items()
        if e['active'] and e['sign'] == -1 and (e['start'], e['end']) == (start, end))
    return int(closure[start][end]) + 2 * int(bool(negative)), negative


def expected(values):
    records, bases = [], {}
    epoch = 0
    event = 0
    counts = [0, 0, 0, 0, 0]
    queries, candidates = set(), set()
    entities = 0
    def fail(code, position):
        raise ProtocolError(code, event, position, epoch)
    def need(at, size):
        if len(values) - at < size:
            fail(14, len(values) + 1)
    def between(value, low, high, code, position):
        if not low <= value <= high:
            fail(code, position)
    def append(kind, payload, **extra):
        records.append(dict(kind=kind, payload=payload, **extra))
    try:
        need(0, 3)
        if values[0] != 1:
            fail(11, 1)
        entities, event_count = values[1:3]
        between(entities, 1, 16, 12, 2)
        between(event_count, 0, 128, 13, 3)
        append(100, [1, entities, event_count, 0])
        cursor = 3
        for event in range(1, event_count + 1):
            need(cursor, 1)
            op = values[cursor]
            if op == 1:
                need(cursor, 7)
                identity, source, version, sign, start, end = values[cursor + 1:cursor + 7]
                for value, low, high, code, position in [(identity, 0, 63, 16, cursor + 2),
                    (source, 0, 65535, 17, cursor + 3), (version, 1, 128, 18, cursor + 4)]:
                    between(value, low, high, code, position)
                if sign not in (-1, 1):
                    fail(19, cursor + 5)
                between(start, 0, entities - 1, 20, cursor + 6)
                between(end, 0, entities - 1, 20, cursor + 7)
                previous = bases.get(identity)
                if previous is not None and previous['active']:
                    fail(23, cursor + 2)
                if version != (previous['version'] + 1 if previous else 1):
                    fail(22, cursor + 4)
                bases[identity] = dict(source=source, version=version, sign=sign, start=start, end=end, active=True)
                cursor += 7
            elif op == 2:
                need(cursor, 3)
                identity, version = values[cursor + 1:cursor + 3]
                between(identity, 0, 63, 16, cursor + 2)
                between(version, 1, 128, 18, cursor + 3)
                if identity not in bases or not bases[identity]['active']:
                    fail(24, cursor + 2)
                if bases[identity]['version'] != version:
                    fail(25, cursor + 3)
                bases[identity]['active'] = False
                cursor += 3
            elif op == 3:
                need(cursor, 4)
                if counts[0] >= 32:
                    fail(26, cursor + 1)
                identity, start, end = values[cursor + 1:cursor + 4]
                between(identity, 0, 31, 16, cursor + 2)
                between(start, 0, entities - 1, 20, cursor + 3)
                between(end, 0, entities - 1, 20, cursor + 4)
                if identity in queries:
                    fail(21, cursor + 2)
                queries.add(identity)
                counts[0] += 1
                status, negative = support(bases, entities, start, end)
                append(200, [event, identity, epoch, start, end, status], negative=negative,
                    bases=deepcopy(bases), positive=bool(status & 1))
                cursor += 4
            elif op == 4:
                need(cursor, 5)
                identity, start, end, size = values[cursor + 1:cursor + 5]
                between(identity, 0, 127, 16, cursor + 2)
                between(start, 0, entities - 1, 20, cursor + 3)
                between(end, 0, entities - 1, 20, cursor + 4)
                between(size, 0, 16, 27, cursor + 5)
                need(cursor, 5 + 2 * size)
                refs = list(zip(values[cursor + 5:cursor + 5 + 2 * size:2], values[cursor + 6:cursor + 5 + 2 * size:2]))
                for index, (ref_id, version) in enumerate(refs):
                    between(ref_id, 0, 63, 16, cursor + 6 + 2 * index)
                    between(version, 1, 128, 18, cursor + 7 + 2 * index)
                if identity in candidates:
                    fail(21, cursor + 2)
                candidates.add(identity)
                reason, bad, inspected = check_path(bases, start, end, refs)
                counts[1] += 1
                counts[2 if reason == 0 else 3] += 1
                counts[4] += inspected
                append(300, [event, identity, epoch, start, end, int(reason == 0), reason, bad, size]
                    + [v for pair in refs for v in pair], stale_rejection=reason in (3, 4))
                cursor += 5 + 2 * size
            else:
                fail(15, cursor + 1)
            if op in (1, 2):
                old_epoch = epoch
                epoch += 1
                e = bases[identity]
                append(110, [event, epoch, op, identity, e['source'], e['version'], e['sign'], e['start'], e['end'], int(e['active'])])
                append(111, [event, old_epoch, epoch])
        event = event_count + 1
        if cursor != len(values):
            fail(28, cursor + 1)
        append(400, [event_count, epoch, *counts], edge_check_bound=counts[0] * entities * 64)
    except ProtocolError as error:
        append(900, error.payload)
    return records


def frames(output):
    if any(not isinstance(x, str) or not re.fullmatch(r'-?(0|[1-9][0-9]*)', x) for x in output):
        raise ValueError('output must be canonical integer lines')
    numbers = [int(x) for x in output]
    result, cursor = [], 0
    while cursor < len(numbers):
        if len(numbers) - cursor < 2:
            raise ValueError('truncated record header')
        kind, size = numbers[cursor:cursor + 2]
        if kind not in (100, 110, 111, 200, 300, 400, 900) or not 0 <= size <= 168 or len(numbers) - cursor - 2 < size:
            raise ValueError('invalid/truncated record frame')
        result.append(dict(kind=kind, payload=numbers[cursor + 2:cursor + 2 + size]))
        cursor += 2 + size
    return result


def grade(values, outcome):
    specs = expected(values)
    query_specs = [r for r in specs if r['kind'] == 200]
    metrics = dict(queries=len(query_specs), query_states_correct=0, determinate_queries=sum(r['payload'][5] != 0 for r in query_specs),
        determinate_completed=0, invalid_proof_acceptances=0, stale_proof_acceptances=0, stale_conclusions=0,
        invalid_generated_proofs=0, stale_query_proofs=0, unknown_queries=sum(r['payload'][5] == 0 for r in query_specs),
        unknown_correct=0, conflict_queries=sum(r['payload'][5] == 3 for r in query_specs), conflict_correct=0,
        candidate_rejections=sum(r['kind'] == 300 and not r['payload'][5] for r in specs),
        stale_candidate_rejections=sum(r.get('stale_rejection', False) for r in specs))
    errors, rows = [], []
    if outcome.get('fault'):
        return dict(passed=False, errors=['runtime Fault is not an unknown answer'], metrics=metrics, queries=[])
    try:
        actual = frames(outcome.get('output', []))
    except (ValueError, TypeError) as error:
        return dict(passed=False, errors=[str(error)], metrics=metrics, queries=[])
    if len(actual) != len(specs):
        errors.append(f'record count {len(actual)} != {len(specs)}')
    for index, spec in enumerate(specs):
        got = actual[index] if index < len(actual) else dict(kind=None, payload=[])
        a, b = got['payload'], spec['payload']
        same = got['kind'] == spec['kind']
        if spec['kind'] == 200:
            status_correct = same and len(a) >= 8 and a[:6] == b
            witness = False
            stale_basis = False
            if same and len(a) >= 8:
                size, negatives = a[6:8]
                if len(a) == 8 + 2 * (size + negatives) and 0 <= size <= 16 and 0 <= negatives <= 64:
                    refs = list(zip(a[8:8 + 2 * size:2], a[9:8 + 2 * size:2]))
                    negrefs = list(zip(a[8 + 2 * size::2], a[9 + 2 * size::2]))
                    path_reason = check_path(spec['bases'], b[3], b[4], refs)[0]
                    positive_ok = size > 0 and path_reason == 0 if spec['positive'] else size == 0
                    stale_basis = bool(refs) and path_reason in (3,4)
                    stale_basis = stale_basis or any(identity in spec['bases'] and
                        (not spec['bases'][identity]['active'] or spec['bases'][identity]['version'] != version)
                        for identity,version in negrefs)
                    witness = positive_ok and sorted(negrefs) == spec['negative']
                if a[2] != b[2] or stale_basis:
                    metrics['stale_conclusions'] += 1
            if stale_basis:
                metrics['stale_query_proofs'] += 1
                metrics['stale_proof_acceptances'] += 1
            if spec['positive'] and not witness:
                metrics['invalid_generated_proofs'] += 1
            passed = status_correct and witness
            metrics['query_states_correct'] += int(status_correct)
            metrics['determinate_completed'] += int(passed and b[5] != 0)
            metrics['unknown_correct'] += int(passed and b[5] == 0)
            metrics['conflict_correct'] += int(passed and b[5] == 3)
            rows.append(dict(event=b[0], query=b[1], epoch=b[2], expected_state=b[5], passed=passed, witness_valid=witness))
        elif spec['kind'] == 400:
            passed = same and len(a) == 8 and a[:7] == b and 0 <= a[7] <= spec['edge_check_bound']
        else:
            passed = same and a == b
            if spec['kind'] == 300 and same and len(a) >= 6 and not b[5] and a[5] == 1:
                metrics['invalid_proof_acceptances'] += 1
                metrics['stale_proof_acceptances'] += int(spec['stale_rejection'])
        if not passed:
            errors.append(f'record {index + 1} kind {spec["kind"]} mismatch')
    return dict(passed=not errors, errors=errors, metrics=metrics, queries=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('integers', type=Path)
    parser.add_argument('outcome_json', type=Path)
    args = parser.parse_args()
    # Evaluation CLI, never a production preprocessor. Semantic cases use already
    # valid integer files; runtime-format fault cases are assessed separately.
    values = [int(x) for x in args.integers.read_text('utf-8-sig').splitlines()]
    result = grade(values, json.loads(args.outcome_json.read_text('utf-8')))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
