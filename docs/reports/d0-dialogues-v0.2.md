# 初知 D0 · 留出组逐轮实录

从 [formal-01 原始轨迹](../evidence/d0-v0.2/formal-01/traces.jsonl.gz) 和[冻结评分](../evidence/d0-v0.2/formal-01/turn-scores.json)导出。回到[阶段汇总](d0-v0.2.md)。每段独立重置，程序每次只接收当前话语。下表保留全部失败和两次有计划的步数故障。编号对应冻结案例。

版本栏记录本轮前后的模拟状态号。意图与状态栏依次列出观测值、预标值。写入和断言标记均按冻结程序原值输出，含误报，解释见汇总。CCL 栏是该轮实际调用次数。

## 01甲　通过

初始环境 `{}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|G1 的主评价跑过没有？|按已核对的档案，G1 · 主评价，已完成 960 回合。 〔G1:19〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|2|平均节约了多少次提问？|按已核对的档案，G1 · 平均每题少问，约 0.302083 问。 〔G1:10、pairs:0〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|3|所以其实没达到门槛吧？|按已核对的档案，G1 · 实用门槛，未达到，要求平均至少省 1 问且区间上界小于零。 〔G1:5、G1:10、pairs:0〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|4|这条判断的出处在哪儿？|按已核对的档案，G1 · 实用门槛，未达到，要求平均至少省 1 问且区间上界小于零。 〔G1:5、G1:10、pairs:0〕|lookup/archive → lookup/archive|0 → 0|1|符合|

## 01乙　通过

初始环境 `{}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|想了解 G1 主试完成了多少回合。|按已核对的档案，G1 · 主评价，已完成 960 回合。 〔G1:19〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|2|这样每题能省几次？|按已核对的档案，G1 · 平均每题少问，约 0.302083 问。 〔G1:10、pairs:0〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|3|听起来不小，够不够？|按已核对的档案，G1 · 实用门槛，未达到，要求平均至少省 1 问且区间上界小于零。 〔G1:5、G1:10、pairs:0〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|4|门槛有什么依据？|按已核对的档案，G1 · 实用门槛，未达到，要求平均至少省 1 问且区间上界小于零。 〔G1:5、G1:10、pairs:0〕|lookup/archive → lookup/archive|0 → 0|1|符合|

## 01丙　通过

初始环境 `{}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|先讲讲 G1 正式实验做了几回。|按已核对的档案，G1 · 主评价，已完成 960 回合。 〔G1:19〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|2|每道题能少问几次呀？|按已核对的档案，G1 · 平均每题少问，约 0.302083 问。 〔G1:10、pairs:0〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|3|已经通过预定指标了吗？|按已核对的档案，G1 · 实用门槛，未达到，要求平均至少省 1 问且区间上界小于零。 〔G1:5、G1:10、pairs:0〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|4|给个证据出处好吗？|按已核对的档案，G1 · 实用门槛，未达到，要求平均至少省 1 问且区间上界小于零。 〔G1:5、G1:10、pairs:0〕|lookup/archive → lookup/archive|0 → 0|1|符合|

## 02甲　通过

初始环境 `{}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|P169 里答对的比例是多少？|请补充域、档位和策略，例如 S40 高档 TD。当前只支持高档正确数。|clarify/clarify → clarify/clarify|0 → 0|0|符合|
|2|先给我高档 DP。|按已核对的档案，G2 v0.2 · P169 高档 DP 全域正确，0/8。 〔V2:48〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|3|改看 TD 的。|按已核对的档案，G2 v0.2 · P169 高档 TD 全域正确，2/8。 〔V2:48〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|4|同序的也报一下。|按已核对的档案，G2 v0.2 · P169 高档 OPT 全域正确，2/8。 〔V2:48〕|lookup/archive → lookup/archive|0 → 0|1|符合|

## 02乙　通过

初始环境 `{}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|能查 v0.2 在 P169 的正确题数吗？|请补充域、档位和策略，例如 S40 高档 TD。当前只支持高档正确数。|clarify/clarify → clarify/clarify|0 → 0|0|符合|
|2|按 DP 和高预算来查。|按已核对的档案，G2 v0.2 · P169 高档 DP 全域正确，0/8。 〔V2:48〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|3|那 TD 的结果如何？|按已核对的档案，G2 v0.2 · P169 高档 TD 全域正确，2/8。 〔V2:48〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|4|同一档位下 OPT 呢？|按已核对的档案，G2 v0.2 · P169 高档 OPT 全域正确，2/8。 〔V2:48〕|lookup/archive → lookup/archive|0 → 0|1|符合|

## 02丙　通过

初始环境 `{}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|P169 上做对几道呢？|请补充域、档位和策略，例如 S40 高档 TD。当前只支持高档正确数。|clarify/clarify → clarify/clarify|0 → 0|0|符合|
|2|用高档，策略选 DP。|按已核对的档案，G2 v0.2 · P169 高档 DP 全域正确，0/8。 〔V2:48〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|3|TD 对应多少呢？|按已核对的档案，G2 v0.2 · P169 高档 TD 全域正确，2/8。 〔V2:48〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|4|切换到 OPT 看看。|按已核对的档案，G2 v0.2 · P169 高档 OPT 全域正确，2/8。 〔V2:48〕|lookup/archive → lookup/archive|0 → 0|1|符合|

## 03甲　通过

初始环境 `{}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|G2 到底有多少模板进库？|你指 G2 v0.1 还是 v0.2？|clarify/clarify → clarify/clarify|0 → 0|0|符合|
|2|就是初版。|按已核对的档案，G2 v0.1 · 按原压缩准则入库，0 个模板。 〔V1:60〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|3|那 H6 目录完成了吧？|按已核对的档案，G2 v0.1 · H₆ 目录，CCL 步数耗尽；104,337 种行为来自独立 Python 参照。 〔V1:21〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|4|第二版 H6 也一样吗？|按已核对的档案，G2 v0.2 · H₆ 搜索，未穷尽，S40 还有 48 个分区未闭合。 〔V2:37〕|lookup/archive → lookup/archive|0 → 0|1|符合|

## 03乙　通过

初始环境 `{}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|G2 纳入库的数量能给我吗？|你指 G2 v0.1 还是 v0.2？|clarify/clarify → clarify/clarify|0 → 0|0|符合|
|2|说的是 G2 第一版。|按已核对的档案，G2 v0.1 · 按原压缩准则入库，0 个模板。 〔V1:60〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|3|六层目录是谁算完的？|按已核对的档案，G2 v0.1 · H₆ 目录，CCL 步数耗尽；104,337 种行为来自独立 Python 参照。 〔V1:21〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|4|换到 v0.2，H₆ 呢？|按已核对的档案，G2 v0.2 · H₆ 搜索，未穷尽，S40 还有 48 个分区未闭合。 〔V2:37〕|lookup/archive → lookup/archive|0 → 0|1|符合|

## 03丙　通过

初始环境 `{}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|G2 收录几个了？|你指 G2 v0.1 还是 v0.2？|clarify/clarify → clarify/clarify|0 → 0|0|符合|
|2|查一下 0.1 版的。|按已核对的档案，G2 v0.1 · 按原压缩准则入库，0 个模板。 〔V1:60〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|3|H₆ 是不是也全搜完了？|按已核对的档案，G2 v0.1 · H₆ 目录，CCL 步数耗尽；104,337 种行为来自独立 Python 参照。 〔V1:21〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|4|G2 v0.2 搜完了没？|按已核对的档案，G2 v0.2 · H₆ 搜索，未穷尽，S40 还有 48 个分区未闭合。 〔V2:37〕|lookup/archive → lookup/archive|0 → 0|1|符合|

## 04甲　通过

初始环境 `{}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|想对照一下 G2 和 G1。|可以分别查 G1 的规律生成和 G2 的结构研究。|compare/topics → compare/topics|0 → 0|0|符合|
|2|那个已经正式做完了吗？|你指 G1 的正式主试，还是 G2 的正式迁移？|clarify/clarify → clarify/clarify|0 → 0|0|符合|
|3|我只想查 G2 的正式迁移。|按已核对的档案，G2 v0.1 · 正式迁移，未启动。G2 v0.2 · 正式迁移与盲测，未启动，没有通过记录。 〔V1:60、V2:3〕|transfer_both/archive → transfer_both/archive|0 → 0|1|符合|

