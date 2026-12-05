"""Written-rule, coordinator gating and ledger fixtures; real CCL is probed separately."""
from pathlib import Path
import json
import os
import sys
import time
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'experiments/active-observation/v1'))
import wire
import cases
import evaluator
import coordinator
from environment import StaticGraph


class FixtureExecutor:
    """Synthetic action stream for host unit tests, never a CCL capability claim."""
    identity=dict(fixture=True)
    def __init__(self,bad=None):self.bad=bad
    def execute(self,mode,input_path,folder,remaining,config,flags):
        values=[int(x) for x in Path(input_path).read_text().splitlines()]
        rid,k,version=values[3:6]
        body=[1,rid,k,version,1,0,7] if k==0 else [1,rid,k,version,2,1,0,1,7]
        output=[str(x) for x in wire.frame(200,body)+[299,0]]
        stats=dict(steps=5+k,allocation_attempts=1,allocations=1,freed_buffers=1,live_buffers=0,live_bytes=0,
            peak_bytes=100+7*k,explicit_copy_elements=0)
        payload=dict(output=output,stats=stats,fault=None)
        if self.bad=='fault':payload['fault']=dict(code='E_STEPS')
        if self.bad=='missing-stats':payload.pop('stats')
        if self.bad=='multiple':payload['output']=output+output
        if self.bad=='premature-stop':payload['output']=list(map(str,wire.frame(200,[1,rid,k,version,3,2,7])+[299,0]))
        if self.bad=='paired' and mode=='native':payload['output']=list(map(str,wire.frame(200,[1,rid,k,version,1,1,7])+[299,0]))
        if self.bad=='900':payload['output']=list(map(str,wire.frame(900,[1,11,1,1,-1,-1])+[299,0]))
        return dict(exit_code=1 if self.bad=='fault' else 0,timed_out=False,wall_ms=2.5,payload=payload)


