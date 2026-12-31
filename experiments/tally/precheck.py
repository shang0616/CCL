"""Finite counterfactuals. A bill is the sole simulated irreversible effect."""
import itertools
import json


def precheck():
    cases = []
    for original, ack, retry_arrives in itertools.product((0, 1), repeat=3):
        if ack and not original:
            continue
        cases.append(dict(before=original, ack=ack, retry=retry_arrives,
                          recompute=original+(1-ack)*retry_arrives,
                          register_only=original, lookup=original,
                          dedup_explicit=max(original, retry_arrives)))
    unseen = [c for c in cases if not c["ack"]]
    assert {c["before"] for c in unseen} == {0, 1}
    assert max(c["recompute"] for c in unseen) == 2
    assert max(c["dedup_explicit"] for c in cases) == 1
    # Recovery from a record alone cannot protect against a coherent rollback.
    return dict(model="not observed", cases=cases,
                sender_only="unknown", after_loss_of_both_copies="unknown")


if __name__ == "__main__":
    print(json.dumps(precheck(), indent=2))
