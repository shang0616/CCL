"""Input authoring for the micro-world. No production computation or grading.

directed() is for development; holdouts() must only be invoked after a recorded
freeze and a passing directed run. It does not import the reference evaluator.
"""
import random


def add(identity, start, end, sign=1, version=1, source=7):
    return [1, identity, source, version, sign, start, end]


def revoke(identity, version=1):
    return [2, identity, version]


def query(identity, start, end):
    return [3, identity, start, end]


def candidate(identity, start, end, refs):
    return [4, identity, start, end, len(refs)] + [x for pair in refs for x in pair]


def pack(entities, events):
    return [1, entities, len(events)] + [x for event in events for x in event]


def directed():
    cases = []
    def case(name, entities, events, statuses=None, reasons=None, protocol=None):
        cases.append(dict(name=name, values=pack(entities, events), manual_states=statuses,
            manual_reasons=reasons, manual_protocol=protocol))
    case('demo', 3, [query(0,0,2), add(0,0,1), add(1,1,2,source=8), query(1,0,2),
        candidate(0,0,2,[(0,1),(1,1)]), add(2,0,2,-1,source=9), query(2,0,2), revoke(1),
        query(3,0,2), candidate(1,0,2,[(0,1),(1,1)]), add(1,1,2,version=2,source=8),
        candidate(2,0,2,[(0,1),(1,1)]), query(4,0,2), revoke(2), query(5,0,2)],
        [0,1,3,2,3,1], [0,3,4])
    case('nonempty-transitivity-and-cycles',4,[add(0,0,1),query(0,0,1),query(1,1,0),query(2,0,0),
        add(1,1,2),query(3,0,2),add(2,2,0),query(4,0,0),query(5,2,2),query(6,3,3)], [1,0,0,1,1,1,0])
    case('negative-is-exact-no-explosion',3,[add(0,0,1,-1),add(1,1,2,-1),query(0,0,2),query(1,0,1),
        query(2,1,2),add(2,0,1),query(3,0,1),query(4,2,0)], [0,2,2,3,0])
    case('upstream-conflict-keeps-actual-premises',3,[add(0,0,1),add(1,0,1,-1),add(2,1,2),query(0,0,2),query(1,0,1)], [1,3])
    case('alternative-path-after-revocation',4,[add(0,0,1),add(1,1,3),add(2,0,2),add(3,2,3),query(0,0,3),
        revoke(1),query(1,0,3),revoke(3),query(2,0,3)], [1,1,0])
    case('independent-duplicate-supports',2,[add(0,0,1),add(1,0,1,source=8),query(0,0,1),revoke(0),query(1,0,1),
        revoke(1),query(2,0,1)], [1,1,0])
    case('old-id-version-does-not-authorize-correction',3,[add(0,0,1),candidate(0,0,1,[(0,1)]),revoke(0),
        candidate(1,0,1,[(0,1)]),add(0,1,2,version=2),candidate(2,0,1,[(0,1)]),candidate(3,0,1,[(0,2)]),
        query(0,0,1),query(1,1,2)], [0,1], [0,3,4,6])
    case('conflict-clears-one-support-at-a-time',2,[add(0,0,1),add(1,0,1,-1),add(2,0,1,-1),query(0,0,1),
        revoke(1),query(1,0,1),revoke(2),query(2,0,1),revoke(0),query(3,0,1)], [3,3,1,0])
    case('all-candidate-rejection-kinds',4,[add(0,0,1),add(1,1,2),add(2,2,3,-1),
        candidate(0,0,0,[]),candidate(1,0,1,[(63,1)]),candidate(2,0,1,[(0,2)]),candidate(3,2,3,[(2,1)]),
        candidate(4,0,2,[(1,1),(0,1)]),candidate(5,0,3,[(0,1),(1,1)]),candidate(6,0,2,[(0,1),(1,1)])], [], [1,2,4,5,6,7,0])
    case('no-circular-candidate-foundation',2,[candidate(0,0,0,[(1,1)]),candidate(1,0,0,[(0,1)]),query(0,0,0)], [0], [2,2])
    case('real-base-cycle-and-repeated-base-edge',2,[add(0,0,0),candidate(0,0,0,[(0,1)]*16),query(0,0,0),query(1,1,1)], [1,0], [0])
    ring = [add(i,i,(i+1)%16,source=65535) for i in range(16)]
    case('sixteen-entity-cycle-and-proof',16,ring+[query(0,0,0),candidate(0,0,0,[(i,1) for i in range(16)]),query(1,0,15)], [1,1], [0])
    case('all-sixty-four-negative-slots-and-thirty-two-queries',2,[add(i,0,1,-1,source=0) for i in range(64)]
        +[query(i,0,1) for i in range(32)], [2]*32)
    case('max-128-update-events',1,[event for i in range(1,65) for event in [add(0,0,0,version=i),revoke(0,i)]], [])
    case('max-128-candidate-ids',1,[candidate(i,0,0,[]) for i in range(128)], [], [1]*128)
    case('empty-world-zero-events',1,[], [])
    case('max-thirty-two-unknown-queries',1,[query(i,0,0) for i in range(32)], [0]*32)
    case('joint-experimental-limits',16,ring+[add(i,0,0,-1) for i in range(16,64)]
        +[query(i,0,0) for i in range(32)]
        +[candidate(i,0,0,[(edge,1) for edge in range(16)]) for i in range(32)], [3]*32, [0]*32)
    # Same current world; extra event tests total submission/checking overhead,
    # including input/protocol/alloc/output, never a pure-checker kernel claim.
    case('verification-cost-base',16,ring+[query(0,0,0)], [1])
    case('verification-cost-with-candidate',16,ring+[query(0,0,0),candidate(0,0,0,[(i,1) for i in range(16)])], [1], [0])
    for name, values, code in [('short-header',[1,2],14),('header-version',[2,1,0],11),
        ('entity-count-zero',[1,0,0],12),('entity-count-17',[1,17,0],12),
        ('event-count-negative',[1,1,-1],13),('event-count-129',[1,1,129],13),
        ('missing-event',[1,1,1],14),('unknown-op',[1,1,1,99],15),('trailing-values',[1,1,0,42],28),
        ('missing-add-fields',[1,2,1,1,0],14),('missing-revoke-version',[1,2,1,2,0],14),
        ('missing-query-end',[1,2,1,3,0,0],14),('missing-proof-header',[1,2,1,4,0],14),
        ('missing-proof-reference-version',[1,2,1,4,0,0,1,1,0],14)]:
        cases.append(dict(name=name,values=values,manual_protocol=code))
    for name,event,code in [('id-negative',add(-1,0,1),16),('id-64',add(64,0,1),16),
        ('source-negative',add(0,0,1,source=-1),17),('source-high',add(0,0,1,source=65536),17),
        ('version-zero',add(0,0,1,version=0),18),('version-129',add(0,0,1,version=129),18),
        ('sign-zero',add(0,0,1,sign=0),19),('start-negative',add(0,-1,1),20),
        ('end-large-i64',add(0,0,9223372036854775807),20),('initial-version-two',add(0,0,1,version=2),22),
        ('query-id-32',query(32,0,1),16),('candidate-id-128',candidate(128,0,1,[]),16),
        ('reference-id-64',candidate(0,0,1,[(64,1)]),16),('reference-version-zero',candidate(0,0,1,[(0,0)]),18),
        ('proof-length-negative',[4,0,0,1,-1],27),('proof-length-seventeen',[4,0,0,1,17],27),
        ('proof-length-i64-max',[4,0,0,1,9223372036854775807],27),('revoke-never-used',revoke(63),24)]:
        case(name,2,[event],protocol=code)
    for name,events,code in [('active-slot-overwrite',[add(0,0,1),add(0,1,0,version=2)],23),
        ('revoke-wrong-version',[add(0,0,1),revoke(0,2)],25),
        ('revoke-twice',[add(0,0,1),revoke(0),revoke(0)],24),
        ('reuse-old-version',[add(0,0,1),revoke(0),add(0,1,0)],22),
        ('skip-next-version',[add(0,0,1),revoke(0),add(0,1,0,version=3)],22),
        ('duplicate-query-id',[query(0,0,1),query(0,1,0)],21),
        ('duplicate-candidate-id',[candidate(0,0,1,[]),candidate(0,0,1,[])],21),
        ('query-limit-33',[query(i,0,1) for i in range(32)]+[query(0,1,0)],26)]:
        case(name,2,events,protocol=code)
    return cases


