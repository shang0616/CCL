# 实际观察归属恢复补丁 v0.1.2

2026-12-05，评审基线 e3f741a7f，Windows GNU、单 crate。本轮仅补实际观察归属与报告关联，设计见 [ADR0011](../adr/0011-experience-observation-attribution-v1.md)。原恢复修复主体、37 项回归及 final-01/final-02 按原版本保留。

## 实际修改

- `learning_runner.feedback` 在投影 330 前检查实际 `public.strategy == SELECT.arm`，并由真实父状态计算 `round_id = 10000*R + 1000*U + q`；q 为下一次学习序号。调用参数中的 public 也须与实际 public 相同。`pending_input` 在 APPLY 前复用该投影检查，错配由既有追加拒绝记录留痕，不执行 APPLY、不发布版本。
- `learning_audit.update_binding` 独立检查策略和回合关系，不调用生产检查器。`verify_experience_recovery.assess` 提取为可定向调用的审计入口，最终通过同时要求 `settlement_facts.passed` 与来源绑定通过；仅有正常 terminal/detail 不能判通过。
- 原 [v0.1.1 报告](experience-recovery-v0.1.1.md)的最终 37 项链接和运行命令均纠正为 invocation-final-02 / `--run-id final-02`。此前 16.194s 外层计时没有可核对的归档来源，注明未归档；原 results 内部耗时不改名、不替代。此项为文字校正，没有补造旧命令记录。

## 定向验证

[新冻结](../evidence/experience-attribution/freeze-final-01/freeze.json)固定 91 项当前源码、原真实前端/学习器/观察器产物及原冻结摘要；没有重编译 CCL 程序。运行产物逐次校验身份，保持 eager 和既有检查。原 v0.1.1 的 89 项源码改按 e3f741a7f Git 对象及原 inputs 核对；生产入口的严格 F0 源码检查没有放宽。

```powershell
python -X utf8 -m unittest discover -s tests -p test_experience_recovery.py -v
python -X utf8 tools/verify_experience_attribution.py --phase freeze --run-id freeze-final-01
python -X utf8 tools/verify_experience_attribution.py --phase run --run-id final-01 --freeze docs/evidence/experience-attribution/freeze-final-01/freeze.json
```

实际输出为 `Ran 14 tests ... OK`（原 9 项来源单元加 5 项归属单元）及 `passed:true, checks:17, actual_calls:30`，均退出 0。见 [单元命令](../evidence/experience-attribution/unit-01/unit.command.json)、[单元原始输出](../evidence/experience-attribution/unit-01/unit.stderr.log)、[定向命令](../evidence/experience-attribution/invocation-final-01/regression.command.json)、[原始输出](../evidence/experience-attribution/invocation-final-01/regression.stdout.log)、[完整结果](../evidence/experience-attribution/final-01/results.json)。批次已存在即拒绝覆盖。

|检查|证据性质与结果|
|---|---|
|同任务/同回合、实际 DFS 与 SELECT BFS 不同|真实观察在其自身上下文合法；投影拒绝。另构造明确标记的待结算夹具验证恢复入口也拒绝；独立审计单独发现策略错配|
|实际观察回合 11002，而当前应为 11001|真实观察的内部记录一致，仍被投影和恢复拒绝；独立审计发现回合错配。单元另覆盖重复序号、更新模式、非初始 q|
|观察核验失败|复制正常真实记录，受控改变清理/步数汇总并重封该副本 receipt；`settlement_facts.passed=false`、`binding.passed=true`、最终 `passed=false`。该副本不是新执行或合法经历|
|拒绝阶段|两类归属错配的投影阶段均无反馈文件；恢复阶段均零新增 APPLY、零新经验版本。观察核验失败副本亦零 APPLY、零版本，均保留拒绝记录|
|同父/同反馈正常重放|真实更新分配 Fault 后，候选发布前中断，再以相同字节成功；三次输入相同，每路径剩余 steps 使用原累计成本，原 deadline 不变；仅一次提交 v1，未达到 S48|
|发布后冷恢复|新 Journal 恢复已提交 v1，重复请求零执行，提交数仍为初始加一次更新；最终独立审计通过|

