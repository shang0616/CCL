# 预算内主动求证样机 v0.1

这是已有 S0 上的独立 CCL 应用。CCL 选择要观察的节点；环境每次只返回该节点的全部直接出边。完整图保留在宿主，只有已接受的观察进入下一次 CCL 输入。

在已配置的 Windows GNU 工作区，从根目录运行：

```powershell
python -X utf8 tools/run_active_observation.py --world examples/active-observation/demo-world.json --start 0 --target 4 --budget 3 --strategy bfs --run-id my-bfs-01
python -X utf8 tools/run_active_observation.py --world examples/active-observation/demo-world.json --start 0 --target 4 --budget 3 --strategy dfs --run-id my-dfs-01
```

每次使用新 `--run-id`，重名拒绝覆盖。每次正常启动都调用 S6 的 Cargo 构建与编译器副本校验，再从真实 Core IR 自动生成 C/GCC 产物。入口对同一逻辑回合配对执行解释与本机路径，动作一致且完整成功才向环境观察一次；不会扣两次观察预算。构建/编译失败即停止，不切换执行路径。

示例图有边 `0→1、0→2、2→3、3→4`。BFS 在三次观察后保留未知；DFS 在同预算内取得路径。这只说明这个例子的顺序差异，不代表 DFS 普遍更好。`--strategy random --seed 19` 使用固定 LCG，种子只控制公开前沿的选择，不包含隐藏图信息。

输出“未知”时，同时显示前沿耗尽或观察预算耗尽。未知不是不可达证明，也不是显式负支持。协议失败、环境失败和运行失败各自保留；900 是非动作错误，受控 Fault 也不能当作未知。

结果保存在 `target/active-observation-user/<run-id>/`：每步公开输入、两条路径的命令/原始输出/统计、唯一环境请求和反馈，以及最终 `round.json`、`assessment.json` 和分路径资源账本。完整世界文件只给环境和事后独立评价，不进入 `public-input.txt`。不要把输出目录里的 `private-world.json` 绑定给 CCL。

[中文程序](agent.cclng)与[英文程序](agent-en.cclng)语义一致；23 个函数中 4 个原证据辅助函数直接复用，新增成果只计观察决策控制。正常多轮入口是上面的命令行工具；原窗口仍可打开、编辑程序和绑定某一步公开输入，分别执行一次决策，不是常驻多轮会话窗口。

单步也可以复用原有显式入口，例如对已经保存的某步公开输入执行：

```powershell
python -X utf8 tools/run_program.py examples/active-observation/agent.cclng --mode interpret --input target/active-observation-user/my-bfs-01/round/step-00/public-input.txt --steps 20000000 --json
python -X utf8 tools/run_program.py examples/active-observation/agent.cclng --mode native --input target/active-observation-user/my-bfs-01/round/step-00/public-input.txt --steps 20000000 --json
```

单步输出是 I64 帧：200 表示一个观察/证明/停止动作，299 结束；900 表示输入协议错误。字段、错误码 11–18、非空路径、连续证据 ID 和校验顺序见[启动稿 v0.3.1](../../docs/cognition/active-observation-task-v0.3.1.md)及[实现设计](../../docs/cognition/active-observation-design-v0.1.md)。不要把一次单步执行误认为完整回合。

本实验限制 16 节点、64 边；每路径每回合累计 20,000,000 步，数组 payload 配额 16 MiB，单次输出 65,536 字节、深度 64、单进程 20 秒、配对回合 120 秒。输入沿用已有逐行 I64 上限/UTF-8/快照和配额规则。累计步数、分配与进程时间求和；回合数组峰值取每次峰值的最大值，另列的峰值之和不是回合峰值。

研究采用静态准确环境、公开历史重放、手写固定策略；没有持久记忆、训练、自我修改或新语言核心。S4–S6、29ed5a4 的验收范围与 D13 Recommended 不变。冻结/保留集、真实成本及研究局限见[交付报告](../../docs/reports/active-observation-v0.1-delivery.md)。