def holdouts(seed, total=32):
    rng = random.Random(seed)
    result = []
    for trial in range(total):
        n = rng.randint(3,16)
        entities = rng.sample(range(n),n)
        ids = rng.sample(range(64),64)
        edge_ids = ids[:n-1]
        negative, duplicate = ids[n-1:n+1]
        events = [query(0,entities[0],entities[-1])]
        for i, identity in enumerate(edge_ids):
            events.append(add(identity,entities[i],entities[i+1],source=rng.randrange(65536)))
        refs = [(identity,1) for identity in edge_ids]
        events += [query(1,entities[0],entities[-1]),candidate(0,entities[0],entities[-1],refs),
            add(negative,entities[0],entities[-1],-1,source=rng.randrange(65536)),query(2,entities[0],entities[-1]),
            add(duplicate,entities[0],entities[1],source=rng.randrange(65536))]
        pivot = rng.randrange(len(edge_ids))
        old_id = edge_ids[pivot]
        negative_first = bool(rng.randrange(2))
        qid = 3
        if negative_first:
            events += [revoke(negative),query(qid,entities[0],entities[-1])]
            qid += 1
        events += [revoke(old_id),query(qid,entities[0],entities[-1]),candidate(1,entities[0],entities[-1],refs)]
        qid += 1
        replacement_end = entities[pivot+1] if rng.randrange(2) else rng.randrange(n)
        events += [add(old_id,entities[pivot],replacement_end,version=2,source=rng.randrange(65536)),
            candidate(2,entities[0],entities[-1],refs)]
        revised = [(identity,2 if identity==old_id else 1) for identity in edge_ids]
        events += [candidate(3,entities[0],entities[-1],revised),query(qid,entities[0],entities[-1])]
        qid += 1
        if not negative_first:
            events.append(revoke(negative))
        events.append(query(qid,entities[0],entities[-1]))
        qid += 1
        extras = ids[n+1:n+7]
        rng.shuffle(extras)
        for identity in extras:
            events.append(add(identity,rng.randrange(n),rng.randrange(n),rng.choice([-1,1]),source=rng.randrange(65536)))
            if rng.randrange(2):
                events.append(query(qid,rng.randrange(n),rng.randrange(n)))
                qid += 1
        # A real closing edge changes relation combinations and reflexive support.
        events += [add(ids[n+7],entities[-1],entities[0]),query(qid,entities[0],entities[0])]
        result.append(dict(name=f'holdout-{trial:02}',values=pack(n,events),seed=seed,trial=trial,
            entity_permutation=entities,evidence_permutation=ids,pivot=pivot,replacement_end=replacement_end,
            revocation_order='negative-then-positive' if negative_first else 'positive-then-negative'))
    return result