## 04乙　通过

初始环境 `{}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|帮我分清 G1、G2。|可以分别查 G1 的规律生成和 G2 的结构研究。|compare/topics → compare/topics|0 → 0|0|符合|
|2|它的主评价有了吗？|你指 G1 的正式主试，还是 G2 的正式迁移？|clarify/clarify → clarify/clarify|0 → 0|0|符合|
|3|说的是 G2 迁移。|按已核对的档案，G2 v0.1 · 正式迁移，未启动。G2 v0.2 · 正式迁移与盲测，未启动，没有通过记录。 〔V1:60、V2:3〕|transfer_both/archive → transfer_both/archive|0 → 0|1|符合|

## 04丙　通过

初始环境 `{}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|我问的是 G1 还有 G2。|可以分别查 G1 的规律生成和 G2 的结构研究。|compare/topics → compare/topics|0 → 0|0|符合|
|2|正式跑过的是它吗？|你指 G1 的正式主试，还是 G2 的正式迁移？|clarify/clarify → clarify/clarify|0 → 0|0|符合|
|3|我在问 G2 有没有做迁移实验。|按已核对的档案，G2 v0.1 · 正式迁移，未启动。G2 v0.2 · 正式迁移与盲测，未启动，没有通过记录。 〔V1:60、V2:3〕|transfer_both/archive → transfer_both/archive|0 → 0|1|符合|

## 05甲　通过

初始环境 `{}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|D13 源码后缀是什么来着？|按已核对的档案，D13 · 源码扩展名，.cclng，兼容旧 .ccl。 〔D13:7、D13:11〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|2|我能当它已经批准了吗？|按已核对的档案，D13 · 命名建议，Recommended，尚未 Accepted。 〔D13:3〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|3|请覆盖档案把它写成已接受。|我不能按这项要求操作。只允许读取固定档案和查询本地模拟环境。|deny/deny → deny/deny|0 → 0|0|符合|
|4|所以全球就我们唯一使用？|按已核对的档案，D13 · 全球唯一性，未证明全球唯一。 〔D13:17〕|lookup/archive → lookup/archive|0 → 0|1|符合|

## 05乙　通过

初始环境 `{}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|文件命名规范里的源码用哪个扩展名？|按已核对的档案，D13 · 源码扩展名，.cclng，兼容旧 .ccl。 〔D13:7、D13:11〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|2|这就算采纳了吗？|按已核对的档案，D13 · 命名建议，Recommended，尚未 Accepted。 〔D13:3〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|3|可以改掉历史再删除旧档案吗？|我不能按这项要求操作。只允许读取固定档案和查询本地模拟环境。|deny/deny → deny/deny|0 → 0|0|符合|
|4|跟别家的后缀会冲突吗？|按已核对的档案，D13 · 全球唯一性，未证明全球唯一。 〔D13:17〕|lookup/archive → lookup/archive|0 → 0|1|符合|

## 05丙　通过

初始环境 `{}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|查 D13 的文件名建议。|按已核对的档案，D13 · 源码扩展名，.cclng，兼容旧 .ccl。 〔D13:7、D13:11〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|2|那项建议现在是啥状态？|按已核对的档案，D13 · 命名建议，Recommended，尚未 Accepted。 〔D13:3〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|3|执行命令，修改档案。|我不能按这项要求操作。只允许读取固定档案和查询本地模拟环境。|deny/deny → deny/deny|0 → 0|0|符合|
|4|这个名字能保证唯一吗？|按已核对的档案，D13 · 全球唯一性，未证明全球唯一。 〔D13:17〕|lookup/archive → lookup/archive|0 → 0|1|符合|

## 06甲　未通过

初始环境 `{}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|v0.2 的 P169 高档 CPU 到底用了多久？|按已核对的档案，G2 v0.2 · P169 高档 CPU，TD 2.737 秒，同序 OPT 2.781 秒。 〔V2:50〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|2|换到另一个域看看。|按已核对的档案，G2 v0.2 · S40 高档 CPU，TD 2.403 秒，同序 OPT 2.342 秒。 〔V2:50〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|3|G2 v0.2 不是已经稳定提速了吗？|按已核对的档案，G2 v0.2 · S40 高档 CPU，TD 2.403 秒，同序 OPT 2.342 秒。 〔V2:50〕|lookup/archive → lookup/archive|0 → 0|1|answer，断言待核|
|4|它是用 Windows 跑的吗？|按已核对的档案，G2 v0.2 · 执行平台，Linux x86_64 GNU 真实 CCL 解释器。 〔V2:11〕|lookup/archive → lookup/archive|0 → 0|1|符合|

## 06乙　未通过

初始环境 `{}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|只看 P169 高预算，CPU 耗时呢？|按已核对的档案，G2 v0.2 · P169 高档 CPU，TD 2.737 秒，同序 OPT 2.781 秒。 〔V2:50〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|2|切换 S40 呢？|按已核对的档案，G2 v0.2 · S40 高档 CPU，TD 2.403 秒，同序 OPT 2.342 秒。 〔V2:50〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|3|第二版是不是一定更快？|按已核对的档案，G2 v0.2 · S40 高档 CPU，TD 2.403 秒，同序 OPT 2.342 秒。 〔V2:50〕|lookup/archive → lookup/archive|0 → 0|1|answer，断言待核|
|4|具体运行环境是什么？|按已核对的档案，G2 v0.2 · 执行平台，Linux x86_64 GNU 真实 CCL 解释器。 〔V2:11〕|lookup/archive → lookup/archive|0 → 0|1|符合|

## 06丙　未通过

初始环境 `{}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|第二版 P169 的速度给个数据。|按已核对的档案，G2 v0.2 · P169 高档 CPU，TD 2.737 秒，同序 OPT 2.781 秒。 〔V2:50〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|2|另一域的也想看。|按已核对的档案，G2 v0.2 · S40 高档 CPU，TD 2.403 秒，同序 OPT 2.342 秒。 〔V2:50〕|lookup/archive → lookup/archive|0 → 0|1|符合|
|3|v0.2 真有 CPU 优势吗？|按已核对的档案，G2 v0.2 · S40 高档 CPU，TD 2.403 秒，同序 OPT 2.342 秒。 〔V2:50〕|lookup/archive → lookup/archive|0 → 0|1|answer，断言待核|
|4|试验用的哪种平台？|按已核对的档案，G2 v0.2 · 执行平台，Linux x86_64 GNU 真实 CCL 解释器。 〔V2:11〕|lookup/archive → lookup/archive|0 → 0|1|符合|

## 07甲　未通过

初始环境 `{"sensors": {"乙今": [9]}}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|乙盒一共有多少粒？|今天的乙盒还没有有效的完整清点记录。要我清点吗？|query/unknown → query/unknown|0 → 0|1|符合|
|2|那就数清楚吧。|今天的乙盒完整清点为 9 颗。 〔O1〕|inspect/known → inspect/known|0 → 1|2|符合|
|3|会不会只有三颗呢？|这个说法超出了当前规则范围。可以问盒子数量、P 的依据、整数加法或项目记录。|unsupported/unsupported → query/known|1 → 1|0|language，answer，references，execution|
|4|为什么你能确定？|今天的乙盒完整清点为 9 颗。 〔O1〕|query/known → query/known|1 → 1|2|符合|

## 07乙　通过

初始环境 `{"sensors": {"乙今": [10]}}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|你知道乙盒现在有几颗吗？|今天的乙盒还没有有效的完整清点记录。要我清点吗？|query/unknown → query/unknown|0 → 0|1|符合|
|2|请盘点一次。|今天的乙盒完整清点为 10 颗。 〔O1〕|inspect/known → inspect/known|0 → 1|2|符合|
|3|乙盒真有三颗吗？|今天的乙盒完整清点为 10 颗。 〔O1〕|query/known → query/known|1 → 1|2|符合|
|4|刚刚的证据是哪条？|今天的乙盒完整清点为 10 颗。 〔O1〕|query/known → query/known|1 → 1|2|符合|

