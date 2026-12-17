# 初知 F v0.3｜复查时机与等待价值

[阶段汇总](../../docs/reports/wait-value-v1.md) · [事前合同](../../docs/cognition/wait-value-v1.md) · [方法及根因](../../docs/reports/wait-value-methods-v1.md) · [全部批次](../../docs/evidence/wait-value/)

## 日常只读回放

在 Windows 仓库根运行。首个命令打印立即买、等待后买、等待后不买、直接停止的实例。其余指定块与环境，最后一位 0 为自主，1 为严格。不会调用解释器或生成新数据。

~~~powershell
python -B -X utf8 experiments/wait-value/view.py
python -B -X utf8 experiments/wait-value/view.py 1-early 0
python -B -X utf8 experiments/wait-value/view.py 1-natural 0
python -B -X utf8 experiments/wait-value/view.py 1-natural 1
~~~

[回放源码](view.py)读取 [rounds.jsonl](../../docs/evidence/wait-value/public-01/rounds.jsonl) 和 score.json。路径键依次为块与情形、合同、方法、时钟。只有实际读取行才有 event。主查询和诊断的证据分别绑定。初始两笔取证在 warm0.json 至 warm7.json。每条链从对应暖身记录的 SHA-256 开始，parent、head 指向前后经历。各个世界的 json 文件保存独立评价用的完整输入，不能交给选择器。

## 实际实现

- [CCL 步骤](../../examples/wait-value/plan.cclng)输入依次为时段、严格合同位、第一任务权限、两项价值、四分之一为单位的翻转风险、价格、当前许可、剩余次数、是否还可选、历史行数。之后每行是时段、臂、龄期。程序拒绝非法范围和乱序，在本应用中由宿主先核对权限和历史身份。前两个输出是弱、强状态整数权重。其后三项为现在、等、停，除以第六项可恢复期望值。第七项在时段 3 表示停止 0、等待 1 或购买 2，时段 5 表示不买 0 或购买 2，在正常任务 4、6 表示 A 0、B 1。严格组的停值仅记录参照，不能采用。时段 5 若已关闭或花完，仍回报价值但不能执行。
- [宿主与在线对照](v1/trial.py)复用 F v0.1 World、一次性许可、回执绑定，F v0.2 的 read_one、Lookup、衰减规则和 KG 同公式计算。新 B 诊断槽可与正常任务错开。KG 时机仅沿用估值公式，旧方法按新任务权限投影。实际 KG 基线由 Python 运行。两步法独立实调 CCL 选择与 E1，其他方法使用实验开始时 8 个实算 E1 纯输入结果，每次重新绑定绝对时间、分支和对象。
- [两解预检](v1/exact.py)使用分数后验与联合隐状态表。[独立核查](v1/verify.py)按服务抽数和到达表重建，直接枚举观测权重和选择表，逐条检查承诺、余额、实际输入输出与费用。[汇总](v1/aggregate.py)和[事后诊断](robust.py)只读已封存状态，未生成新试题或新成绩。
- [实际调用](../../docs/evidence/wait-value/analysis-01/calls.jsonl.gz)以 batch、id 定位，整数输入按 ASCII 十进制逐行写入，LF 含末行。stdout64、stderr64 为原始输出 Base64。真实日志保留当时的临时路径，重放不要依赖旧临时文件。旧批重现依据各批 start.json 和 snapshot，封条只防意外变动，不能证明操作者身份。

## 批次身份

[批次入口](v1/lab.py)沿用已有 Windows Job 与调用桥，在本进程内将运行输出定位到 wait-value。CPU 900 秒、墙钟 1800 秒、提交 512 MiB、证据 64 MiB、真实调用 1600 次，串行。下面是执行过的成功批命令，已有批次不覆盖。复现实验须另获授权并使用空的研究输出目录、相同仓库相对依赖、Python 3.12 与 target/release/ccl.exe 对应 Windows GNU 二进制。只看结果用上面的回放。

~~~powershell
python -B -X utf8 experiments/wait-value/v1/lab.py pre-01
python -B -X utf8 experiments/wait-value/v1/lab.py dev-02
python -B -X utf8 experiments/wait-value/v1/lab.py public-01
python -B -X utf8 experiments/wait-value/v1/lab.py verify-01
python -B -X utf8 experiments/wait-value/v1/lab.py analysis-01
python -B -X utf8 experiments/wait-value/robust.py
~~~

首次 dev-01 的[失败记录](../../docs/evidence/wait-value/dev-01/failure.txt)保留在原处。开发和公开使用一致的 v1 代码，分析入口另在公开完成后增加 aggregate.py，逐批恢复时按各快照的文件表对齐。公开汇总和事后核对不能改写原始成绩。不得在本目录重跑并把结果计入旧批。
