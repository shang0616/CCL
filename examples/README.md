# CCL 中英文样例与数据使用规则

这些程序已进入自动验证。样例能运行不等于实际使用者已证明其易学性；当前没有招募用户试验。

## 先统计 再复用数据

中文：

```text
函数 统计总和(数据: 数组<整数>) -> 整数:
    返回 总和(数据)

函数 主程序():
    令 数据 = [1, 2, 3]
    输出(统计总和(数据))
    输出(长度(数据))
```

英文：

```text
fn total(data: Array<I64>) -> I64:
    return sum(data)

fn main():
    let data = [1, 2, 3]
    print(total(data))
    print(len(data))
```

参数没有可变或消费标记时，数组只被借用来读取。两次调用使用同一份数组元素，没有自动复制。输出是 6、3。

## 完整程序与预期

| 任务 | 中文 | 英文 | 关键结果 |
|---|---|---|---|
| 数组统计及函数分解 | [统计](zh-CN/statistics.ccl) | [statistics](en/statistics.ccl) | 1..101 总和 5050、偶数和 2550、长度 100 |
| 数据继续复用及嵌套只读 | [复用](zh-CN/reuse.ccl) | [reuse](en/reuse.ccl) | 6、12、3；只有一次数组分配 |
| 原地修改 | [修改](zh-CN/mutation.ccl) | [mutation](en/mutation.ccl) | [2,3,4]，总和 9 |
| 返回新数据 | [新数据](zh-CN/new-data.ccl) | [new-data](en/new-data.ccl) | 新数组 [2,4,6]，原数组仍 [1,2,3] |
| 消费后重新赋值 | [消费](zh-CN/consumption.ccl) | [consumption](en/consumption.ccl) | 6、15、9；显式消费后 var 可重新赋值 |
| 映射 筛选 顺序归约 | [数据流程](zh-CN/pipeline.ccl) | [pipeline](en/pipeline.ccl) | [1,3,5,7]，筛选大于3后和为12；保留原数据 |
| 空区间与边界 | [范围](zh-CN/ranges.ccl) | [ranges](en/ranges.ccl) | 空/逆序长度0，-2..3和0，I64上界不溢出 |
| 读写冲突诊断 | [错误](zh-CN/borrow-error.ccl) | [borrow-error](en/borrow-error.ccl) | E_BORROW，指向冲突读取参数 |
| 修复读写冲突 | [修复](zh-CN/repair.ccl) | [repair](en/repair.ccl) | 先读长度再写入，结果 [3,2,3] |
| 多义别名诊断 | [歧义](zh-CN/alias-error.ccl) | [alias-error](en/alias-error.ccl) | E_ALIAS_AMBIGUOUS；列 map/filter，S0 不依类型选择 |
| 跨函数 Fault | [故障](zh-CN/fault.ccl) | [fault](en/fault.ccl) | E_DIV_ZERO 及两层调用位置；所有拥有数组释放 |
| 条件/循环的非平凡计算 | [最大公约数](zh-CN/gcd.ccl) | [gcd](en/gcd.ccl) | gcd(48,18)=6、gcd(0,7)=7 |

## 为什么写入和消费要标记

| 意图 | 函数声明参数 | 调用处 | 调用后 |
|---|---|---|---|
| 只读 | `数据: 数组<整数>` | `统计总和(数据)` | 原数据可继续使用 |
| 修改原数组 | `可变 数据: 数组<整数>` | `逐项加一(可变 数据)` | 同一数组内容已更新 |
| 交出数组 | `消费 数据: 数组<整数>` | `消费并统计(消费 数据)` | 原绑定不可再读；var 可重新赋值 |

标量整数/浮点/布尔按值复制。数组赋给另一绑定须显式 `消费 数据`，或用 `复制(数据)` 新分配；编译器不会自动复制整个数组来使程序通过。借用不能从函数返回；可返回新建或显式复制的拥有数组。

## 错误修复与失败注入

```powershell
.\tools\ccl.ps1 check examples/zh-CN/borrow-error.ccl --locale zh-CN
.\tools\ccl.ps1 run examples/zh-CN/repair.ccl --locale zh-CN
.\tools\ccl.ps1 run examples/en/fault.ccl --json
.\tools\ccl.ps1 run examples/en/fault.ccl --fail-allocation 2 --json
.\tools\ccl.ps1 run examples/en/fault.ccl --quota-bytes 7 --json
```

命令从项目根目录执行。借用冲突使用文件、行、列和错误码定位。受控 Fault 逐层清理并记录调用位置；输出和已完成的原地修改不回滚。

配额不足是 E_QUOTA，可检测的 payload 分配失败是 E_ALLOC。失败注入只模拟后者，不能证明系统杀进程、宿主内存耗尽或机器断电后仍执行析构；这些由后续外部恢复机制处理。
