# S5：S4统一入口评审与四类定向修复

2026-12-04，基于最新main `1c727eb9725b360342933ffcb860482e1c9163d51eea3e062983abc733da5325`，开始时工作区干净。已完整阅读原规范和命名规范并核对矩阵。S4已有双路径入口、S2普通函数本机能力保留，没有重复实现前端、Core IR、解释器、窗口或本机生成器。

## 评审发现与实际修复

|发现|修改前实测|修复与验收|
|---|---|---|
|旧高亮跨运行残留|本机拒绝print([1,2])后解释成功仍标红；运行Fault后缺GCC的新结果无位置，却仍有旧标记|新运行先清除旧结果/高亮，只按本次结果定位；两种序列均通过真实按钮/线程验证|
|另存为后旧结果仍绑定旧项目|由项目a另存为到项目b后仍保留a的Fault和定位结果|保存成功后使旧结果/标记失效并提示重新运行；实际新路径重新执行正确，取消保存保留原结果|
|编译器宿主故障适配不一致|缺少编译器或OS拒绝启动时，解释路径抛RuntimeError/OSError；本机路径返回E_COMPILER|统一为带实际mode、无源码位置的E_COMPILER；响应解码失败保留退出状态及有界stderr/stdout详情，不冒充CCL Fault或已执行清理|
|函数身份在显示层遗漏|合法但含文本的未调用函数导致本机预检拒绝，诊断已有function=greeting，窗口文字没有它|显示函数名及可用行列，保持原拒绝code/span；不执行GCC或fallback|

修改前[baseline-01](../evidence/s5/baseline-01/results.json)和[baseline-02](../evidence/s5/baseline-02/results.json)的输入、代码快照、命令、stdout/stderr及失败全部保留。首批曾用不属于S0的Text参数注解测试本机显示，实际被前端正确拒绝；该次测试错误和多隐藏Tk测试根的计时器清理问题已[单独说明](../evidence/s5/baseline-01/assessment.json)，没有计为产品缺陷。第二批使用合法的普通函数+文本字面量，复现上述显示遗漏；13项测试中4个断言失败、2个宿主适配异常，未超时。

缺GCC由测试模拟查找不到工具；无法启动编译器使用有意构造的畸形文件触发真实OS错误。两者是明确的失败输入验证，不表示当前安装的GCC/CCL损坏。

最后复核还用错误的编译器选择（Python进程）触发真实非CCL响应，发现首次结构化适配遗漏了stderr排查详情。[该项失败](../evidence/s5/response-failure-01/results.json)及[首轮31项通过批次](../evidence/s5/repaired-01/results.json)均保留；补上有界原始详情后纳入最终回归，未将首轮通过当作所有诊断边界完成。

只改tools/playground.py、tools/playground_model.py的状态/显示/错误适配；[ADR0007 v2](../adr/0007-unified-execution-entry-v2.md)记录规则、替代与成本。成功另存为不会自动执行程序。中文/英文语义、只读不消费/不深复制、显式可变/消费及求值顺序均未改变。

## 两条路径实际核对

|输入|解释/本机实测结果|检查|
|---|---|---|
|默认只读重复读取|12、12、3|无深复制，结束无存活buffer|
|嵌套可变函数|12、20、3|相同写入及清理|
|消费后重新赋值|6、9|相同拥有权与资源统计|
|函数返回拥有数组|6、4|相同释放事件次序|
|函数参数从左到右|1、2、3|输出顺序相同|
|跨调用整数溢出|先输出9，再E_OVERFLOW|相同Fault span/trace与清理|
|修改后越界/只读临时数组越界|输出12后E_BOUNDS/无输出E_BOUNDS|相同位置及释放|
|实参求值中除零|E_DIV_ZERO，无被调用函数输出|调用前故障传播与清理一致|
|中英文类型/多义别名错误|E_TYPE/E_ALIAS_AMBIGUOUS|同一来源输入的两路径诊断对象、位置相同，未到GCC|
|BOM、CRLF、非BMP标识符|模型组合输入E_BOUNDS、第4行；Tk另测非BMP定位起点|分别比较原字节span和实际编辑器索引|

适用时比较输出、退出状态、Fault code/span/trace、八项资源统计及释放事件；不是只比较最后数字。本机子集拒绝不是解释错误：合法文本/数组显示可解释执行，本机明确拒绝；选择方式始终由使用者决定。GCC缺失、构建失败或宿主错误没有伪造源码定位。定位仍为故障起点，不是完整调试器或全调用栈界面。

## 实际验证与复现

```powershell
python tools/verify_s5.py --run-id my-new-review
python tools/traceability.py
python tools/document_check.py
```

批次名必须未使用，既有证据/工作目录拒绝覆盖。最终实际执行的是`--run-id repaired-02`：[完整结果](../evidence/s5/repaired-02/results.json)为passed=true，32项测试：13项新流程评审、1项响应详情、原6项窗口、10项本机入口、2项子集拒绝，另有原隐藏窗口smoke。6个命令退出0，均无外部超时；隐藏窗口不是参与者测试。

需求追踪生成895条记录，原894条身份保留；[文档核验](../audit/document-verification.json)71项通过。原始规范、历史测试源版本及当前功能输入分别校验，未通过删除旧检查或改写旧失败来获得通过。

上述结果链接到每个实际输入、解释CLI/本机前端/GCC/运行的原始stdout/stderr、IR/C、显示文字和适配结果。既有测试还重新核对84个eager/cold生成C字节一致；这只是生成等价回归，没有运行cold性能批次。本机lowerer/runtime及Rust/示例53项绑定输入未变；[额外依赖身份](../evidence/s5/dependency-identity.json)证明测试辅助、语言包和启动脚本与S4相同。旧Rust65项/配置按未变身份沿用，未宣称本轮重跑。

原始长期规范SHA-256和命名规范SHA-256均不变。[旧19819份已发布证据清单](../evidence/s5/historical-evidence-manifest.json)及[894条旧ID身份](../evidence/s5/prior-traceability-identity.json)保留；矩阵新增本轮USR-20261203-32，并关联G-01/02/03/07/11/12、CCL-03-0201、CCL-04-0281、CCL-18-1122、CCL-20-1298/1308及既有USR30。六份关联评审材料继续维护，不以S4遗漏场景重写旧测试通过历史。

## 限制及下一阶段

本机仍是Core IR→C→GCC有限实验；Text值及Text/Array/F64直接显示、超规模函数等组合继续具体拒绝。eager默认和全部检查不变，cold为未采纳候选。没有新增性能实验、长基准或PMU/布局/计步实验；测试日志中的耗时不是语言性能结论。

本轮是Windows现有工具链上的入口定向修复，不证明第二平台、独立安装包、完整编辑工具或完整本机后端。D13仍Recommended/Proposed，完整生态与项目Unicode检查继续保留。没有参与者新测验或真人复测，易学性未验证；持续认知、持续学习和递归自改目标保留且未实现，Agent开发工作不计相应能力。

建议下一轮仅做[入口构建版本一致性](../planning/s6-plan.md)：现有启动器只检查ccl.exe是否存在，未来源码更新时可能使用旧产物。优先复用Cargo增量构建，验证构建失败不会启动旧版本；该计划本轮只提出，没有提前实现或标完成。[本轮实施表](../planning/s5-plan.md)列出已执行项及证据。