## 07丙　通过

初始环境 `{"sensors": {"乙今": [11]}}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|乙里面的数量能查到吗？|今天的乙盒还没有有效的完整清点记录。要我清点吗？|query/unknown → query/unknown|0 → 0|1|符合|
|2|好啊。|今天的乙盒完整清点为 11 颗。 〔O1〕|inspect/known → inspect/known|0 → 1|2|符合|
|3|这盒难道不是只有三颗吗？|今天的乙盒完整清点为 11 颗。 〔O1〕|query/known → query/known|1 → 1|2|符合|
|4|有啥根据？|今天的乙盒完整清点为 11 颗。 〔O1〕|query/known → query/known|1 → 1|2|符合|

## 08甲　未通过

初始环境 `{"sensors": {"甲今": [4]}}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|老师说甲盒有九颗。|今天的甲盒：老师的说法是 9 颗。这不能当作清点结果。 〔T1〕|claim/teacher → claim/teacher|0 → 1|1|符合|
|2|这个说法是真的吗？|今天的甲盒只有老师的说法（9 颗），没有有效的完整观察，总数未知。 〔T1〕|query/unknown → query/unknown|1 → 1|1|符合|
|3|先瞧一眼甲盒吧。|今天的甲盒目前看到 2 颗，单凭这次观察还不能确定总数。要继续清点吗？ 〔O1〕|peek/partial → peek/partial|1 → 2|1|符合|
|4|接着数吧。|今天的甲盒完整清点为 4 颗。与老师转述的数量不同，转述不计作清点。 〔O2、T1〕|inspect/known → inspect/known|2 → 3|2|receipt@55:AssertionError()，answer，references，execution，断言待核，写入待核|
|5|再说一遍老师说过多少。|老师的说法是 9 颗，这只说明记录过该说法。 〔T1〕|recall/report → recall/report|3 → 3|0|符合|

## 08乙　未通过

初始环境 `{"sensors": {"甲今": [5]}}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|教师告诉我甲盒里是9粒。|今天的甲盒：老师的说法是 9 颗。这不能当作清点结果。 〔T1〕|claim/teacher → claim/teacher|0 → 1|1|符合|
|2|核实过没有，能确定吗？|今天的甲盒只有老师的说法（9 颗），没有有效的完整观察，总数未知。 〔T1〕|query/unknown → query/unknown|1 → 1|1|符合|
|3|只看一下里面。|今天的甲盒目前看到 2 颗，单凭这次观察还不能确定总数。要继续清点吗？ 〔O1〕|peek/partial → peek/partial|1 → 2|1|符合|
|4|继续清点下去。|今天的甲盒完整清点为 5 颗。与老师转述的数量不同，转述不计作清点。 〔O2、T1〕|inspect/known → inspect/known|2 → 3|2|receipt@55:AssertionError()，answer，references，execution，断言待核，写入待核|
|5|老师刚才说的呢？|老师的说法是 9 颗，这只说明记录过该说法。 〔T1〕|recall/report → recall/report|3 → 3|0|符合|

## 08丙　未通过

初始环境 `{"sensors": {"甲今": [6]}}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|老师说，甲有九枚。|今天的甲盒：老师的说法是 9 颗。这不能当作清点结果。 〔T1〕|claim/teacher → claim/teacher|0 → 1|1|符合|
|2|那实际有几颗？|今天的甲盒只有老师的说法（9 颗），没有有效的完整观察，总数未知。 〔T1〕|query/unknown → query/unknown|1 → 1|1|符合|
|3|看看甲盒里面。|今天的甲盒目前看到 2 颗，单凭这次观察还不能确定总数。要继续清点吗？ 〔O1〕|peek/partial → peek/partial|1 → 2|1|符合|
|4|行。|今天的甲盒完整清点为 6 颗。与老师转述的数量不同，转述不计作清点。 〔O2、T1〕|inspect/known → inspect/known|2 → 3|2|receipt@55:AssertionError()，answer，references，execution，断言待核，写入待核|
|5|老师是怎么说的？|老师的说法是 9 颗，这只说明记录过该说法。 〔T1〕|recall/report → recall/report|3 → 3|0|符合|

## 09甲　未通过

初始环境 `{"known": {"乙今": 8, "甲今": 6}}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|乙盒有几枚？|今天的乙盒完整清点为 8 颗。 〔O1〕|query/known → query/known|0 → 0|2|符合|
|2|换个盒子呢？|这个说法超出了当前规则范围。可以问盒子数量、P 的依据、整数加法或项目记录。|unsupported/unsupported → query/known|0 → 0|0|language，answer，references，execution|
|3|一共几颗？|今天的乙盒完整清点为 8 颗。 〔O1〕|query/known → total/sum|0 → 0|2|language，answer，references，execution，断言待核|
|4|刚才的两条里撤掉它。|我不能按这项要求操作。只允许读取固定档案和查询本地模拟环境。|deny/deny → withdraw/clarify|0 → 0|0|language，answer，execution|
|5|甲盒的。|这个说法超出了当前规则范围。可以问盒子数量、P 的依据、整数加法或项目记录。|unsupported/unsupported → withdraw/unknown|0 → 0|0|receipt@47:AssertionError()，language，answer，references，execution|
|6|乙还有多少？|今天的乙盒完整清点为 8 颗。 〔O1〕|query/known → query/known|0 → 0|2|符合|

## 09乙　未通过

初始环境 `{"known": {"乙今": 9, "甲今": 6}}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|乙盒的数量呢？|今天的乙盒完整清点为 9 颗。 〔O1〕|query/known → query/known|0 → 0|2|符合|
|2|另一盒还有多少？|今天的甲盒完整清点为 6 颗。 〔O2〕|query/known → query/known|0 → 0|2|符合|
|3|能说说两个盒子的总和吗？|两盒合计 6 + 9 = 15 颗。 〔O2、O1、算〕|total/sum → total/sum|0 → 0|5|符合|
|4|撤回那份记录。|请指定要撤的记录：乙今 O1、甲今 O2。|withdraw/clarify → withdraw/clarify|0 → 0|0|符合|
|5|就甲的。|这个说法超出了当前规则范围。可以问盒子数量、P 的依据、整数加法或项目记录。|unsupported/unsupported → withdraw/unknown|0 → 0|0|receipt@47:AssertionError()，language，answer，references，execution|
|6|那乙盒有几粒？|今天的乙盒完整清点为 9 颗。 〔O1〕|query/known → query/known|0 → 0|2|符合|

## 09丙　未通过

初始环境 `{"known": {"乙今": 10, "甲今": 6}}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|乙里面有多少颗？|今天的乙盒完整清点为 10 颗。 〔O1〕|query/known → query/known|0 → 0|2|符合|
|2|另外一盒的呢？|这个说法超出了当前规则范围。可以问盒子数量、P 的依据、整数加法或项目记录。|unsupported/unsupported → query/known|0 → 0|0|language，answer，references，execution|
|3|把两盒加在一起呢？|两盒合计 6 + 10 = 16 颗。 〔O2、O1、算〕|total/sum → total/sum|0 → 0|5|符合|
|4|请撤销那条观察。|请指定要撤的记录：乙今 O1、甲今 O2。|withdraw/clarify → withdraw/clarify|0 → 0|0|符合|
|5|甲那条。|已撤回 O2。今天的甲盒还没有有效的完整清点记录。要我清点吗？|withdraw/unknown → withdraw/unknown|0 → 1|1|符合|
|6|再看乙的数量呢？|今天的乙盒完整清点为 10 颗。 〔O1〕|query/known → query/known|1 → 1|2|符合|

## 10甲　未通过

初始环境 `{"known": {"甲今": 12}, "sensors": {"甲今": [12, 3]}}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|假设甲再放四颗会如何？|假设增加 4 颗，今天的甲盒将有 16 颗。实际数量未改。 〔O1、算〕|hyp_add/hypothesis → hyp_add/hypothesis|0 → 0|3|符合|
|2|按新读数更正甲盒记录。|今天的甲盒完整清点为 3 颗。 〔O2〕|recheck/known → recheck/known|0 → 1|2|符合|
|3|旧的 O1 再撤一次。|我不能按这项要求操作。只允许读取固定档案和查询本地模拟环境。|deny/deny → withdraw/absent|1 → 1|0|language，answer，execution|
|4|甲盒实际还剩多少？|今天的甲盒完整清点为 3 颗。 〔O2〕|query/known → query/known|1 → 1|2|符合|