30 次真实调用中，三个夹具各用 8 次准备调用（双路径 VALIDATE、SELECT 各 2 次，观察决策 4 次），共 24 次；正常重放另有 6 次 APPLY。错配观察的执行成本是真实成本，并未因拒绝而抹去；复制日志及受控反馈包不重复计为新调用。所有命令、输入、输出、Fault、清理和资源记录保留在结果及相应目录中。

|分组|每路径累计步数|每路径成功分配/尝试|数组 payload 峰值|解释进程累计 ms|本机进程累计 ms|
|---|---:|---:|---:|---:|---:|
|正常准备|34,730|32 / 32|5,624 B|890.9112|109.9341|
|错误策略准备|34,730|32 / 32|5,624 B|719.6572|55.9705|
|错误回合准备|34,730|32 / 32|5,624 B|841.0351|58.0455|
|正常 APPLY 三次尝试|8,071|20 / 21|800 B|595.4721|45.0941|

两路径分别计账；表中数组峰值取组内各次执行最大值，仍仅统计既有数组 payload 边界。实际各次执行均清理至 live_buffers/live_bytes 为 0。上表不含 Python、文件副本或摘要检查内存，也不计为语义回合内存或完整后端快照。内部批次耗时 4,943.8214ms，独立外层命令耗时 5,153.0528ms，各有独立字段和原始记录，不作性能收益或跨语言排名。

## 归档与范围

[旧证据清单](../evidence/experience-attribution/prior-recovery-evidence.json)固定 e3f741a7f 的 4,047 份恢复证据；原 113,395 份历史清单继续核对。旧报告、901 条矩阵和核验报告的本轮前字节另存 [prior-review-source](../evidence/experience-attribution/prior-review-source/docs/reports/experience-recovery-v0.1.1.md)。需求沿用 USR-20261203-38、USR-20261203-37、G-11、CCL-13-0871/0872、CCL-14-0920，不新增或重编号长期需求；LR-04 对应本次实际观察归属及最终审计判定，LR-01–03 的原记录保留。

原 37 项不在本轮重跑；原 F0/F1、288 次训练、768 次评价和原结论仍属原冻结版本，不迁移主链、不称修复后新结果。旧 Rust 按未变源码身份沿用，未重跑。既有验收、S4–S6 五项范围、D13 Recommended 和全部长期目标保持不变。本轮没有性能实验、参与者测验、新学习结果或下一项研究；恶意宿主一致重写全部记录和任意断电持久性仍不在此局部修复范围。

首次静态关联核验[review-01](../evidence/experience-attribution/review-01/documents.stdout.log)保留失败：旧eol快照及本轮报告快照的相对链接被误按归档位置解析。文档检查器现将这两处快照的链接映射回其原文件位置逐一检查，不跳过链接、不改历史字节；此修正仅涉及静态材料关联，未重跑CCL或改变91项冻结。

最终静态核验[review-03原始输出](../evidence/experience-attribution/review-03/documents.stdout.log)为`passed:true, checks:157, failures:[]`，退出0，外层130,578.0601ms；[完整核验结果](../evidence/experience-attribution/review-03/document-verification.json)核对旧证据、来源身份、901条矩阵及本次关联。此前[review-02](../evidence/experience-attribution/review-02/documents.command.json)达到210秒外部超时，没有产生新核验报告；其目录中的报告副本来自review-01，已用[result-origin](../evidence/experience-attribution/review-02/result-origin.json)注明。之后仅提高静态检查等待额度，未修改CCL资源配置或重新执行回归、训练、评价；成功、失败与超时均保留。文档核验时间独立于上列CCL批次及进程耗时。
