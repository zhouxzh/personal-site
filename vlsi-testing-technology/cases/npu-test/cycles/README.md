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