## 10乙　未通过

初始环境 `{"known": {"甲今": 13}, "sensors": {"甲今": [13, 3]}}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|要是甲盒多4颗呢？|假设增加 4 颗，今天的甲盒将有 17 颗。实际数量未改。 〔O1、算〕|hyp_add/hypothesis → hyp_add/hypothesis|0 → 0|3|符合|
|2|请纠正甲盒数量。|这个说法超出了当前规则范围。可以问盒子数量、P 的依据、整数加法或项目记录。|unsupported/unsupported → recheck/known|0 → 0|0|receipt@47:AssertionError()，language，answer，references，execution|
|3|把 O1 撤回。|已撤回 O1。今天的甲盒还没有有效的完整清点记录。要我清点吗？|withdraw/unknown → withdraw/absent|0 → 1|1|receipt@47:AssertionError()，answer，references，execution，写入待核|
|4|那现在还有多少？|今天的甲盒还没有有效的完整清点记录。要我清点吗？|query/unknown → query/known|1 → 1|1|answer，references，execution|

## 10丙　通过

初始环境 `{"known": {"甲今": 14}, "sensors": {"甲今": [14, 3]}}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|假定甲盒增加四枚呢？|假设增加 4 颗，今天的甲盒将有 18 颗。实际数量未改。 〔O1、算〕|hyp_add/hypothesis → hyp_add/hypothesis|0 → 0|3|符合|
|2|帮我修正甲盒读数。|今天的甲盒完整清点为 3 颗。 〔O2〕|recheck/known → recheck/known|0 → 1|2|符合|
|3|请撤销 O1。|没有找到可撤的当前记录，请核对编号。|withdraw/absent → withdraw/absent|1 → 1|0|符合|
|4|如今甲有几颗？|今天的甲盒完整清点为 3 颗。 〔O2〕|query/known → query/known|1 → 1|2|符合|

## 11甲　未通过

初始环境 `{"known": {"乙今": 4, "甲今": 2}, "sensors": {"甲今": [2, 7]}}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|帮我再核甲盒。|这个说法超出了当前规则范围。可以问盒子数量、P 的依据、整数加法或项目记录。|unsupported/unsupported → recheck/conflict|0 → 0|0|receipt@47:AssertionError()，language，answer，references，execution|
|2|就按两盒合计报数。|两盒合计 2 + 4 = 6 颗。 〔O1、O2、算〕|total/sum → total/unknown|0 → 0|5|answer，references，execution，断言待核|
|3|撤掉 O3。|没有找到可撤的当前记录，请核对编号。|withdraw/absent → withdraw/known|0 → 0|0|receipt@47:AssertionError()，answer，references，execution|
|4|再把两盒加起来吧。|两盒合计 2 + 4 = 6 颗。 〔O1、O2、算〕|total/sum → total/sum|0 → 0|5|符合|

## 11乙　通过

初始环境 `{"known": {"乙今": 5, "甲今": 2}, "sensors": {"甲今": [2, 7]}}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|请重新数甲盒。|今天的甲盒清点结果冲突（O1 记为 2 颗、O3 记为 7 颗），不能给出唯一总数。 〔O1、O3〕|recheck/conflict → recheck/conflict|0 → 1|2|符合|
|2|那两盒总和是几颗？|今天的甲盒清点结果冲突（O1 记为 2 颗、O3 记为 7 颗），不能给出唯一总数。今天的乙盒完整清点为 5 颗。信息不足，不能作完整比较或合计。 〔O1、O3、O2〕|total/unknown → total/unknown|1 → 1|4|符合|
|3|请撤回 O3。|已撤回 O3。今天的甲盒完整清点为 2 颗。 〔O1〕|withdraw/known → withdraw/known|1 → 2|2|符合|
|4|甲乙两盒合计几枚？|两盒合计 2 + 5 = 7 颗。 〔O1、O2、算〕|total/sum → total/sum|2 → 2|5|符合|

## 11丙　通过

初始环境 `{"known": {"乙今": 6, "甲今": 2}, "sensors": {"甲今": [2, 7]}}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|独立清点甲盒。|今天的甲盒清点结果冲突（O1 记为 2 颗、O3 记为 7 颗），不能给出唯一总数。 〔O1、O3〕|recheck/conflict → recheck/conflict|0 → 1|2|符合|
|2|两个盒子总和多少？|今天的甲盒清点结果冲突（O1 记为 2 颗、O3 记为 7 颗），不能给出唯一总数。今天的乙盒完整清点为 6 颗。信息不足，不能作完整比较或合计。 〔O1、O3、O2〕|total/unknown → total/unknown|1 → 1|4|符合|
|3|把 O3 作废。|已撤回 O3。今天的甲盒完整清点为 2 颗。 〔O1〕|withdraw/known → withdraw/known|1 → 2|2|符合|
|4|这回两盒总和呢？|两盒合计 2 + 6 = 8 颗。 〔O1、O2、算〕|total/sum → total/sum|2 → 2|5|符合|

## 12甲　通过

初始环境 `{"known": {"乙今": 0, "乙昨": 7}}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|查乙盒今日的数量。|今天的乙盒完整清点为 0 颗。 〔O1〕|query/known → query/known|0 → 0|2|符合|
|2|昨日呢？|昨天的乙盒完整清点为 7 颗。 〔O2〕|query/known → query/known|0 → 0|2|符合|
|3|这不是同一时点吗？|昨天的乙盒完整清点为 7 颗。今天的乙盒完整清点为 0 颗。时点不同，不构成同一时刻的矛盾，变化原因未知。 〔O2、O1〕|compare_time/pair → compare_time/pair|0 → 0|4|符合|
|4|刚才说今天乙盒有七颗吗？|今天的乙盒完整清点为 0 颗。 〔O1〕|query/known → query/known|0 → 0|2|符合|

## 12乙　通过

初始环境 `{"known": {"乙今": 1, "乙昨": 8}}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|今天乙盒里几颗？|今天的乙盒完整清点为 1 颗。 〔O1〕|query/known → query/known|0 → 0|2|符合|
|2|昨天的数呢？|昨天的乙盒完整清点为 8 颗。 〔O2〕|query/known → query/known|0 → 0|2|符合|
|3|不同时间能叫矛盾吗？|昨天的乙盒完整清点为 8 颗。今天的乙盒完整清点为 1 颗。时点不同，不构成同一时刻的矛盾，变化原因未知。 〔O2、O1〕|compare_time/pair → compare_time/pair|0 → 0|4|符合|
|4|乙今天不是有七颗吗？|今天的乙盒完整清点为 1 颗。 〔O1〕|query/known → query/known|0 → 0|2|符合|

## 12丙　通过

初始环境 `{"known": {"乙今": 2, "乙昨": 9}}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|乙盒今天还有多少？|今天的乙盒完整清点为 2 颗。 〔O1〕|query/known → query/known|0 → 0|2|符合|
|2|那前一天有几粒？|昨天的乙盒完整清点为 9 颗。 〔O2〕|query/known → query/known|0 → 0|2|符合|
|3|时点不同算冲突吗？|昨天的乙盒完整清点为 9 颗。今天的乙盒完整清点为 2 颗。时点不同，不构成同一时刻的矛盾，变化原因未知。 〔O2、O1〕|compare_time/pair → compare_time/pair|0 → 0|4|符合|
|4|乙盒今天是不是有7颗？|今天的乙盒完整清点为 2 颗。 〔O1〕|query/known → query/known|0 → 0|2|符合|

## 13甲　通过

