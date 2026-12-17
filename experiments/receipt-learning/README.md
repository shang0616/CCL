# 初知 F v0.1｜回执经验实验入口

从 Windows 仓库根目录使用 Python 3.12。只读回放打印跨进程记录和开发反例，方括号给出批内 CCL 调用号。可指定世界与时段，默认 w00 17。

~~~powershell
python -B -X utf8 experiments/receipt-learning/view.py
python -B -X utf8 experiments/receipt-learning/view.py w01 18
~~~

[阶段汇总](../../docs/reports/receipt-learning-v1.md) · [实施合同](../../docs/cognition/receipt-learning-v1.md) · [原始批次](../../docs/evidence/receipt-learning/) · [已保存的演示](../../docs/evidence/receipt-learning/account-01/demo.txt)

## 实际程序

- [选择器](../../examples/receipt-learning/choose.cclng) 接收档位、两位许可、模式、行数，随后每行事件类别、局部行动号、档位、持续渠道号、相对龄期。模式 0 分档、1 合并、2 清空、3 交换历史档位。输出有效行动号，100 分隔，四组及时数及查询数、交叉乘差、动作。负一拒绝，900 表示格式拒绝。仅面向宿主校验的有限帧。
- [宿主](v1/chain.py) 从逐行经历构造整数输入，签发受限查询、绑定物品和版本，调用原 [E1](../../examples/e1/lineage.cclng)。[环境](v1/world.py) 推进逻辑时钟与两条队列。[反例](v1/probe.py) 使用单独的人工序列。[恢复](recovery.py) 只用开发检查点。
- [独立核对](v1/audit.py) 读取实际输入、原始 stdout、原始物品变化和到达时间，按分数和排序重算。[评分](v1/score.py) 聚合到镜像对。[资源入口](v1/run.py) 和[进程入口](v1/worker.py) 使用 Windows Job，开发与评价都是独立进程。[成本核算](account.py)及[并列与输入复查](contrast.py)无 CCL 调用。
- [调用汇编](../../docs/evidence/receipt-learning/account-01/calls.jsonl.gz) 每行以 batch 和 id 定位，raw 内保留整数输入、命令、SHA-256、退出、Base64 标准输出和错误。主比较 [test.jsonl](../../docs/evidence/receipt-learning/public-01/test.jsonl) 中 choice.call 和 proof.call 对应同批 id。teach.jsonl 中 proof.call 在 update.call 之前。commit 记录先于环境读取。输入文件按十进制整数逐行、ASCII、LF 含末行恢复。临时命令路径仅作记录。
- wXY.json 包含独立评价可见的完整外生台账，wXY.jsonl 为教学经历。X 是对号，Y 是方向。局部根号在各世界内有效，跨世界须连同 world，跨运行须连同批次、分支、时刻和 binding 使用。事实卡的局部帧哈希不能单独标识外部对象。

## 复现边界

下列为**已执行批次顺序的说明**。查看结果用上方回放即可。研究程序按新增批次写入，校验旧封条且不覆盖已有目录。在另获授权的空白复现环境，需有同一 Windows x86_64 GNU 的 target/release/ccl.exe、Python、仓库相对路径和各批 start.json 所列源码身份。没有联网、模型或安装步骤。不能把复现结果补记为本轮成绩。pre-01 是早期入口失败，成功版本从 pre-02 开始。pre-02 及 smoke-01 快照仅覆盖各自当时存在的文件，公开版包含完整依赖。

~~~powershell
python -B -X utf8 experiments/receipt-learning/v1/run.py pre pre-02
python -B -X utf8 experiments/receipt-learning/v1/run.py smoke smoke-01
python -B -X utf8 experiments/receipt-learning/v1/run.py dev dev-01
python -B -X utf8 experiments/receipt-learning/v1/run.py public public-01
python -B -X utf8 experiments/receipt-learning/recovery.py
python -B -X utf8 experiments/receipt-learning/v1/run.py verify verify-01
python -B -X utf8 experiments/receipt-learning/account.py
python -B -X utf8 experiments/receipt-learning/contrast.py
~~~

public 仅接受 public-01 且要求同源码开发批通过。verify 只在已保存调用上重建，不再查询或追加样本。所有批次均为本地单写者。进程被强制中止留下未封口批次时，后续批次拒绝启动，需人工审计。封条检查内容完整性，无法抵御有权重写整套文件的操作者。
