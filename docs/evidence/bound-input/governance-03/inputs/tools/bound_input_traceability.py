"""Reconcile one real program's finite host-input need; keep prior goals/IDs."""
import json

CURRENT = 'docs/evidence/bound-input/final-01/results.json'
RFC = 'docs/rfc/0004-host-bound-integer-input-v1.md'
REPORT = 'docs/reports/bound-input-delivery.md'


def reconcile(root, rows):
    current = json.loads((root / CURRENT).read_text('utf-8'))
    assert current['passed'] and current['python_tests'] == 54
    assert current['rust_integration_tests_per_configuration'] == 76
    evidence = '; '.join([CURRENT, REPORT, RFC])
    for r in rows:
        if r['id'] in ('G-02', 'G-03', 'G-05', 'G-07', 'G-11', 'CCL-08-0528', 'CCL-08-0532', 'CCL-08-0540'):
            r['evidence_paths'] += '; ' + evidence
            r['test_ids'] += '; tests/bound_input.rs; tests/test_bound_input.py; tools/verify_bound_input.py'
            r['current_module'] += '; runtime/bound_input.rs; experiments/native-core/v2/host_input.h; examples/bound-input/'
            r['subset_status'] += '；独立扩展：有限宿主绑定整数输入及CCL统计已实现/测试通过'
            r['experiment_status'] += '；解释/本机输入差分74例及当前Rust两配置/入口回归；无新增人类或性能实验'
            r['blocker'] += '；完整IO/String/Result/CSV及完整本机后端未实现'
        if r['id'] == 'CCL-08-0540':
            r.update(status='部分实现', status_scope='仅宿主绑定一个只读普通文件；完整文件/目录API未实现',
                subset_phase='S0独立扩展：RFC0004宿主绑定整数输入',
                subset_status='有限绑定文件的运行时逐行I64读取已实现/测试通过；不能从CCL选择任意路径或读写目录',
                implementation_evidence='Rust/C运行时实际打开绑定文件并解析，Python不解析数据；完整文件/目录API无实现',
                acceptance='本轮只验收RFC0004绑定输入；不据此关闭原规范文件和目录能力目标',
                goal_validation_status='完整文件/目录能力未验证；原规范阶段及完整达成阶段保留')
        if r['id'] == 'USR-20261203-34':
            r.update(status='已实现', status_scope='本次独立程序及有限宿主绑定输入工程',
                evidence='中文/英文CCL统计程序、Rust/C运行时解析及双路径/窗口/固定exe有实际运行和故障对照。',
                spec_phase='用户独立工作授权；不改原规范阶段', subset_phase='S0宿主绑定整数输入v1',
                full_phase='本次有限需求；完整IO及数据体系仍按原规范', phase='S0独立有限工程',
                task_ids='BI-01/BI-02/BI-03/BI-04/BI-05', decision_ids='D02/D04/D05/D06/D11/D12',
                validation_ids='V-INPUT/V-LOCALE/V-IR/V-MEM/V-EXEC/V-NATIVE/V-BUILD/V-GOV',
                current_module='runtime/bound_input.rs; runtime/interpreter.rs; compiler/; locales/registry.json; experiments/native-core/v2/; tools/playground*.py; tools/run_program.py; examples/bound-input/',
                test_ids='tests/bound_input.rs; tests/test_bound_input.py; 既有Rust65项/配置与Python40项; tools/verify_bound_input.py; tools/document_check.py',
                implementation_evidence='code+实际源程序，非Python统计/接口桩/手工IR；C快照单元探针另标手写驱动',
                evidence_paths=evidence + '; docs/planning/bound-input-plan-v1.md',
                subset_status='有限实现、测试与本轮程序验收通过；S4–S6已完成基线不重开',
                experiment_status='Rust76项×debug/release、Python54项、74组输入/预算对照、真实固定入口与隐藏窗口；保留全部失败批次',
                goal_validation_status='未验证完整IO、性能领先、低学习门槛或认知/持续学习/递归自改',
                decision_status='RFC0004 v1仅本轮操作；D13 Recommended，未Accepted',
                blocker='仅Windows GNU工作区；完整后端快照/第二平台/通用IO/文本输出未实现，不自动增加下一阶段')
