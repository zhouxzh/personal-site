# 一批 360 张手写数字的 SystemC 逐周期对照

[课件第 69 页](https://zhouxianzhong.cn/courses/vlsi-testing-technology/presentation/case-npu-tmr#69) · [默认结果](results/summary.csv) · [94 组参数](results/sweep.csv)

QBox 提供功能与动态计数基准。独立的 SystemC 3.0.2 模型逐拍执行六个实际 ELF 内核所用的指令子集。ARM 指 AArch64，RISC-V 指 RV64IM。二者共用单发射 IF/ID/EX 三级流水，便于隔离程序指令序列的差异。周期精度仅针对下述教学微架构，不能据此预测 Cortex-A53 或某款 RISC-V 芯片的速度。

|路径|总周期|首张 µs|稳态间隔 µs|整批平均 µs/张|张/秒|相对同 CPU 标量|
|---|---:|---:|---:|---:|---:|---:|
|ARM 标量|2811248|78.10|78.09|78.090|12806|1.00×|
|ARM + NPU 单值写|394986|76.18|10.79|10.972|91142|7.12×|
|ARM + NPU 四字节打包|277258|44.11|7.60|7.702|129843|10.14×|
|RV64 标量|3054248|84.84|84.84|84.840|11787|1.00×|
|RV64 + NPU 单值写|432712|83.67|11.82|12.020|83196|7.06×|
|RV64 + NPU 四字节打包|314616|51.51|8.62|8.739|114425|9.71×|
|仅 NPU，数据已就位|106920|2.97|2.97|2.970|336700|—|

首张从首次取指计至第十个分数写回，含协同路径一次性上传权重。稳态由相邻图片完成时刻计算。整批计至内核返回，不计系统启动、分类判决和结果核验。吞吐量为 360 × 10⁸ / 总周期。打包使整批 MMIO 写次数从 24050 降至 6290。ARM 首张加速仅 78.10 / 44.11 ≈ 1.77 倍，连续处理才摊薄初始化成本。

## 如何核算周期

100 MHz 下每拍 10 ns。普通操作 1 拍，乘法或乘加 3 拍，跳转成功多付 2 拍。普通访存和 MMIO 默认分别占 2、4 拍。启动写阻塞等待阵列。每张分 8 块，每块从片内按 4 字节/拍装入 80 字节权重，随后计算 17 拍。阵列忙 296 拍，再用 1 拍观察完成信号。

    总周期 = 2 + insns + 2 × (taken + mult)
           + (ram_cycles − 1) × (loads + stores)
           + (bus_cycles − 1) × (mmio_read + mmio_write)
           + 协同等待

标量的协同等待为零，默认协同路径为 360 × 297。仅 NPU 行单独统计阵列与握手。各配置均得到 344/360，逐项比对每批 3600 个整数分数。默认六个程序另与 QBox 动态计数交叉核对。见 firmware.csv 的 ELF 摘要、各路径 images.csv 和第 67 号样本的 arm-pack-edges.csv。

## 在 zhong3 的已配置 OpenNPU-VP 环境复现

本目录的仿真文件放在 verification/cycles，另使用同级 architecture 下更新的 measure.py 保留各模式 ELF。依赖原项目的 digits 数据、交叉工具链、QBox 和 build/arm/install 下的 SystemC 头文件与库。

    cd ~/OpenNPU-VP
    python3 verification/architecture/measure.py
    bash verification/cycles/build.sh
    python3 verification/cycles/run.py

确认输出 PASS 94 runs，结果位于 results/cycles。课件图表使用本仓库归档的 CSV，figures.py 和 interactive.js 用于生成网页资源。

## 选择性 TMR 会不会降低吞吐量？

[第 81 页](https://zhouxianzhong.cn/courses/vlsi-testing-technology/presentation/case-npu-tmr#81) · [34 行综合比较](results/tmr/joint.csv) · [43,520 条逐周期重放](results/tmr/replay.csv) · [原准确率统计](results/tmr/summary.csv) · [原综合资源](results/tmr/resources.csv)

H 从 0 到 16，保护部分和最高 H 位。每次写回将寄存器 A 的指定位固定为 0 或 1，高位用 A、B、C 逐位多数表决，低位直接用 A。乘加逻辑、布线和表决器假定无故障。每张图 640 次乘加，时钟 100 MHz，数据预置、单请求且无重叠。主机路径另取 ARM 和 RV64 的四字节打包程序。

|调度|H|阵列加握手|张/秒|ARM 协同 μs/张|RV64 协同 μs/张|
|---|---|---:|---:|---:|---:|
|原周期内并行表决|0～16|297 拍|336,700|7.702|8.739|
|每个计算波前额外等待一拍|0|297 拍|336,700|7.702|8.739|
|每个计算波前额外等待一拍|1～16|433 拍|230,947|9.062|10.099|

每轮 20 拍装载、17 个波前，共 8 轮及 1 拍握手。额外等待情景的 136 拍来自全阵列保持，含最后一个波前。各位并行表决，无逐位串行等待。两个情景分别求前沿，调度由时序假设决定。额外等待仅用于敏感性分析，资源表沿用原 80 个 PE 的综合结果，未估算控制器和布线。[后续 ECP5 布线与时序分析](../pnr/README.md)给出了逐档频率估计，固定 100 MHz 的结果仅作假设对照。

每档 2,560 个位置与极性组合等权，平均准确率 = correct / 921600，最差准确率 = minimum / 360。joint.py 使用整数正确数比较，最大化平均与最差准确率、吞吐量，最小化额外 FF、LUT6 和阵列周期。所有维度不差且至少一项严格更好才算支配。吞吐量与周期数单调反向，两项资源也成比例，不重复打分。两种情景下 mean_front 为 H=0～8，纳入最差准确率后 joint_front 为 H=0～9 和 16。H=9 与 H=10～15 最差均为 343 张，前者平均正确数更高且更省资源。H=16 最差为 344 张，能保留全部原始分数。

示例门槛为每个故障至少正确 342 张、阵列吞吐量至少 30 万张/秒。并行表决选 H=8，每个波前额外等待一拍则无解。主机到设备的传输不在这项阵列吞吐指标内。

### 复现

在上文同一服务器项目中完成 build.sh 后执行下列命令。复用原故障分析的 results/pareto/{sites,summary,resources}.csv，生成的两个新表位于 results/cycles/tmr/。

    python3 verification/cycles/tmr.py
    python3 verification/cycles/joint.py

tmr.py 用 8 个并发进程重放并行调度，对每批 360 张核对正确数与按图片、类别顺序累积的 32 位分数校验值。fault 编号为 1 + ((行 × 10 + 列) × 16 + 位) × 2 + 固定值，0 表示无故障。额外等待下另核对第 7 行第 9 列全部 16 × 16 × 2 = 512 个带保护组合。校验值用于回归，不能作为形式化等价证明。joint.py 对每个调度和 H 运行无故障阵列与两条主机路径，核对周期总数。控制流与输出类别无关。在课程仓库内运行 python figures.py 可从归档表重建课件图。
