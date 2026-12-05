# 跨回合经验更新与策略选择学习样机 v0.1

这是现有S0上的有限应用。CCL从真实观察回合结果更新三个策略的n/s计数，训练时初始尝试和周期探索，其余按经验成功率选择。宿主只协调执行、保存恢复和唯一提交；已有观察程序原样复用。

[中文程序](learner.cclng)与[英文程序](learner-en.cclng)共享语义、类型及参数规则。输入输出为[启动稿v0.2.1](../../docs/cognition/experience-learning-task-v0.2.1.md)中的I64帧；这不是新语言语法、完整文件IO、字符串或数据库。

本批次只在Windows GNU单crate工作区验证。Rust/Cargo1.100.1 GNU、现有GCC14.2.0和Python3.12.10；离线图同构工具NetworkX3.4.2隔离在`.tools/experience-python`，固定wheel摘要见ADR0009。它不参与CCL策略选择，也不给学习输入图或最优标签。

若当前工作区尚未安装该离线工具，可按固定版本隔离准备，不修改全局Python环境：

```powershell
python -m pip download --index-url https://pypi.org/simple --no-deps --only-binary=:all: --dest .tools/experience-wheels networkx==3.4.2
python -m pip install --no-index --find-links .tools/experience-wheels --no-deps --target .tools/experience-python networkx==3.4.2
```

验证器会核对wheel SHA-256及安装源文件与已记录身份。当前只验收本开发工作区；新位置/独立安装或来源不同需要新环境身份和新实验，不能沿用当前冻结产物宣称复现。

以下完整实验命令是v0.1（3a0e0a19）的历史复现方法，须使用该版本源码；本次v0.1.1修复不重跑完整实验。复现使用全新批次名，任何重名均拒绝覆盖，my-*须对应替换；既有证据目录不能重用：

固定生成器和种子会复现同一份研究数据；本批次公开后的复跑不再构成一次新的未见任务验证。保留集边界指首次生成时机及未用于调试，不能当作加密盲测。若后续因结果修改规则，应另定批次和新集合。

```powershell
python -X utf8 tools/verify_experience_learning.py --phase directed --run-id my-directed
python -X utf8 tools/verify_experience_learning.py --phase freeze-training --run-id my-f0 --directed-report docs/evidence/experience-learning/my-directed/results.json
python -X utf8 tools/verify_experience_learning.py --phase train --run-id my-training --freeze docs/evidence/experience-learning/my-f0/freeze-training.json
python -X utf8 tools/verify_experience_learning.py --phase freeze-states --run-id my-f1 --freeze docs/evidence/experience-learning/my-f0/freeze-training.json --training-report docs/evidence/experience-learning/my-training/results.json
python -X utf8 tools/verify_experience_learning.py --phase evaluate --run-id my-evaluation --freeze docs/evidence/experience-learning/my-f0/freeze-training.json --state-freeze docs/evidence/experience-learning/my-f1/freeze-states.json
python -X utf8 tools/verify_experience_learning.py --phase readonly --run-id my-readonly --freeze docs/evidence/experience-learning/my-f0/freeze-training.json --state-freeze docs/evidence/experience-learning/my-f1/freeze-states.json
```

正式训练前F0固定源码、规则、训练表、预算、对照、统计和实际产物；F1固定规定终点状态和提交链后才生成保留图。中途修改必须新批次。当前实验检查复用S6构建和固定前端产物；保留阶段拒绝缺失或变化的冻结exe，不静默重建替换。原普通窗口/命令行的Cargo启动语义不变，此处是实验产物复现入口。

以下为v0.1历史冷恢复示例，需原冻结源码。当前修复源码拒绝旧F0，不隐式迁移原主链：

```powershell
python -X utf8 tools/experience_state.py --chain docs/evidence/experience-learning/training-01/chains/r1-u1 --freeze docs/evidence/experience-learning/freeze-training-02/freeze-training.json --run-id my-inspection
```

它完整核对已提交链，用真实CCL执行VALIDATE和只读SELECT，输出当前计数和策略ID（1 BFS、2 DFS、3 LCG），不启动观察或更新。`training_complete`仅在规定48次提交完成时为真。候选状态、已启动但未结算的试次或旧版本不能冒充S48。

当前v0.1.1工具的已验证入口使用独立修复冻结和已见任务回归链：

```powershell
python -X utf8 tools/experience_state.py --chain docs/evidence/experience-attribution/final-01/normal-replay --freeze docs/evidence/experience-attribution/freeze-final-01/freeze.json --run-id my-repair-inspection
```

该回归链只有一次提交，输出版本1、BFS、`training_complete:false`，不冒充原S48。新修复验证命令为`tools/verify_experience_recovery.py --phase freeze/run`，原37项及其身份见[v0.1.1修复报告](../../docs/reports/experience-recovery-v0.1.1.md)；当前实际观察策略/回合归属补丁和定向命令见[v0.1.2报告](../../docs/reports/experience-recovery-v0.1.2.md)，使用`tools/verify_experience_attribution.py`新冻结/回归。旧修复F0只与e3f741a7f源码相符，当前入口不放宽摘要检查来使用旧F0。旧F0/F1及原始主实验仍留在原目录，不改写、不作为新源码产物。

API层的待结算恢复由`learning_runner.apply_pending`实现：仅同父状态、同字节反馈的未提交计算可以在剩余预算内重放。原期限已过、统计缺失或观察未完整结束时停止；不自动重跑观察。源/配置不兼容时不迁移旧参数。所有尝试、Fault和文件保留。

旧显式执行入口也可对保留的单步学习输入运行程序：

```powershell
python -X utf8 tools/run_program.py examples/experience-learning/learner.cclng --mode interpret --input docs/evidence/experience-learning/directed-04/protocol/initial-select/input.txt --steps 1000000 --json
python -X utf8 tools/run_program.py examples/experience-learning/learner.cclng --mode native --input docs/evidence/experience-learning/directed-04/protocol/initial-select/input.txt --steps 1000000 --json
```

这是一次单步应用执行，不等于一次训练链或完整评价。本机来源仍是真实Core IR→C→GCC的有限子集，默认eager，未实现完整新后端。

冻结状态没有任务特征，EVAL关闭探索/更新，必然选同一策略。因此报告只讨论真实经验是否改变选择、相对默认BFS差异和与选中固定策略的一致性。[交付报告](../../docs/reports/experience-learning-v0.1-delivery.md)将工程和研究结论分开；更新、选择变化、收益不能互相代替。所有试错成本计入，不作语言性能排名或递归自改声明。
