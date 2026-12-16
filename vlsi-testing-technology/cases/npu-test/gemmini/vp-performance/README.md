# Gemmini 的 RV64GC 性能对照

主平台为 RISC-V VP++，使用 Accellera SystemC 3.0.2 的事件内核。CPU 是 VP++ 的 RV64 ISS，普通 RAM 可走 DMI，设备走 TLM-2.0，Gemmini 从独立端口发起 DMA。QBox 只用于可选的跨平台复核。未使用 RTL、商业仿真器或故障注入。测试不是 CPU 执行速度排名。

## 先核对已有记录

在 vp64 中运行 python3 performance.py --compare 即可离线校验 8 组 ELF 对应的两端串口日志和输出，重算 performance.csv。每个目录名为批量上限与调度编号，0 为串行，1 为双缓冲。每个 bin 含 OS 和 WS 各 360 × 16 个小端 int32。gold.csv 来自既有 Digits 参考输出，最后 6 列应为零。elf.sha256 记录所用 ELF 的指纹。每组两端用同一个 ELF，各模式间重新编译。

## 在 zhong3 上重跑

    cd ~/OpenNPU-VP/vp64
    bash build.sh
    bash run.sh
    bash run.sh --compare

前两条脚本只用 VP++。最后一条额外构建并运行 QBox，依赖 ../build/rv64/install。check.sh 先用 ldd 核对独立内核路径，再运行两种模式。各脚本会刷新 perf 下相应日志、固件与结果。若只跑主平台，旧 QBox 日志不能作为新一轮对照。比较时请用 run.sh --compare 重新生成双方记录。

源码目录保持相对位置。Ubuntu 24.04 需要 CMake、Ninja、g++、Boost 头文件、RV64 裸机 GCC 和 Python 3。交叉工具链可在 PATH 或 ../build/rv-tools/usr/bin。未打包的外部依赖如下。

- [RISC-V VP++](https://github.com/ics-jku/riscv-vp-plusplus/tree/89f0c8e2d34b060229514e9f36d441ced1f35774) 放在 vp64/tree，使用其 RV64、SoftFloat、SimpleBus、SimpleMemory、CLINT 和 ELFLoader。
- [Accellera SystemC](https://github.com/accellera-official/systemc/tree/febde7a3e007ce3030cf574a4cb6fcc13d0ed820) 放在 third_party/systemc。build.sh 独立编译安装到 vp64/systemc。
- 在 vp64/local 用 dpkg-deb -x 解包 libboost-program-options1.83-dev、libboost-iostreams1.83-dev 和 nlohmann-json3-dev。主程序按 Ubuntu x86_64 的目录链接静态 Boost 库。
- gemmini-tlm 保留 MMIO 寄存器、Gemmini 设备、输入和启动文件。其中 main.cc、CMakeLists.txt 和 riscv.lua 仅供 QBox 交叉验证使用。平台侧适配 streaming_width 与 SimpleMemory 返回状态。未验证 Virtualizer。

## 时间如何核对

每行 LT 依次记录 WS 标志、完成图片数、DMA、暂存器、阵列、累加器、实际标注总拍数、重叠拍数与预取配对次数。CPU 参数为 100 MHz，NPU 假设 200 MHz。串行总拍数等于四项服务拍数加每次内存行传输 2 拍。初始化 64 行，每图另传 6 行。双缓冲每批在前 3 块各预取一次。读完当前块暂存器后，按两分支中较晚完成的一方计时，不跨批重叠。performance.py 对每个检查点按批量和尾批长度独立重算。统计不含 CPU 指令、凑批、排队、串口或宿主机运行时间。整个模型未做硅片时序校准。
