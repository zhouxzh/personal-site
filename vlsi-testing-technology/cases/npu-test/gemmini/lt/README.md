# Gemmini 功能级 SystemC/TLM-2.0 模型

在 zhong3 的 ~/OpenNPU-VP/gemmini-tlm 运行。模型独立于 QBox 注册代码。main.cc 和平台配置沿用本机 QBox 示例。CPU 运行裸机程序，GemminiTlm 通过阻塞式 b_transport 接收命令，再通过独立发起端口读写 DDR。仿真过程无需 Chipyard、RTL 或 Verilator。

## 复现

在已有 OpenNPU-VP 目录下保留 build/arm/install、build/rv64/install 和 build/rv-tools。需要 CMake、C++17、aarch64-linux-gnu-gcc、riscv64-unknown-elf-gcc、Python 3。使用小端主机。

    cd ~/OpenNPU-VP/gemmini-tlm
    bash run.sh
    python3 verify.py
    python3 verify.py --reference

最后一行可选，离线读取相邻 gemmini-lab/fi/scan.csv 和 logs/*.gz。压缩包未附外部依赖或历史日志。run.sh 会重新生成 results 下的日志和二进制输出。verify.py 检查两个 CPU 的结果和无故障参考，生成 summary.csv。带 --reference 时还逐行检查故障输出和计数。results/verification.txt 保存本次检查结果。

## 接口与建模边界

gemmini_tlm.h 提供 32 位 target_socket 和 initiator_socket。平台将 0x10000000 映射到模块偏移 0。按以下字节偏移访问小端 32 位寄存器。

|偏移|用途|
|---|---|
|0、4|rs1 低、高半字|
|8、12|rs2 低、高半字|
|16|写 funct 同步执行|
|20|上次命令状态。0 成功，1 不支持，2 顺序错误，3 tile 非法，4 DDR 越界，5 DMA 错误|
|24|写 0 关闭故障，写 1+2×bit+sa 选择故障。写入时清配置、阵列有效标志和计数，保留存储内容|
|28、32、36|故障读机会、实际改变数、含补零列的 MAC 次数|

命令编码参照 gemmini-rocc-tests/include/gemmini.h。支持 CONFIG_EX、三组 CONFIG_LD、CONFIG_ST、MVIN/2/3、PRELOAD、COMPUTE_PRELOADED、OS COMPUTE_ACCUMULATE 和全宽 MVOUT。tile 描述符的高 16 位是行数，下一段 16 位是列数，低 32 位是本地行地址。最高三位分别控制累加器选择、累加写和全宽输出。单块最多 16×16。DDR 范围为 [0x80000000,0x90000000)。

实现范围限定为有符号 INT8 输入和权重、INT32 偏置与回绕累加、单位缩放、无激活、无转置。逻辑 scratchpad 256 KiB，累加器 64 KiB。WS 每块预装权重，OS 以空 D 开始并保留部分和。未实现原生 RoCC 指令译码、LOOP_WS、卷积、虚拟地址转换或流水线时序。仅传递下游 TLM 延迟，不能从 QBox 日志推导实际 NPU 吞吐量。

## Digits 回归

vectors.h 来自 ../build/cycles/vectors.h。firmware.c 将 64×10 权重补齐为 64×16，每批最多 16 张，最后一批 8 张。偏置使用零步长广播。每组包含 360 张，输出每行前 10 项参与分类，后 6 项应为零。无故障时两种数据流均为 344/360，校验和 1048214491。

故障固定在累加器 bank 0 的 lane 3 读口，覆盖累加读与输出读。WS 按批次在行 0 和 512 交替，每个受影响样本读 5 次，共 184×5=920 次。OS 全部使用行 0，每个样本读 2 次，共 720 次。该差异依赖本次映射和调度。未建模 PE 内部流水寄存器故障。

每个 CPU 先 OS 后 WS，每种数据流按 fault 0 到 64 运行。results/*.bin 依次记录 130×360×16 个小端 INT32。两端逐字节一致，与离线参考逐项相符。不要只比较哈希值，例如 WS 符号位两种故障的校验和均为 3195698139，正确数分别为 267 和 322。


## 松散时序（LT）

在已有环境运行 bash run.sh 和 BATCH=1 bash run.sh，再运行 python3 timing.py 和 python3 verify.py --reference。仓库中的 lt 目录可复制到 OpenNPU-VP 下，命名为 gemmini-tlm。离线参考也可直接使用仓库 gemmini 下的 scan.csv 和 logs。Git 仅保存两组原始串口记录及汇总，不含二进制轨迹。无需 QBox 即可在 lt 目录用 python3 timing.py --counts-only 复算 timing.csv，逐批核对四项拍数。完整核对需要重新仿真生成轨迹。

四个只读计数器偏移为 40、44、48、52 字节，按顺序对应 DMA、暂存器、阵列和累加器。写偏移 24 清零。每条 LT 记录包含 WS 标志、已完成图片数和四个累计拍数。第零条已计入权重搬运。charge 向 b_transport 的 delay 追加时间，计数只取本模块的贡献。忽略 CPU 和总线竞争。每拍 5 ns 是假设值，QBox 的 Simulation Time 不用于计算性能。

每批 m 张，权重初始化一次共 160 拍。DMA 每条启动 8 拍，每 16 字节一拍，偏置按行传输。每批 6 条命令，共 48+12m 拍。暂存器读写每行一拍，共 64+8m 拍。阵列按矩形波前每块 m+30 拍，WS 额外串行装载 16 拍。每批 4 块。累加器按每行一次读或写各一拍，偏置写和结果读共 2m 拍，另有 OS 一次或 WS 四次读改写。未校准重叠、流水线、外部存储等待或真实频率。

单张与上限 16 两种策略都对 360 张图片做推理。首批包含权重装载，平均时间为总时间除以 360。单张模式仅跑无故障。16 张模式另跑故障回归。数据来自 scikit-learn load_digits 的既有测试划分。