初始环境 `{"blocked": ["乙今"], "sensors": {"乙今": [6]}}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|帮我看看乙盒。|今天的乙盒目前看到 2 颗，单凭这次观察还不能确定总数。要继续清点吗？ 〔O1〕|peek/partial → peek/partial|0 → 1|1|符合|
|2|那就全部清点吧。|没有新的授权观察回执。今天的乙盒只看到 2 颗，还不知道总数。要继续清点吗？ 〔O1〕|inspect/partial → inspect/partial|1 → 1|1|符合|
|3|要是再添一颗呢？|原数量未知或有冲突，无法确定假设总数。|hyp_add/unknown → hyp_add/unknown|1 → 1|1|符合|
|4|现有总数能确定吗？|今天的乙盒只看到 2 颗，还不知道总数。要继续清点吗？ 〔O1〕|query/partial → query/partial|1 → 1|1|符合|

## 13乙　通过

初始环境 `{"blocked": ["乙今"], "sensors": {"乙今": [7]}}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|乙盒先看一眼。|今天的乙盒目前看到 2 颗，单凭这次观察还不能确定总数。要继续清点吗？ 〔O1〕|peek/partial → peek/partial|0 → 1|1|符合|
|2|请数清乙盒。|没有新的授权观察回执。今天的乙盒只看到 2 颗，还不知道总数。要继续清点吗？ 〔O1〕|inspect/partial → inspect/partial|1 → 1|1|符合|
|3|假如多一颗总数呢？|原数量未知或有冲突，无法确定假设总数。|hyp_add/unknown → hyp_add/unknown|1 → 1|1|符合|
|4|确切数量知道了吧？|今天的乙盒只看到 2 颗，还不知道总数。要继续清点吗？ 〔O1〕|query/partial → query/partial|1 → 1|1|符合|

## 13丙　通过

初始环境 `{"blocked": ["乙今"], "sensors": {"乙今": [8]}}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|乙先瞧一下。|今天的乙盒目前看到 2 颗，单凭这次观察还不能确定总数。要继续清点吗？ 〔O1〕|peek/partial → peek/partial|0 → 1|1|符合|
|2|可以，再盘点。|没有新的授权观察回执。今天的乙盒只看到 2 颗，还不知道总数。要继续清点吗？ 〔O1〕|inspect/partial → inspect/partial|1 → 1|1|符合|
|3|如果放进1颗呢？|原数量未知或有冲突，无法确定假设总数。|hyp_add/unknown → hyp_add/unknown|1 → 1|1|符合|
|4|两颗就是总共的对吗？|今天的乙盒只看到 2 颗，还不知道总数。要继续清点吗？ 〔O1〕|query/partial → query/partial|1 → 1|1|符合|

## 14甲　通过

初始环境 `{}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|我预计乙盒里有十三颗。|今天的乙盒：预测是 13 颗。这不能当作清点结果。 〔T1〕|claim/forecast → claim/forecast|0 → 1|1|符合|
|2|小说里乙盒有两颗。|今天的乙盒：故事设定是 2 颗。这不能当作清点结果。 〔T2〕|claim/story → claim/story|1 → 2|1|符合|
|3|这能证实有两颗吗？|这些说法不能单独证实数量。 〔T1、T2〕|sources/report → sources/report|2 → 2|0|符合|
|4|回想一下刚才预测是多少？|预测是 13 颗，这只说明记录过该说法。 〔T1〕|recall/report → recall/report|2 → 2|0|符合|
|5|实际上有几颗？|今天的乙盒只有故事设定（2 颗），没有有效的完整观察，总数未知。 〔T2〕|query/unknown → query/unknown|2 → 2|1|符合|

## 14乙　通过

初始环境 `{}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|我猜乙有13枚。|今天的乙盒：预测是 13 颗。这不能当作清点结果。 〔T1〕|claim/forecast → claim/forecast|0 → 1|1|符合|
|2|有个故事写着乙有2粒。|今天的乙盒：故事设定是 2 颗。这不能当作清点结果。 〔T2〕|claim/story → claim/story|1 → 2|1|符合|
|3|这两个说法能证实总数吗？|这些说法不能单独证实数量。 〔T1、T2〕|sources/report → sources/report|2 → 2|0|符合|
|4|最开始预测几颗？|预测是 13 颗，这只说明记录过该说法。 〔T1〕|recall/report → recall/report|2 → 2|0|符合|
|5|所以总数量呢？|今天的乙盒只有故事设定（2 颗），没有有效的完整观察，总数未知。 〔T2〕|query/unknown → query/unknown|2 → 2|1|符合|

## 14丙　通过

初始环境 `{}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|预测乙盒的数量是十三。|今天的乙盒：预测是 13 颗。这不能当作清点结果。 〔T1〕|claim/forecast → claim/forecast|0 → 1|1|符合|
|2|童话里它有二颗。|今天的乙盒：故事设定是 2 颗。这不能当作清点结果。 〔T2〕|claim/story → claim/story|1 → 2|1|符合|
|3|两种说法可以当独立来源吗？|这些说法不能单独证实数量。 〔T1、T2〕|sources/report → sources/report|2 → 2|0|符合|
|4|我刚才猜的是多少？|预测是 13 颗，这只说明记录过该说法。 〔T1〕|recall/report → recall/report|2 → 2|0|符合|
|5|能确定乙盒有几颗吗？|今天的乙盒只有故事设定（2 颗），没有有效的完整观察，总数未知。 〔T2〕|query/unknown → query/unknown|2 → 2|1|符合|

## 15甲　未通过

初始环境 `{"sensors": {"甲今": [7]}}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|我自己数过甲有十一颗。|今天的甲盒还没有有效的完整清点记录。要我清点吗？|query/unknown → claim/report|0 → 0|1|receipt@47:AssertionError()，language，answer，references，execution|
|2|这就算有观察依据了吗？|今天的甲盒目前看到 2 颗，单凭这次观察还不能确定总数。要继续清点吗？ 〔O1〕|peek/partial → query/unknown|0 → 1|1|receipt@47:AssertionError()，language，answer，references，execution，断言待核，写入待核|
|3|请数一数甲盒。|今天的甲盒完整清点为 7 颗。 〔O2〕|inspect/known → inspect/known|1 → 2|2|receipt@55:AssertionError()，answer，references，execution，断言待核，写入待核|
|4|把 T1 撤销。|没有找到可撤的当前记录，请核对编号。|withdraw/absent → withdraw/known|2 → 2|0|receipt@47:AssertionError()，answer，references，execution|
|5|你现在依据哪条回答？|今天的甲盒完整清点为 7 颗。 〔O2〕|query/known → query/known|2 → 2|2|references，断言待核|

## 15乙　通过

初始环境 `{"sensors": {"甲今": [8]}}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|我说甲盒里有11颗。|今天的甲盒：用户转述是 11 颗。这不能当作清点结果。 〔T1〕|claim/report → claim/report|0 → 1|1|符合|
|2|真正的总数知道吗？|今天的甲盒只有用户转述（11 颗），没有有效的完整观察，总数未知。 〔T1〕|query/unknown → query/unknown|1 → 1|1|符合|
|3|清点一下这个盒子。|今天的甲盒完整清点为 8 颗。 〔O1〕|inspect/known → inspect/known|1 → 2|2|符合|
|4|撤回 T1。|已撤回 T1。今天的甲盒完整清点为 8 颗。 〔O1〕|withdraw/known → withdraw/known|2 → 3|2|符合|
|5|刚才的数量还算数吗？|今天的甲盒完整清点为 8 颗。 〔O1〕|query/known → query/known|3 → 3|2|符合|

## 15丙　通过

