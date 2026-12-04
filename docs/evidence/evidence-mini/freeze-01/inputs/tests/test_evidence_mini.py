"""Manual oracle and evaluator rejection tests; production runs are in the probe."""
from pathlib import Path
import importlib.util
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('mini_harness_tests', ROOT / 'experiments/evidence-mini/v1/harness.py')
harness = importlib.util.module_from_spec(spec)
spec.loader.exec_module(harness)
reference = harness.load('reference')
cases = harness.load('cases')
viewer_spec = importlib.util.spec_from_file_location('mini_view_tests', ROOT / 'tools/view_evidence_mini.py')
viewer = importlib.util.module_from_spec(viewer_spec)
viewer_spec.loader.exec_module(viewer)


def outcome(specs, proof=None):
    output = []
    for record in specs:
        payload = list(record['payload'])
        if record['kind'] == 200:
            refs = proof or []
            negative = record['negative']
            payload += [len(refs), len(negative)] + [x for pair in refs + negative for x in pair]
        if record['kind'] == 400:
            payload += [0]
        output += [str(x) for x in [record['kind'], len(payload), *payload]]
    return dict(output=output, fault=None)


class IndependentReferenceTests(unittest.TestCase):
    def test_handwritten_directed_expectations(self):
        directed = cases.directed()
        self.assertGreaterEqual(len(directed), 50)
        for case in directed:
            with self.subTest(case=case['name']):
                specs = reference.expected(case['values'])
                if case.get('manual_states') is not None:
                    self.assertEqual([r['payload'][5] for r in specs if r['kind']==200], case['manual_states'])
                if case.get('manual_reasons') is not None:
                    self.assertEqual([r['payload'][6] for r in specs if r['kind']==300], case['manual_reasons'])
                if case.get('manual_protocol') is not None:
                    self.assertEqual((specs[-1]['kind'], specs[-1]['payload'][0]), (900, case['manual_protocol']))

    def test_closure_is_not_reflexive_without_base_cycle(self):
        self.assertEqual(reference.support({},2,0,0), (0,[]))
        bases = {7:dict(version=1,source=0,sign=1,start=0,end=1,active=True)}
        self.assertEqual(reference.support(bases,2,0,0), (0,[]))
        bases[8] = dict(version=1,source=0,sign=1,start=1,end=0,active=True)
        self.assertEqual(reference.support(bases,2,0,0), (1,[]))

    def test_alternative_legal_proofs_need_not_match(self):
        events = [cases.add(0,0,1),cases.add(1,1,3),cases.add(2,0,2),cases.add(3,2,3),cases.query(0,0,3)]
        values = cases.pack(4,events)
        for proof in [[(0,1),(1,1)],[(2,1),(3,1)]]:
            self.assertTrue(reference.grade(values,outcome(reference.expected(values),proof))['passed'])

    def test_all_unknown_cannot_pass_known_supported_query(self):
        values = cases.pack(2,[cases.add(0,0,1),cases.query(0,0,1)])
        specs = reference.expected(values)
        specs[-2]['payload'][5] = 0
        result = reference.grade(values,outcome(specs))
        self.assertFalse(result['passed'])
        self.assertEqual(result['metrics']['query_states_correct'],0)

    def test_invalid_stale_candidate_acceptance_is_counted(self):
        values = cases.pack(2,[cases.add(0,0,1),cases.revoke(0),cases.candidate(0,0,1,[(0,1)])])
        specs = reference.expected(values)
        specs[-2]['payload'][5] = 1
        result = reference.grade(values,outcome(specs))
        self.assertFalse(result['passed'])
        self.assertEqual(result['metrics']['invalid_proof_acceptances'],1)
        self.assertEqual(result['metrics']['stale_proof_acceptances'],1)

    def test_stale_query_epoch_cannot_be_current(self):
        values = cases.pack(2,[cases.add(0,0,1),cases.query(0,0,1)])
        specs = reference.expected(values)
        specs[-2]['payload'][2] = 0
        result = reference.grade(values,outcome(specs,[(0,1)]))
        self.assertFalse(result['passed'])
        self.assertEqual(result['metrics']['stale_conclusions'],1)

    def test_runtime_failure_is_not_unknown_or_success(self):
        values = cases.pack(2,[cases.query(0,0,1)])
        result = reference.grade(values,dict(output=[],fault=dict(code='E_STEPS')))
        self.assertFalse(result['passed'])
        self.assertEqual(result['metrics']['queries'],1)
        self.assertEqual(result['metrics']['query_states_correct'],0)

    def test_stale_query_basis_is_detected_even_with_current_epoch(self):
        values = cases.pack(2,[cases.add(0,0,1),cases.query(0,0,1),cases.revoke(0),cases.query(1,0,1)])
        result = reference.grade(values,outcome(reference.expected(values),[(0,1)]))
        self.assertFalse(result['passed'])
        self.assertEqual(result['metrics']['stale_query_proofs'],1)
        self.assertEqual(result['metrics']['stale_proof_acceptances'],1)

    def test_longer_legal_base_cycle_with_all_negative_refs_is_allowed(self):
        values = cases.pack(1,[cases.add(0,0,0)]+[cases.add(i,0,0,-1) for i in range(1,64)]+[cases.query(0,0,0)])
        self.assertTrue(reference.grade(values,outcome(reference.expected(values),[(0,1)]*16))['passed'])

    def test_candidate_rejection_and_protocol_error_are_distinct(self):
        values = cases.pack(2,[cases.candidate(0,0,1,[(0,1)]),cases.query(0,0,1)])
        specs = reference.expected(values)
        self.assertEqual([r['kind'] for r in specs],[100,300,200,400])
        self.assertTrue(reference.grade(values,outcome(specs))['passed'])
        bad = reference.expected(cases.pack(2,[cases.candidate(0,0,1,[(64,1)])]))
        self.assertEqual([r['kind'] for r in bad],[100,900])

    def test_truncated_and_noninteger_output_is_rejected(self):
        for output in [['200','8','1'],['unknown'],['100','-1'],['901','0']]:
            self.assertFalse(reference.grade([1,1,0],dict(output=output,fault=None))['passed'])

    def test_viewer_formats_only_output_and_preserves_fault_boundary(self):
        values = cases.pack(2,[cases.query(0,0,1)])
        text = viewer.render(outcome(reference.expected(values)))
        self.assertIn('未知（状态版本0）',text)
        self.assertIn('处理完成',text)
        self.assertIn('不能作为“未知”',viewer.render(dict(output=[],fault=dict(code='E_STEPS'))))
        self.assertIn('输入整数序号',viewer.render(dict(output=['900','4','14','1','9','0'],fault=None)))


if __name__=='__main__':
    unittest.main()
