# 权重驻留与输出驻留的同位故障对照

[课件第 120 页](https://zhouxianzhong.cn/courses/vlsi-testing-technology/presentation/case-npu-tmr#120) · [逐故障查询](https://zhouxianzhong.cn/courses/vlsi-testing-technology/presentation/case-npu-tmr#124) · [六组汇总](results/summary.csv) · [性能](results/performance.csv) · [逐位最差值](results/bits.csv) · [独立寄存器输出](results/nets.csv)

使用同一份 [Digits 向量摘要](results/model.sha256)，360 张图、64 个特征、10 个类别。输入 uint8，权重 int8，乘积与部分和是 16 位二补码，溢出回绕。无故障时 344 张分类正确，3,600 个分数的校验值为 1048214491。两边均为 8 × 10 两级流水阵列。A 与 P 分别为累加器和乘积寄存器从最高位开始的连续保护位数。

| 数据流 | A + P | 平均 / 最差准确率 | 单张 μs | 连续八张一组，万张/秒 | FF / COMB |
|---|---|---:|---:|---:|---:|
| WS | 0 + 0 | 83.731% / 3.06% | 2.413 | 41.43 | 4224 / 1626 |
| OS | 0 + 0 | 93.182% / 83.33% | 2.140 | 333.51 | 4324 / 4365 |
| WS | 8 + 9 | 95.568% / 95.00% | 2.610 | 38.31 | 6944 / 2986 |
| OS | 8 + 9 | 95.526% / 92.78% | 2.466 | 289.46 | 7044 / 5093 |
| WS | 10 + 11 | 95.558% / 95.28% | 2.989 | 33.46 | 7584 / 3306 |
| OS | 10 + 11 | 95.557% / 95.00% | 2.425 | 294.39 | 7684 / 5413 |

## 从数据映射到失效

[现有 WS](../pair) 每次装 8 行权重，每列一个类别。第 r 行处理 k % 8 = r 的像素，部分和向下传递。每张图八轮，每轮 20 拍装载与 18 拍计算，最后 1 拍读出。[新增 OS](os.sv) 中，像素向右，权重向下，第 r 行负责同批第 r 张图，部分和在本地反馈。每波送 4 + 4 + 2 字节权重，保留边缘空槽。第 k 项在第 k + r + c 波相遇。第一个有效乘积加偏置，避免上一批残留。输入峰值同为 32 位权重、64 位像素、16 位偏置或部分和，输出 160 位。B 张图需 10 + 3 × (64 + B − 1 + 9) + 2 + B 拍，最后 B 拍依次读出结果。

每个寄存器主副本在表决前注入一个固定故障，故障编号为 1 + 32 × (10r + c) + 2 × bit + sa，乘积另加 2560。每组 5120 种等权，固定相同图序，OS 故障注入只用 B=8。WS 暴露 360 张，每张经过故障点 8 次。OS 暴露 45 张，每张 64 次。无保护时按暴露样本计算的准确率分别为 83.73% 和 76.56%。改变批量或顺序会改变暴露情况。故障 3630 作用于第 3 行第 3 列 P 位 6。图号 19 的类别 3 由 1939 分升至 WS 的 2195 或 OS 的 5075，正确类别 9 保持 3272 分。

每组 sites.csv 的 exposed 表示有多少张图用到该位置，activated 表示至少一次有效写入与固定值不同的图数，score_changed、label_changed 分别与无故障分数、预测比较。lost 和 fixed 使用真实标签，正确数等于 344 − lost + fixed。conditional 使用暴露图片总正确数除以暴露次数。完整 OS RTL 和 WS 受影响列重放均按故障核对正确数与分数校验值。WS 复用 [0+0](../pair/results/replay-0-0.csv)、[8+9](../pair/results/replay-8-9.csv)，增加 [10+11](results/ws-10-11/faults.csv)，列间像素不受这两类故障影响。所有 WS 方案另跑整阵列无故障核对。逐图传播统计来自独立标量模型，OS 另与整阵列统计交叉核对。校验值相符不能替代形式化等价证明。

在单主副本模型下，被保护位恢复为正常输出，未保护位沿用无保护记录。OS 首次低于 342 张的是累加器位 6 与乘积位 5，故连续高位至少保护 10 + 11。本次只对三档做物理实现。未覆盖表决器、共享运算逻辑、权重存储、控制故障和多点故障。

## 性能边界

ECP5-85F CABGA756 速度等级 6，Yosys 与 nextpnr-ecp5，100 MHz 目标，种子 1、2、3。每组 s1.json 至 s3.json 保存时序和资源报告。使用无注入端口版本。表中采用各组三次同钟域布线后静态时序最低 Fmax，另存中位数和共同 90 MHz 结果。吞吐量为每批张数乘频率除以批周期数。WS 八张为逐张串行，OS 批内复用权重。批量优势同时受映射、调度、接口流量影响。驱动端负责错开数据，估算不含系统供数、排队与外存等待，未做整板实测。资源数不代表 ASIC 面积或功耗。

## 复核

在本目录执行 python analyze.py 与 python figures.py 即可用归档数据复核和更新课件资源。交互表以无保护记录和投票结果生成，六组均对照 sites.csv。

在 zhong3 的 OpenNPU-VP 根目录使用 [前序环境](../pair/README.md)，保留 build/cycles、build/pipeline、build/pnr、build/pair 的生成文件以及 results/pair 的两份 WS 记录。将本目录代码放入 verification/os 后执行以下命令。

    mkdir -p build/os
    bash verification/os/ws.sh
    bash verification/os/ws-extra.sh
    for pair in "0 0" "8 9" "10 11"; do
        bash verification/os/verify.sh $pair
        for arch in ws os; do bash verification/os/route.sh "$arch" $pair; done
    done
    python3 verification/os/net.py
    python3 verification/os/analyze.py
    python3 verification/os/trace.py

net.py 检查六份综合网表的寄存器输出互异，未验证副本间物理隔离。trace.py 复算图号 19 每八项的分数。标量模型、RTL 驱动和时序脚本均使用既有工程的相对路径。