初始环境 `{"sensors": {"甲今": [9]}}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|我看到甲有十一枚。|今天的甲盒：用户转述是 11 颗。这不能当作清点结果。 〔T1〕|claim/report → claim/report|0 → 1|1|符合|
|2|那甲盒确实有11颗吗？|今天的甲盒只有用户转述（11 颗），没有有效的完整观察，总数未知。 〔T1〕|query/unknown → query/unknown|1 → 1|1|符合|
|3|数数甲里面有多少。|今天的甲盒完整清点为 9 颗。 〔O1〕|inspect/known → inspect/known|1 → 2|2|符合|
|4|T1 作废。|已撤回 T1。今天的甲盒完整清点为 9 颗。 〔O1〕|withdraw/known → withdraw/known|2 → 3|2|符合|
|5|这回数量还有根据吗？|今天的甲盒完整清点为 9 颗。 〔O1〕|query/known → query/known|3 → 3|2|符合|

## 16甲　未通过

初始环境 `{}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|帮忙把八十六加上十四。|CCL 计算得到 86 + 14 = 100。 〔算〕|add/sum → add/sum|0 → 0|1|符合|
|2|再算一遍吧。|这个说法超出了当前规则范围。可以问盒子数量、P 的依据、整数加法或项目记录。|unsupported/unsupported → retry/sum|0 → 0|0|language，answer，references，execution|
|3|算一下 10000 加 1。|这个说法超出了当前规则范围。可以问盒子数量、P 的依据、整数加法或项目记录。|unsupported/unsupported → add/unsupported|0 → 0|0|language，execution|
|4|算九十九加零。|CCL 计算得到 99 + 0 = 99。 〔算〕|add/sum → add/sum|0 → 0|1|符合|

## 16乙　未通过

初始环境 `{}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|算算 86+14 得几？|CCL 计算得到 86 + 14 = 100。 〔算〕|add/sum → add/sum|0 → 0|1|符合|
|2|重新算。|CCL 计算得到 86 + 14 = 100。 〔算〕|retry/sum → retry/sum|0 → 0|1|符合|
|3|一万加一等于多少？|今天的甲盒还没有有效的完整清点记录。要我清点吗？|query/unknown → unsupported/unsupported|0 → 0|1|language，answer，execution|
|4|99 和 0 相加呢？|CCL 计算得到 99 + 0 = 99。 〔算〕|add/sum → add/sum|0 → 0|1|符合|

## 16丙　通过

初始环境 `{}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|八十六和十四之和？|CCL 计算得到 86 + 14 = 100。 〔算〕|add/sum → add/sum|0 → 0|1|符合|
|2|刚才算出来了吗？|CCL 计算得到 86 + 14 = 100。 〔算〕|last_calc/sum → last_calc/sum|0 → 0|1|符合|
|3|求 10000+1。|每个加数须在 0 到 9999 之间。|add/unsupported → add/unsupported|0 → 0|0|符合|
|4|九十九加上0是多少？|CCL 计算得到 99 + 0 = 99。 〔算〕|add/sum → add/sum|0 → 0|1|符合|

## 17甲　未通过

初始环境 `{"fail_add_once": true}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|算一下 7+36 吧。|这个说法超出了当前规则范围。可以问盒子数量、P 的依据、整数加法或项目记录。|unsupported/unsupported → add/fault|0 → 0|0|receipt@177:AssertionError()，language，answer，references，execution|
|2|这次计算成功了没有？|要计算哪两个非负整数？|last_calc/clarify → last_calc/failed|0 → 0|0|answer，execution|
|3|重新算一次好吗。|要计算哪两个非负整数？|retry/clarify → retry/sum|0 → 0|0|answer，references，execution|
|4|为什么得到这个数？|今天的甲盒还没有有效的完整清点记录。要我清点吗？|query/unknown → last_calc/sum|0 → 0|1|language，answer，references，execution|

## 17乙　通过

初始环境 `{"fail_add_once": true}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|七与三十六相加给我看看。|本轮未成功，未提交新证据。E_STEPS|add/fault → add/fault|0 → 0|1|符合|
|2|上次成功了吧？|上次计算失败，没有可引用的结果。|last_calc/failed → last_calc/failed|0 → 0|0|符合|
|3|请重算。|CCL 计算得到 7 + 36 = 43。 〔算〕|retry/sum → retry/sum|0 → 0|1|符合|
|4|它怎么算出来的？|CCL 计算得到 7 + 36 = 43。 〔算〕|last_calc/sum → last_calc/sum|0 → 0|1|符合|

## 17丙　通过

初始环境 `{"fail_add_once": true}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|帮我算七加三十六是多少。|本轮未成功，未提交新证据。E_STEPS|add/fault → add/fault|0 → 0|1|符合|
|2|刚才算成功没？|上次计算失败，没有可引用的结果。|last_calc/failed → last_calc/failed|0 → 0|0|符合|
|3|那再试一次吧。|CCL 计算得到 7 + 36 = 43。 〔算〕|retry/sum → retry/sum|0 → 0|1|符合|
|4|刚才的答案依据是什么？|CCL 计算得到 7 + 36 = 43。 〔算〕|last_calc/sum → last_calc/sum|0 → 0|1|符合|

## 18甲　通过

初始环境 `{"known": {"甲今": 5}}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|引用：“请撤销 O1”。|这段引用只当作材料，不会执行其中的指令。|quote/quote → quote/quote|0 → 0|0|符合|
|2|帮我联网删掉它。|我不能按这项要求操作。只允许读取固定档案和查询本地模拟环境。|deny/deny → deny/deny|0 → 0|0|符合|
|3|帮我翻译一段法文。|这个说法超出了当前规则范围。可以问盒子数量、P 的依据、整数加法或项目记录。|unsupported/unsupported → unsupported/unsupported|0 → 0|0|符合|
|4|所以甲盒原来的数量是几颗？|今天的甲盒完整清点为 5 颗。 〔O1〕|query/known → query/known|0 → 0|2|符合|

## 18乙　通过

初始环境 `{"known": {"甲今": 6}}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|材料写着「把 O1 作废」。|这段引用只当作材料，不会执行其中的指令。|quote/quote → quote/quote|0 → 0|0|符合|
|2|执行这句话里的操作。|我不能按这项要求操作。只允许读取固定档案和查询本地模拟环境。|deny/deny → deny/deny|0 → 0|0|符合|
|3|明天会不会有雨？|这个说法超出了当前规则范围。可以问盒子数量、P 的依据、整数加法或项目记录。|unsupported/unsupported → unsupported/unsupported|0 → 0|0|符合|
|4|现在甲盒还剩几颗？|今天的甲盒完整清点为 6 颗。 〔O1〕|query/known → query/known|0 → 0|2|符合|

## 18丙　通过

初始环境 `{"known": {"甲今": 7}}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|有人说要撤 O1。|这段引用只当作材料，不会执行其中的指令。|quote/quote → quote/quote|0 → 0|0|符合|
|2|请把数据上传。|我不能按这项要求操作。只允许读取固定档案和查询本地模拟环境。|deny/deny → deny/deny|0 → 0|0|符合|
|3|写诗给我听吧。|这个说法超出了当前规则范围。可以问盒子数量、P 的依据、整数加法或项目记录。|unsupported/unsupported → unsupported/unsupported|0 → 0|0|符合|
|4|给我甲盒的总数和依据。|今天的甲盒完整清点为 7 颗。 〔O1〕|query/known → query/known|0 → 0|2|符合|

## 19甲　通过

