# L0a 复核与复现

[阶段汇总](../../docs/reports/l0a-v0.1.md) · [预检方案](../../docs/cognition/l0a-preflight.md) · [重建数字](../../docs/reports/l0a-measurements.json)

## 直接核对已有结果

在本机 D:\ccl 中使用 Python 3.12.10。以下两条只读取既有记录，不执行 CCL、实验、学习或任何新题。

```powershell
python -B -X utf8 experiments/l0a/run.py verify
python -B -X utf8 experiments/l0a/audit/summary.py
```

第一条核对哈希、两份候选集合、原始 CCL 回执和先前中止信息。出现 public-01 STOP KeyError 和 public-02 STOP AssertionError 符合存档。第二条按原三个批次从原始日志重建数字，检查 154 次重复的一致性、616 次集合、词义镜像、角色、许可、资源和事后发现的查询顺序泄漏。标准输出解析成 JSON 后应等于 [l0a-measurements.json](../../docs/reports/l0a-measurements.json)。第三批只保存了尚未执行的三项，不能单看第三批宣布许可组通过。

## 原始字节

|批次|身份与摘要|实际源码|事件与完整候选|账本与退出|
|---|---|---|---|---|
|01|[身份](../../docs/evidence/l0a/public-01/identity.json) · [清单](../../docs/evidence/l0a/public-01/manifest.json)|[快照](../../docs/evidence/l0a/public-01/sources.json.gz)|[原始行](../../docs/evidence/l0a/public-01/events.jsonl.gz) · [集合](../../docs/evidence/l0a/public-01/sets.jsonl.gz)|[账本](../../docs/evidence/l0a/public-01/ledger.json) · [异常](../../docs/evidence/l0a/public-01/stop.json)|
|02|[身份](../../docs/evidence/l0a/public-02/identity.json) · [清单](../../docs/evidence/l0a/public-02/manifest.json)|[快照](../../docs/evidence/l0a/public-02/sources.json.gz)|[原始行](../../docs/evidence/l0a/public-02/events.jsonl.gz) · [集合](../../docs/evidence/l0a/public-02/sets.jsonl.gz)|[账本](../../docs/evidence/l0a/public-02/ledger.json) · [异常](../../docs/evidence/l0a/public-02/stop.json)|
|03|[身份](../../docs/evidence/l0a/public-03/identity.json) · [清单](../../docs/evidence/l0a/public-03/manifest.json)|[快照](../../docs/evidence/l0a/public-03/sources.json.gz)|[原始行](../../docs/evidence/l0a/public-03/events.jsonl.gz) · [无新候选](../../docs/evidence/l0a/public-03/sets.jsonl.gz)|[账本](../../docs/evidence/l0a/public-03/ledger.json) · [续查结果](../../docs/evidence/l0a/public-03/result.json)|

事件按 gzip 压缩 JSON Lines 存储。views 内的 visible 为研究用公开材料，hidden_key、hidden_actions 及 world 仅供审核。sets 逐行保留真正传给两解的 view，求解器只收这一项。通过 forward 和 matching 引用集合文件内的 [SHA-256, 排序后的编码列表]。相同集合只存一次。每个 12 位编码前六位依 bi、du、ka、mo、pu、zi 依次表示词义，0、1 是读记录和新观察，2、3 是两种颜色，4、5 是两种形状。后六位每三位分别表示 u、v 的列类型，0、1、2 代表动作、颜色、形状。points 的整数按位表示选中的教学行，第 1 行对应最低位。

predictions 包含逐句对照，order_sets 与 order_item 给出角色约束及预测。角色编码四位依次表示差值 u、差值 v、请求 u、请求 v 的论元方向，0 为原顺序，1 为反序。boundary 含控制器决策、执行结果、分支和二进制输出。每批 manifest 的路径相对于自身目录，不对清单自身签名。

## 实验代码入口与原样复现条件

[运行与计量](run.py) · [生成器和对照](lexical.py) · [前向法](forward.py) · [匹配法](matching.py) · [有序角色](roles.py) · [D0 边界](boundary.py) · [离线汇总](audit/summary.py)

原实验入口为 `python -B -X utf8 experiments/l0a/run.py run`，只在未来另行决定复现时使用。需要 Windows x64、既有 Windows GNU release 解释器、D0 v0.4 的全部固定依赖和原项目布局。身份表绑定相对路径及原始字节。项目内原包、前置文档或二进制缺失时身份检查会停止。当前源码保留第二批断言，若出现同样的第 3 项模式不符，会记录异常并停止。仅在刚出现该指定模式不符且前三项均无提交时，`python -B -X utf8 experiments/l0a/run.py resume` 可以核对父清单并续查剩余三项。当前三批已结束，无需续查。

原三批分别对应第 1、2、3 份源码快照。若日后需要逐批重建，使用独立复现副本及空的 L0a 输出目录，按对应身份放置快照中记录的各源文件，前两批运行 run，第三批运行 resume。保留原始工作区中的所有记录。新运行时间、会话 ID、临时路径、压缩时间戳会变化，按语义、动作、集合和失败点核对。没有逐字节重跑声明。