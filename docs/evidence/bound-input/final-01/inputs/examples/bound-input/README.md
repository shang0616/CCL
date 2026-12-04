# 用外部整数文件做统计

双击仓库根目录“启动CCL.cmd”。窗口点“统计示例”，再点“选择数据文件”，选择这里的 numbers.txt。点“解释运行”或“本机运行（实验）”。换一个数据文件后重新运行即可，同一份程序不需要改数组。

结果固定为五行：**数据数量、总和、最小值、最大值、严格大于阈值的数量**。numbers.txt 的结果是 `6、44、-5、20、2`；other-numbers.txt 是 `4、6、-3、12、1`。窗口保留原始数字输出，不替CCL计算统计。阈值在主程序的第一条语句：`令 阈值 = 10`；英文程序对应 `let threshold = 10`。

在仓库根目录也可用命令行（两条路径都复用S6每次Cargo构建及固定exe机制）：

```powershell
python -X utf8 tools/run_program.py examples/bound-input/statistics-zh.cclng --mode interpret --input examples/bound-input/numbers.txt
python -X utf8 tools/run_program.py examples/bound-input/statistics-zh.cclng --mode native --input examples/bound-input/numbers.txt
```

普通CCL CLI支持检查、导出IR和解释执行；输入路径只绑定到run，不进入IR：

```powershell
.\tools\ccl.ps1 check examples/bound-input/statistics-zh.cclng
.\tools\ccl.ps1 emit-ir examples/bound-input/statistics-zh.cclng --output target/statistics.ccir
.\tools\ccl.ps1 run examples/bound-input/statistics-zh.cclng --input examples/bound-input/numbers.txt
```

数据须为UTF-8，每行一个I64十进制整数。允许一个开头BOM、LF/CRLF、正负号和两侧ASCII空格/Tab。末尾换行正常；内部空行、小数、逗号、注释、其他字符、非法UTF-8、I64越界均报错，不跳过。空文件显示“没有可统计的数据”。例如 `-5`、`+10`、`11` 可分别放在三行。中文或带空格路径可从窗口选择；命令行请加引号。

上限为原始输入1,048,576字节、10,000项。默认运行预算仍为原S0预算；每字节及每项填充计步，较大的合法输入可能先耗尽执行预算，可显式用 `--steps 2000000`。数组分配计入现有payload配额；原始快照另有固定字节上限。解析完全成功才交付拥有数组。重复读取同一运行的快照，得到独立拥有数组；普通只读统计不消费、不深复制。每次运行重新读取文件。

数据错误会分别显示“数据文件第几行”和“CCL源码第几行”；窗口“定位错误”只跳到源码读取调用。求和按输入顺序逐项检查I64溢出，溢出定位源码的加法；不会输出未完成的一组统计。改变输入顺序可能改变是否溢出。

这是RFC0004的**有限宿主绑定输入**，只读本次明确绑定的普通文件。它不提供任意路径读写、完整String/Result/CSV或通用文件系统API。本机仍是已有Core IR→C→GCC有限子集，支持本例；文本、数组或浮点值的直接输出仍不支持，不会静默改用解释器。验证范围为当前Windows GNU工作区；没有性能排名或新增易学性结论。
