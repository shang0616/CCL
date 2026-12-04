"""Narrow span-strategy investigation; no product capability or goal promotion."""
import json

CURRENT='docs/evidence/s3/verification/final-02/results.json'
STATIC='docs/evidence/s3/analysis-final-batch/results.json'
CALIBRATION='docs/evidence/s3/analysis-final-lowrate/results.json'


def reconcile(root,rows):
    assert json.loads((root/CURRENT).read_text('utf-8'))['passed']
    for r in rows:
        if r['id']=='G-04':
            r.update(subset_status='cold位置策略单项汇编/采样与仪器校准完成；竞争力未验证',
                experiment_status='真实位置store减少；公共检查/句柄热点保留；观测者效应和采样失败均报告，eager默认不变',
                current_module='tools/span_analysis.py; tools/span_machine.py; experiments/span-analysis/v1/',
                test_ids='tests/test_span_analysis.py; tools/verify_s3.py',evidence_paths=STATIC+'; '+CALIBRATION+'; '+CURRENT,
                goal_validation_status='未验证高性能目标；约几个百分点差异未唯一归因到微架构机制',
                blocker='非特权wall-IP采样不能代替PMU；不据现有证据迁移LLVM/GPU')
        if r['id']=='USR-20261203-24':
            r['evidence_paths']+='; '+STATIC+'; '+CALIBRATION
            r['experiment_status']='原候选与负结果保留；S3仅以汇编/采样/校准继续研究同一位置问题，没有采用优化'
        if r['id']=='USR-20261203-28':
            r.update(status='已实现',status_scope='本轮单项性能分析流程；非完整因果/能力目标验证',
                spec_phase='用户S3收敛指令；不改原规范阶段',subset_phase='S0语言/S3性能分析工程批次',full_phase='原规范P3高性能编译器及全程验证',
                phase='S3单项性能研究',task_ids='S3-01/S3-02/S3-03/S3-04',decision_ids='D05/D06/D07/D11/D12',validation_ids='V-PERF/V-NATIVE/V-GOV',
                current_module='tools/span_analysis.py; tools/span_machine.py; experiments/span-analysis/v1/sample_child.c; experiments/span-analysis/v1/batch_driver.c',
                implementation_evidence='实际GNU汇编/COFF指令区等价、只采自己子进程的定时IP采样、仪器对照与原始日志',
                test_ids='tests/test_span_analysis.py; tools/verify_s3.py; tools/document_check.py',evidence_paths=CURRENT+'; '+STATIC+'; '+CALIBRATION+'; docs/reports/s3-span-analysis.md',
                evidence='没有改生产emitter/runtime或eager默认；全部计步、整数/索引/Fault/清理保留，失败/旧证据不覆盖。',
                subset_status='单项测量/分析/证据完成；受限采样不能唯一解释百分之几的差异',
                experiment_status='汇编、单次/批驱动采样、低频timer-only校准和受控失败测试实际执行',
                goal_validation_status='未验证性能竞争力或完整微架构因果；Agent开发不计CCL自改',
                blocker='继续保持eager；更细因果需额外独立测量条件，不能借机开展LLVM/GPU')