class ActiveObservationTests(unittest.TestCase):
    def folder(self):
        root=Path(os.environ.get('ACTIVE_FIXTURES',ROOT/'target'/('active-unit-'+str(time.time_ns()))))
        root.mkdir(parents=True,exist_ok=True)
        return root/self._testMethodName

    def public(self):return dict(round_id=12,nodes=2,start=0,target=1,budget=1,strategy=1,seed=7)

    def test_manual_protocol_cases(self):
        for case in cases.protocol_cases():
            with self.subTest(case=case['name']):
                if case['manual_code'] is not None:
                    with self.assertRaises(evaluator.InputError) as caught:evaluator.parse(case['values'])
                    self.assertEqual(caught.exception.body[1],case['manual_code'])
                else:
                    state=evaluator.parse(case['values']);h=state['header']
                    if case['manual_action']==2:self.assertTrue(state['has_proof'])
                    elif case['manual_action']==3:self.assertFalse(state['has_proof'])
                    else:
                        self.assertIn(case['manual_node'],state['frontier'])

    def test_error_positions_and_unvalidated_header_identity(self):
        entries={c['name']:c for c in cases.protocol_cases()}
        for name,expected in [('truncated-header-tag',[1,11,2,1,-1,-1]),
            ('feedback-request',[1,13,20,2,10,1]),('evidence-gap-first',[1,16,29,2,10,1])]:
            with self.subTest(name=name),self.assertRaises(evaluator.InputError) as caught:evaluator.parse(entries[name]['values'])
            self.assertEqual(caught.exception.body,expected)

    def test_lcg_known_values_and_i64_bound(self):
        self.assertEqual(wire.advance(0),12345)
        self.assertEqual(wire.advance(12345),1406932606)
        self.assertLess(1103515245*2147483647+12345,9223372036854775808)

    def test_no_default_reflexivity(self):
        self.assertFalse(evaluator.truth(2,[],0,0))
        self.assertFalse(evaluator.truth(2,[[0,1]],0,0))
        self.assertTrue(evaluator.truth(2,[[0,1],[1,0]],0,0))

    def test_double_execution_is_one_observation_and_peak_is_max(self):
        env=StaticGraph(2,[[0,1]])
        folder=self.folder();result=coordinator.run_round(FixtureExecutor(),env,folder,self.public())
        self.assertEqual(result['status'],'proved');self.assertEqual(len(env.requests),1)
        self.assertEqual(result['observations'],1)
        for ledger in result['resources'].values():
            self.assertEqual(ledger['steps'],11);self.assertEqual(ledger['allocations'],2)
            self.assertEqual(ledger['array_peak_bytes'],107);self.assertEqual(ledger['execution_peaks_sum_bytes'],207)
            self.assertEqual(ledger['process_wall_ms'],5)
        self.assertTrue(evaluator.grade_round(dict(nodes=2,edges=[[0,1]]),result,folder)['passed'])

    def test_fault_even_after_full_action_never_inspects(self):
        env=StaticGraph(2,[[0,1]])
        result=coordinator.run_round(FixtureExecutor('fault'),env,self.folder(),self.public())
        self.assertEqual(result['status'],'runtime_failure');self.assertEqual(env.requests,[])

    def test_missing_statistics_never_inspects(self):
        env=StaticGraph(2,[[0,1]])
        result=coordinator.run_round(FixtureExecutor('missing-stats'),env,self.folder(),self.public())
        self.assertEqual(result['status'],'runtime_failure');self.assertFalse(env.requests)

    def test_multiple_actions_never_inspects(self):
        env=StaticGraph(2,[[0,1]])
        result=coordinator.run_round(FixtureExecutor('multiple'),env,self.folder(),self.public())
        self.assertEqual(result['status'],'protocol_failure');self.assertFalse(env.requests)

    def test_900_is_failure_not_unknown(self):
        env=StaticGraph(2,[[0,1]])
        result=coordinator.run_round(FixtureExecutor('900'),env,self.folder(),self.public())
        self.assertEqual(result['status'],'protocol_failure');self.assertEqual(result['observations'],0)

    def test_premature_unknown_is_failure(self):
        env=StaticGraph(2,[[0,1]])
        result=coordinator.run_round(FixtureExecutor('premature-stop'),env,self.folder(),self.public())
        self.assertEqual(result['status'],'protocol_failure');self.assertFalse(env.requests)

    def test_paired_mismatch_is_not_masked(self):
        env=StaticGraph(2,[[0,1]])
        result=coordinator.run_round(FixtureExecutor('paired'),env,self.folder(),self.public())
        self.assertEqual(result['status'],'protocol_failure');self.assertFalse(env.requests)

    def test_environment_failure_is_charged_not_retried(self):
        class Broken(StaticGraph):
            def inspect(self,request):
                response=super().inspect(request);response[2]+=1;return response
        env=Broken(2,[[0,1]])
        result=coordinator.run_round(FixtureExecutor(),env,self.folder(),self.public())
        self.assertEqual(result['status'],'environment_failure');self.assertEqual(result['observations'],1)
        self.assertEqual(len(env.requests),1);self.assertEqual(result['history'],[])

    def test_empty_feedback_is_charged(self):
        class StopAfterEmpty(FixtureExecutor):
            def execute(self,*args):
                r=super().execute(*args)
                values=[int(x) for x in Path(args[1]).read_text().splitlines()]
                if values[4]==1:r['payload']['output']=list(map(str,wire.frame(200,[1,12,1,1,3,1,7])+[299,0]))
                return r
        result=coordinator.run_round(StopAfterEmpty(),StaticGraph(2,[]),self.folder(),self.public())
        self.assertEqual(result['status'],'unknown');self.assertEqual(result['reason'],1)
        self.assertEqual(result['observations'],1)

    def test_ledger_cannot_be_overridden_by_extra_input_metadata(self):
        with self.assertRaises(TypeError):wire.public_input(**self.public(),history=[],hidden_graph=[[0,1]])

    def test_environment_limits_and_duplicate_edges(self):
        for nodes,edges in [(0,[]),(17,[]),(2,[[0,1],[0,1]]),(2,[[0,2]])]:
            with self.subTest(nodes=nodes,edges=edges),self.assertRaises(ValueError):StaticGraph(nodes,edges)

    def test_round_deadline_prevents_observation_after_executions(self):
        clock=[0.0]
        class DeadlineExecutor(FixtureExecutor):
            def execute(self,*args):
                self.timeout=args[4]['process_timeout_seconds']
                result=super().execute(*args)
                clock[0]+=0.6
                return result
        executor=DeadlineExecutor();env=StaticGraph(2,[[0,1]])
        config=dict(coordinator.DEFAULT,round_timeout_seconds=1)
        with patch.object(coordinator.time,'perf_counter',side_effect=lambda:clock[0]):
            result=coordinator.run_round(executor,env,self.folder(),self.public(),config)
        self.assertEqual(result['status'],'runtime_failure');self.assertFalse(env.requests)
        self.assertAlmostEqual(executor.timeout,0.4)

    def test_framing_rejects_partial_or_extra_action(self):
        for output in [['200','7'],['299','0'],['200','-1','299','0']]:
            with self.assertRaises(ValueError):wire.decode_action(output)


if __name__=='__main__':unittest.main()
