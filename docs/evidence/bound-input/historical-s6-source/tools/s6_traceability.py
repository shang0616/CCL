"""S6 build-version integration; receipts are provenance, not a new cache."""
import json

CURRENT='docs/evidence/s6/final-05/results.json'


def reconcile(root,rows):
    current=json.loads((root/CURRENT).read_text('utf-8'))
    assert current['passed'] and current['tests']==40 and not current['performance_experiments']
    for r in rows:
        if r['id'] in ('G-11','G-12','CCL-17-1085'):
            r.update(subset_status='S0入口每次Cargo构建并固定产物；构建/来源记录和失败拒绝已验证，完整目标仍开放',
                experiment_status='真实Cargo隔离项目8项+既有32项及PowerShell/隐藏窗口贯通；无性能实验',
                current_module='tools/entry_build.py; tools/launch_playground.py; tools/playground.ps1; tools/playground.py; tools/cargo.ps1',
                test_ids=r['test_ids']+'; tests/test_entry_build.py; tools/verify_s6.py',
                evidence_paths=r['evidence_paths']+'; '+CURRENT+'; docs/reports/s6-delivery.md',
                blocker='单crate Windows GNU；完整可重复构建/独立分发/第二平台仍未验收')
        if r['id']=='USR-20261203-32':
            r['blocker']='S5交付当时的S6建议已由后续明确授权实施；见USR33，不追溯改写S5证据'
        if r['id']=='USR-20261203-33':
            r.update(status='已实现',status_scope='S6有限入口构建一致性工程',
                evidence='真实Cargo构建及故障输入、产物哈希、GUI固定路径和相关回归有实际记录。',
                spec_phase='用户S6指令；不改原规范阶段',subset_phase='S0语言/S6源码工作区启动入口',full_phase='P1工具/P3构建与完整生态；长期目标按原规范',phase='S6有限工程',
                task_ids='S6-01/S6-02/S6-03',decision_ids='D11/D12/D13',validation_ids='V-BUILD/V-GOV/V-EXEC/V-NATIVE',
                current_module='tools/entry_build.py; tools/launch_playground.py; tools/playground.ps1; tools/playground.py; 启动CCL.cmd',
                test_ids='tests/test_entry_build.py; 既有32项入口测试; tools/verify_s6.py; tools/document_check.py',
                implementation_evidence='每次调用Cargo、检查退出/事件、输入摘要与独立exe副本、GUI校验并贯通实际执行路径',
                evidence_paths=CURRENT+'; docs/reports/s6-delivery.md; docs/planning/s6-plan-v2.md',
                subset_status='本轮有限实现/测试通过；非完整构建/分发体系验收',experiment_status='40项相关测试及真实PowerShell到隐藏窗口通过；预期失败输入/历史批次保留',
                goal_validation_status='未验证高性能、易学性、完整可重复构建或认知/自改能力',decision_status='ADR0008有限工程决定；D13 Recommended，未Accepted',
                blocker='输入清单限当前单crate；新依赖/生成输入需扩展覆盖，独立安装包及第二平台未完成')
