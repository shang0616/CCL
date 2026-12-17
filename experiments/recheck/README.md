# F v0.2 在线复查的运行和取证入口

[阶段报告](../../docs/reports/recheck-v1.md) · [事前合同](../../docs/cognition/recheck-v1.md) · [原始记录](../../docs/evidence/recheck/) · [七批资源账](../../docs/reports/recheck-resources.csv)

## 看一次真实的决定

从 D:\ccl 以 Python 3.12 在本地读已保存的轨迹。参数依次为块号和族、方法、是否允许购买。第一条展示有帮助的选择，第二条展示反例。省略参数时显示第一个能改变下一主读的案例。

~~~powershell
python -B -X utf8 experiments/recheck/view.py 2-flip KG 1
python -B -X utf8 experiments/recheck/view.py 3-flip KG 1
python -B -X utf8 experiments/recheck/view.py 2-flip decay 0
~~~

[已保存的代表轨迹](../../docs/evidence/recheck/analysis-01/demo.txt)含中文、时钟、调用号、报价、价值估计与反馈。[回放源码](view.py)只读文件，不能执行查询。方法名为 full、recent、short、decay、period、fail2、random、cusum、ucb、greedy、KG。世界名为 0 至 3 加连字符及 stable、burst、flip、ramp、blind、down。

## 从原始输入追到回答

- [调度器](../../examples/recheck/schedule.cclng)直接运行在 CCL 解释器上。头部为当前期、阶段、许可位、报价、价值、未来期限、剩余额度、主臂、行数。随后每行是时段、臂、回执龄期、撤销位。0 为 A、1 为 B，输出末位 −1 表示不行动。有效历史位图最低位对应最新行。两臂强概率缩放 1000，候选后验按 A 成功、A 失败、B 成功、B 失败排列。两项信息估值和两项主分值除以 20000000 还原合同单位。
- [环境与调度](v1/live.py)调用 F v0.1 的 World、commit、bind、evidence，单次主读和复查分别授权。每条链从 warm0.json 或 warm1.json 开始，沿 rounds.jsonl 的 parent、head 和 locked 检查余额、事件和锁定答复。commit.jsonl 是付费承诺，ticket.fee 的 1 表示消耗一次读取权，合同费用以 price 为准。E1 帧相同仍必须核对外层 binding 与分支。公开批的 [worlds.json](../../docs/evidence/recheck/public-01/worlds.json)定位外生事件文件，每个世界与方法的实际交互在 [rounds.jsonl](../../docs/evidence/recheck/public-01/rounds.jsonl)。
- [在线基线](v1/policies.py)只接收本方历史的事件投影。基线的 proof.call 指向预先逐项调用真实 E1 的 8 个公共纯计算帧，KG 则每次单独调用。调用号只在本批内唯一。[完整调用压缩包](../../docs/evidence/recheck/analysis-01/all-calls.jsonl.gz)按 batch、id 索引。raw 内含输入数组、SHA-256、命令、进程返回值和 Base64 输出。临时输入按每项一行十进制 ASCII 和 LF 含末行重建。
- [独立判定](v1/judge.py)从原始到达事件和真实回执分别重算库存、权限、动作、假设更新与 E1 结果。[汇总](v1/stats.py)在成绩保存后统计指标及执行隔离删一条反馈的 CCL 调用。[额外核查](challenge.py)从原轨迹交叉核算费用和信息边界。代理键值不传入候选程序，不允许任何一种方法读取评价侧目录。
- [两期预检](v1/pre.py)当前版本含未参与评分的常量修复。原始版本见 [pre-01 快照](../../docs/evidence/recheck/pre-01/snapshot/experiments/recheck/v1/pre.py)。[执行入口](v1/lab.py)只在当前进程内重定向 F v0.1 计量组件的输出目录和新程序路径。

## 复现说明

以下记录实际运行顺序，已有批目录拒绝覆盖。日常查看只用上面的 view.py。另行授权后在独立的空白复现目录提供当前仓库的同路径依赖、Windows x86_64 GNU 的 target/release/ccl.exe、Python 3.12 和对应快照。原实验目录不可删除。每批 start.json 列执行时的源码 SHA-256。若逐批复现历史，pre-01、dev-01、public-01、verify-01 先用原始 pre.py 和相应批快照，再用更正后的 pre.py 执行 pre-02。analysis-01 新增事后汇总代码，依赖上层的 view.py。challenge.py 检查原勘误前后两个版本，仅重跑当前更正版不能重建那次手填错误。回放与新增试验的身份分开。

~~~powershell
python -B -X utf8 experiments/recheck/v1/lab.py pre-01
python -B -X utf8 experiments/recheck/v1/lab.py dev-01
python -B -X utf8 experiments/recheck/v1/lab.py public-01
python -B -X utf8 experiments/recheck/v1/lab.py verify-01
python -B -X utf8 experiments/recheck/v1/lab.py pre-02
python -B -X utf8 experiments/recheck/v1/lab.py analysis-01
python -B -X utf8 experiments/recheck/challenge.py
~~~

本机 Job 的内存硬限制和程序的串行预算检查适用于本次有限输入。账本为本地单写者，不支持并发、任意掉电恢复、敌意改写或跨平台性能推断。
