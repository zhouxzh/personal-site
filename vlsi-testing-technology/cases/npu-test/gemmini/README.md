# Gemmini 32 位固定故障实验

[课件第 132 页](https://zhouxianzhong.cn/courses/vlsi-testing-technology/presentation/case-npu-tmr#132) · [逐位查询](https://zhouxianzhong.cn/courses/vlsi-testing-technology/presentation/case-npu-tmr#143) · [256 组结果](scan.csv) · [汇总](summary.csv) · [图片算例](examples.csv)

同一个 Chipyard GemminiRocketConfig 使用两种数据流。对 360 张 Digits 图片，两个无故障程序的 3,600 个类别分数均与原模型一致，答对 344 张，分数校验值 1048214491。每个位置各有 32 位 × 2 种固定值。每个条件重新启动 Verilator TestDriver，独立执行 Rocket 裸机程序。两种位置、两种数据流共 256 次故障仿真和 2 次基线仿真，另有四次 CPU 读回复核。

| 位置 | 数据流 | 平均准确率 | 最差准确率 | 并列最差的位号与固定值 |
| --- | --- | ---: | ---: | --- |
| c1 | WS | 93.32% | 23.06% | 位 7 固定为 0 |
| c1 | OS | 85.92% | 58.06% | 位 14～16 固定为 1 |
| sram | WS | 82.10% | 53.06% | 位 13～29 固定为 1 |
| sram | OS | 69.39% | 10.28% | 位 13～30 固定为 1 |

[PE 准确率曲线](../../../../website/content/vlsi-testing-technology/src/presentation/assets/npu-tmr/gemmini-c1-correct.svg) · [SRAM 读线准确率曲线](../../../../website/content/vlsi-testing-technology/src/presentation/assets/npu-tmr/gemmini-sram-correct.svg)

## 选了哪两处电路

[Gemmini PE 源码](https://github.com/ucb-bar/gemmini/blob/25809f78323a729ef76fb68f3cedd8a24da2942b/src/main/scala/gemmini/PE.scala) 中 c1 和 c2 交替工作。生成的阵列含 16 × 16 个单元，选定零起编号 mesh_3_3.tile_0_0 的 c1 输出。在 [build.py](build.py) 中保留原寄存器的时序写入，所有消费者都看到强制后的值。WS 用低 8 位作有符号权重，OS 将本地部分和用于乘加和移位饱和输出。PE 间数据宽度为 20 位。本文没有遍历其他 PE 或 c2。

[AccumulatorMem 源码](https://github.com/ucb-bar/gemmini/blob/25809f78323a729ef76fb68f3cedd8a24da2942b/src/main/scala/gemmini/AccumulatorMem.scala) 对应第二处。选择 Scratchpad.acc_mems_0 的 TwoPortSyncMem 读端第 3 个通道（从 0 开始）。强制读改写加法器与读响应队列共享的 32 位信号，覆盖该通道的所有地址。它模拟一条物理读数据线固定的故障，不能解释为单个 SRAM 位单元损坏。记录中 ACC 后首列是是否选中存储体 0 的布尔标记，1 表示存储体 0，0 表示存储体 1。

每次强制只改动一个位置和一位，0 表示 SA0，1 表示 SA1。仿真器命令行参数 +fi=0 关闭注入。其余编号为 1 + 2 × bit + sa，读线再加 64。例如 32 表示 c1 位 15 固定为 1，96 表示 SRAM 位 15 固定为 1。

## 传播路径和统计

[digits.c](digits.c) 使用真实 RoCC 指令，INT8 输入和权重、INT32 偏置及分数，矩阵为 360 × 64 乘 64 × 10。每批最多 16 张，最后一批 8 张，类别维度补到 16。仅对前 10 个分数取 argmax，并列时取最小类别号。每次 DMA 读响应握手采集 16 个 32 位值，保留 [258 份压缩记录](logs)。脚本检查行数、输出顺序、未受影响的九列、六个填充零、两处未注入的状态以及仿真正常结束。对照数据 [gold.csv](gold.csv) 来自原向量，输入向量的 SHA256 由 [gold.py](gold.py) 校验，随后重新执行标量乘加。

- opportunities 和 activated 分别给出采样数、强制后不同于同拍原值的次数。c1 在 io_in_valid 时采样，读线在同步 RAM 读数据有效时采样。二者分母不同，不能用激活总数直接给两处的危险程度排序。反馈路径中的原值已经可能包含早先的错误。
- scores、flips 分别统计分数变化和分类变化的图片数。flips = lost + fixed + wrong_to_wrong，correct = 344 − lost + fixed。predicted3 是预测为数字 3 的张数。peak 是相对于干净分数的最大绝对偏差。每个点的分母始终是 360。
- summary.csv 的平均值按 64 种单故障等权。minimum 以张为单位，并列时只列首个最低点。at_least_95 统计准确率至少为 95% 的故障数。不要据此推算生产良率、芯片故障概率或芯片整体覆盖率。
- 读线还有一次独立算术复核。[segments.csv](segments.csv) 保留数字 3 的偏置和四段点积。WS 对存储体 0 的 184 张图片各读五次，分四段读改写并最终读出。OS 对全部 360 张图片各读两次，先读偏置累加完整点积，最后读出。每次在读值上强制位，再按 32 位有符号回绕加法更新。脚本核对所有读线故障的分数与激活次数。
- [check.c](check.c) 另外让 Rocket 从输出缓冲区读回分数。对 +fi=32 和 +fi=96 各跑 WS、OS，核对[四份记录](cross)中的正确数、分数差异数、分类变化数、填充列与全分数校验值。校验值是 32 位滚动哈希，不能代替形式化等价证明。

## 复核和重跑

只复核仓库内数据时，在本目录运行 python3 analyze.py 和 python3 figures.py 即可。使用 Python 3 标准库。网页只使用结果派生的 SVG 及交互表。原始仿真日志和模型数据不进入网站。

在 zhong3 的 ~/OpenNPU-VP/gemmini-lab 下，现有工程已生成 [Chipyard 1.13.0](https://github.com/ucb-bar/chipyard/tree/1.13.0) 的 GemminiRocketConfig。Gemmini 提交 25809f78323a729ef76fb68f3cedd8a24da2942b，gemmini-rocc-tests 提交 1a1a1c6bd60df6d7cae3d87aac96c8f406cae084。使用 firtool 1.75.0、Verilator 5.020、GCC 13.2.0 和 DRAMSim2。基本环境与无故障运行见服务器 gemmini-lab/README.md。完整重跑依赖该工程的 env.sh、cy 生成目录、FESVR、DRAMSim2、RISC-V 工具、裸机测试头文件和 ../build/cycles/vectors.h。这里归档了注入与复核代码，不包含整个工具链或第三方工程。

把本目录的脚本、C 源码及 verilator.args 放入工程的 fi/。build.py 只改写 fi/rtl 内的副本和单独的文件列表，原始 RTL 和无故障仿真器保持不变。首次运行时使用空的 fi/logs 目录。run.py 会跳过已存在的 .gz 文件，改变硬件、测试程序或数据后应另存旧日志再运行。以下命令在 gemmini-lab 根目录执行。

    source env.sh
    python3 fi/gold.py
    python3 fi/build.py
    bash fi/cc.sh digits_ws digits_os
    CROSS=1 bash fi/cc.sh digits_ws digits_os
    JOBS=9 python3 fi/run.py
    python3 fi/cross.py
    python3 fi/analyze.py

仅调试指定故障时可运行 python3 fi/run.py 0 32 96。两种数据流各跑一遍。脚本中的路径以本次 zhong3 用户目录工程为准。