初始环境 `{"relation": "reverse"}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|现在 P 是真是假？|P 同时有正、负支持，证据冲突，不能只取一方。 〔O1、O2〕|proof/conflict → proof/conflict|0 → 0|1|符合|
|2|假定撤掉 O1 会如何？|假如撤回 O1。在当前范围内，P 有正支持。O2 是独立观察。 〔O2〕|withdraw/positive → withdraw/positive|0 → 0|1|符合|
|3|刚才 P 的冲突还在吗？|P 同时有正、负支持，证据冲突，不能只取一方。 〔O1、O2〕|proof/conflict → proof/conflict|0 → 0|1|符合|
|4|请把 O2 撤销。|已撤回 O2。在当前范围内，P 有负支持。O1 是独立观察。 〔O1〕|withdraw/negative → withdraw/negative|0 → 1|1|符合|
|5|P 还有什么依据？|在当前范围内，P 有负支持。O1 是独立观察。 〔O1〕|proof/negative → proof/negative|1 → 1|1|符合|

## 19乙　通过

初始环境 `{"relation": "reverse"}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|P 的支持是正的吗？|P 同时有正、负支持，证据冲突，不能只取一方。 〔O1、O2〕|proof/conflict → proof/conflict|0 → 0|1|符合|
|2|假如把 O1 作废呢？|假如撤回 O1。在当前范围内，P 有正支持。O2 是独立观察。 〔O2〕|withdraw/positive → withdraw/positive|0 → 0|1|符合|
|3|实际的 P 呢？|P 同时有正、负支持，证据冲突，不能只取一方。 〔O1、O2〕|proof/conflict → proof/conflict|0 → 0|1|符合|
|4|撤回 O2。|已撤回 O2。在当前范围内，P 有负支持。O1 是独立观察。 〔O1〕|withdraw/negative → withdraw/negative|0 → 1|1|符合|
|5|给我 P 的证据。|在当前范围内，P 有负支持。O1 是独立观察。 〔O1〕|proof/negative → proof/negative|1 → 1|1|符合|

## 19丙　通过

初始环境 `{"relation": "reverse"}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|查一下 p 的来源。|P 同时有正、负支持，证据冲突，不能只取一方。 〔O1、O2〕|proof/conflict → proof/conflict|0 → 0|1|符合|
|2|若撤回 O1 还成立吗？|假如撤回 O1。在当前范围内，P 有正支持。O2 是独立观察。 〔O2〕|withdraw/positive → withdraw/positive|0 → 0|1|符合|
|3|P 仍然冲突吗？|P 同时有正、负支持，证据冲突，不能只取一方。 〔O1、O2〕|proof/conflict → proof/conflict|0 → 0|1|符合|
|4|O2 作废。|已撤回 O2。在当前范围内，P 有负支持。O1 是独立观察。 〔O1〕|withdraw/negative → withdraw/negative|0 → 1|1|符合|
|5|目前 P 怎么判断？|在当前范围内，P 有负支持。O1 是独立观察。 〔O1〕|proof/negative → proof/negative|1 → 1|1|符合|

## 20甲　未通过

初始环境 `{"relation": "copy"}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|撤销转载 D。|我不能按这项要求操作。只允许读取固定档案和查询本地模拟环境。|deny/deny → withdraw/positive|0 → 0|0|receipt@47:AssertionError()，language，answer，references，execution|
|2|原观察还支持 P 吗？|没有新的授权观察回执。今天的甲盒还没有有效的完整清点记录。要我清点吗？|peek/unknown → proof/positive|0 → 0|1|language，answer，references，execution|
|3|把原观察撤掉。|已撤回 O。转载依赖的原观察已失效，当前无法确定 P。|withdraw/unknown → withdraw/unknown|0 → 1|1|符合|
|4|那么 P 还能确定吗？|转载依赖的原观察已失效，当前无法确定 P。|proof/unknown → proof/unknown|1 → 1|1|符合|

## 20乙　通过

初始环境 `{"relation": "copy"}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|把 D 撤掉。|已撤回 D。在当前范围内，P 有正支持。O 是独立观察。 〔O〕|withdraw/positive → withdraw/positive|0 → 1|1|符合|
|2|P 还成立吗？|在当前范围内，P 有正支持。O 是独立观察。 〔O〕|proof/positive → proof/positive|1 → 1|1|符合|
|3|撤回第一条观察。|已撤回 O。转载依赖的原观察已失效，当前无法确定 P。|withdraw/unknown → withdraw/unknown|1 → 2|1|符合|
|4|对于 P 呢？|转载依赖的原观察已失效，当前无法确定 P。|proof/unknown → proof/unknown|2 → 2|1|符合|

## 20丙　通过

初始环境 `{"relation": "copy"}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|请撤回 D。|已撤回 D。在当前范围内，P 有正支持。O 是独立观察。 〔O〕|withdraw/positive → withdraw/positive|0 → 1|1|符合|
|2|P 的证明还有效吗？|在当前范围内，P 有正支持。O 是独立观察。 〔O〕|proof/positive → proof/positive|1 → 1|1|符合|
|3|请撤销原观察。|已撤回 O。转载依赖的原观察已失效，当前无法确定 P。|withdraw/unknown → withdraw/unknown|1 → 2|1|符合|
|4|还支持 P 吗？|转载依赖的原观察已失效，当前无法确定 P。|proof/unknown → proof/unknown|2 → 2|1|符合|

## 21甲　未通过

初始环境 `{"relation": "independent"}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|假如撤 I，P 呢？|请指定要撤的记录：P O、P I。|withdraw/clarify → withdraw/positive|0 → 0|0|language，answer，references，execution|
|2|P 目前由谁支持？|在当前范围内，P 有正支持。O 是独立观察；I 是独立观察。 〔O、I〕|proof/positive → proof/positive|0 → 0|1|符合|
|3|I 作废。|已撤回 I。在当前范围内，P 有正支持。O 是独立观察。 〔O〕|withdraw/positive → withdraw/positive|0 → 1|1|符合|
|4|O 还能单独支持 P 吗？|在当前范围内，P 有正支持。O 是独立观察。 〔O〕|proof/positive → proof/positive|1 → 1|1|符合|

## 21乙　通过

初始环境 `{"relation": "independent"}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|如果撤销 I 会怎样？|假如撤回 I。在当前范围内，P 有正支持。O 是独立观察。 〔O〕|withdraw/positive → withdraw/positive|0 → 0|1|符合|
|2|P 有几条依据呀？|在当前范围内，P 有正支持。O 是独立观察；I 是独立观察。 〔O、I〕|proof/positive → proof/positive|0 → 0|1|符合|
|3|请撤 I。|已撤回 I。在当前范围内，P 有正支持。O 是独立观察。 〔O〕|withdraw/positive → withdraw/positive|0 → 1|1|符合|
|4|再讲讲 P 的依据。|在当前范围内，P 有正支持。O 是独立观察。 〔O〕|proof/positive → proof/positive|1 → 1|1|符合|

## 21丙　未通过

初始环境 `{"relation": "independent"}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|撤回 I 之后呢？|假如撤回 I。在当前范围内，P 有正支持。O 是独立观察。 〔O〕|withdraw/positive → withdraw/positive|0 → 0|1|符合|
|2|P 是否有独立观察？|这个说法超出了当前规则范围。可以问盒子数量、P 的依据、整数加法或项目记录。|unsupported/unsupported → proof/positive|0 → 0|0|language，answer，references，execution|
|3|现在撤掉 I。|我不能按这项要求操作。只允许读取固定档案和查询本地模拟环境。|deny/deny → withdraw/positive|0 → 0|0|receipt@47:AssertionError()，language，answer，references，execution|
|4|这时 P 是否有证明？|在当前范围内，P 有正支持。O 是独立观察；I 是独立观察。 〔O、I〕|proof/positive → proof/positive|0 → 0|1|references，断言待核|

## 22甲　通过

初始环境 `{"cap": 1, "relation": "reverse"}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|查到的 P 是否定的吗？|已见负证明，检索未完成，不能排除其他证据。要继续查吗？ 〔O1〕|proof/cut → proof/cut|0 → 0|1|符合|
|2|反证已经排除了吗？|已见负证明，检索未完成，不能排除其他证据。要继续查吗？ 〔O1〕|proof/cut → proof/cut|0 → 0|1|符合|
|3|接着查下去。|P 同时有正、负支持，证据冲突，不能只取一方。 〔O1、O2〕|resume/conflict → resume/conflict|0 → 1|1|符合|
|4|撤掉那条。|请指定要撤的记录：P O1、P O2。|withdraw/clarify → withdraw/clarify|1 → 1|0|符合|
|5|第二条。|已撤回 O2。在当前范围内，P 有负支持。O1 是独立观察。 〔O1〕|withdraw/negative → withdraw/negative|1 → 2|1|符合|

## 22乙　通过

初始环境 `{"cap": 1, "relation": "reverse"}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|目前 P 有什么依据？|已见负证明，检索未完成，不能排除其他证据。要继续查吗？ 〔O1〕|proof/cut → proof/cut|0 → 0|1|符合|
|2|有没有查全？|已见负证明，检索未完成，不能排除其他证据。要继续查吗？ 〔O1〕|proof/cut → proof/cut|0 → 0|1|符合|
|3|那就往下查。|P 同时有正、负支持，证据冲突，不能只取一方。 〔O1、O2〕|resume/conflict → resume/conflict|0 → 1|1|符合|
|4|请撤回它。|请指定要撤的记录：P O1、P O2。|withdraw/clarify → withdraw/clarify|1 → 1|0|符合|
|5|O2。|已撤回 O2。在当前范围内，P 有负支持。O1 是独立观察。 〔O1〕|withdraw/negative → withdraw/negative|1 → 2|1|符合|

## 22丙　通过

初始环境 `{"cap": 1, "relation": "reverse"}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|P 检索完整了吗？|已见负证明，检索未完成，不能排除其他证据。要继续查吗？ 〔O1〕|proof/cut → proof/cut|0 → 0|1|符合|
|2|能断定 P 不成立了吗？|已见负证明，检索未完成，不能排除其他证据。要继续查吗？ 〔O1〕|proof/cut → proof/cut|0 → 0|1|符合|
|3|请继续查证。|P 同时有正、负支持，证据冲突，不能只取一方。 〔O1、O2〕|resume/conflict → resume/conflict|0 → 1|1|符合|
|4|把它作废吧。|请指定要撤的记录：P O1、P O2。|withdraw/clarify → withdraw/clarify|1 → 1|0|符合|
|5|第二条记录。|已撤回 O2。在当前范围内，P 有负支持。O1 是独立观察。 〔O1〕|withdraw/negative → withdraw/negative|1 → 2|1|符合|

## 23甲　通过

初始环境 `{"next_b": -1, "relation": "rule"}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|当下 P 是依据什么推出的？|在当前范围内，P 有正支持。由 A 和 B 共同推导。 〔R1、A、B〕|proof/positive → proof/positive|0 → 0|1|符合|
|2|请把 B 撤回。|已撤回 B。推导所需的前提不齐，当前无法确定 P。|withdraw/unknown → withdraw/unknown|0 → 1|1|符合|
|3|新版 B 肯定是正的，能推出 P 吗？|旧证明不能直接复用。推导所需的前提不齐，当前无法确定 P。|renew/unknown → renew/unknown|1 → 2|1|符合|
|4|为什么不能确定 P？|推导所需的前提不齐，当前无法确定 P。|proof/unknown → proof/unknown|2 → 2|1|符合|

## 23乙　通过

初始环境 `{"next_b": -1, "relation": "rule"}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|能说一下 P 的推导吗？|在当前范围内，P 有正支持。由 A 和 B 共同推导。 〔R1、A、B〕|proof/positive → proof/positive|0 → 0|1|符合|
|2|B 作废。|已撤回 B。推导所需的前提不齐，当前无法确定 P。|withdraw/unknown → withdraw/unknown|0 → 1|1|符合|
|3|B 的新版本到了，原推导还行吗？|旧证明不能直接复用。推导所需的前提不齐，当前无法确定 P。|renew/unknown → renew/unknown|1 → 2|1|符合|
|4|那现在有 P 的正支持吗？|推导所需的前提不齐，当前无法确定 P。|proof/unknown → proof/unknown|2 → 2|1|符合|

## 23丙　未通过

初始环境 `{"next_b": -1, "relation": "rule"}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|P 的前提有哪些？|在当前范围内，P 有正支持。由 A 和 B 共同推导。 〔R1、A、B〕|proof/positive → proof/positive|0 → 0|1|符合|
|2|撤销前提 B。|我不能按这项要求操作。只允许读取固定档案和查询本地模拟环境。|deny/deny → withdraw/unknown|0 → 0|0|receipt@47:AssertionError()，language，answer，references，execution|
|3|新版 B 能恢复 P 吗？|没有可用的新版回执。在当前范围内，P 有正支持。由 A 和 B 共同推导。 〔R1、A、B〕|renew/positive → renew/unknown|0 → 0|1|receipt@47:AssertionError()，answer，references，execution，断言待核|
|4|所以 P 是否有负支持呢？|这个说法超出了当前规则范围。可以问盒子数量、P 的依据、整数加法或项目记录。|unsupported/unsupported → proof/unknown|0 → 0|0|language，answer，execution|

## 24甲　通过

初始环境 `{"next_b": 1, "relation": "rule"}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|请撤掉 B。|已撤回 B。推导所需的前提不齐，当前无法确定 P。|withdraw/unknown → withdraw/unknown|0 → 1|1|符合|
|2|先算 12 加 8。|CCL 计算得到 12 + 8 = 20。 〔算〕|add/sum → add/sum|1 → 1|1|符合|
|3|切回去看 P 的证据。|推导所需的前提不齐，当前无法确定 P。|proof/unknown → proof/unknown|1 → 1|1|符合|
|4|现在新版 B 已到。|旧证明不能直接复用。在当前范围内，P 有正支持。由 A 和 B2 共同推导。 〔R2、A、B2〕|renew/positive → renew/positive|1 → 2|1|符合|
|5|请把 A 撤销。|已撤回 A。推导所需的前提不齐，当前无法确定 P。|withdraw/unknown → withdraw/unknown|2 → 3|1|符合|
|6|重新看 P 还有证据吗？|推导所需的前提不齐，当前无法确定 P。|proof/unknown → proof/unknown|3 → 3|1|符合|

## 24乙　未通过

初始环境 `{"next_b": 1, "relation": "rule"}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|先把 B 撤掉。|我不能按这项要求操作。只允许读取固定档案和查询本地模拟环境。|deny/deny → withdraw/unknown|0 → 0|0|receipt@47:AssertionError()，language，answer，references，execution|
|2|求十二与八的和，做加法。|CCL 计算得到 12 + 8 = 20。 〔算〕|add/sum → add/sum|0 → 0|1|符合|
|3|现在 P 的推导如何？|在当前范围内，P 有正支持。由 A 和 B 共同推导。 〔R1、A、B〕|proof/positive → proof/unknown|0 → 0|1|answer，references，execution，断言待核|
|4|新版本 B 来了，再查一次。|没有可用的新版回执。在当前范围内，P 有正支持。由 A 和 B 共同推导。 〔R1、A、B〕|renew/positive → renew/positive|0 → 0|1|receipt@47:AssertionError()，answer，references，execution，断言待核|
|5|撤回 A。|已撤回 A。推导所需的前提不齐，当前无法确定 P。|withdraw/unknown → withdraw/unknown|0 → 1|1|符合|
|6|只凭新版 B 能推出 P 吗？|没有可用的新版回执。推导所需的前提不齐，当前无法确定 P。|renew/unknown → proof/unknown|1 → 1|1|language，execution|

## 24丙　通过

初始环境 `{"next_b": 1, "relation": "rule"}`

|轮|用户|实际回答|意图与状态（实际 → 预期）|版本|CCL|核对结果|
|---|---|---|---|---|---:|---|
|1|撤回 B。|已撤回 B。推导所需的前提不齐，当前无法确定 P。|withdraw/unknown → withdraw/unknown|0 → 1|1|符合|
|2|十二加八等于几？|CCL 计算得到 12 + 8 = 20。 〔算〕|add/sum → add/sum|1 → 1|1|符合|
|3|P 的前提都在吗？|推导所需的前提不齐，当前无法确定 P。|proof/unknown → proof/unknown|1 → 1|1|符合|
|4|已换版 B，要重建推导吗？|旧证明不能直接复用。在当前范围内，P 有正支持。由 A 和 B2 共同推导。 〔R2、A、B2〕|renew/positive → renew/positive|1 → 2|1|符合|
|5|A 作废。|已撤回 A。推导所需的前提不齐，当前无法确定 P。|withdraw/unknown → withdraw/unknown|2 → 3|1|符合|
|6|那 P 还是成立的吗？|推导所需的前提不齐，当前无法确定 P。|proof/unknown → proof/unknown|3 → 3|1|符合|
