---
marp: true
theme: vlsi-testing
paginate: true
size: 16:9
header: '超大规模集成电路测试基础'
footer: '第 6 章 · 存储器测试、诊断与内建自修复'
---

<!-- _class: lead -->
<!-- _header: '' -->
<!-- _footer: '' -->

# 存储器测试、诊断与内建自修复

## 从 SPI NOR 到 raw NAND 与嵌入式 Flash

<div class="tag-row">
  <span class="tag">NOR / NAND</span>
  <span class="tag">Program / Erase Verify</span>
  <span class="tag">ECC / Bad Block</span>
  <span class="tag">Flash BIST / Repair</span>
</div>

<p class="small">3 × 45 分钟理论课堂 · [1] 第 8、9 章为历史基线 · 公开项目作为当前补充</p>

<span class="source">历史依据：[1] 第 8、9 章，印刷页 461–556；当前补充见第 90 页</span>

---

# 三个 Flash 测试问题

<div class="three-questions">
  <div><span class="number">01</span><h3>SPI NOR 固件写入</h3><p>擦除、编程和回读失败时，怎样区分命令状态、地址边界和介质失效？</p></div>
  <div><span class="number">02</span><h3>raw NAND 页读写</h3><p>数据可读但 ECC corrected 增长、OOB 或坏块标记异常时，怎样记录可判定结果？</p></div>
  <div><span class="number">03</span><h3>嵌入式 Flash 修复</h3><p>BIST 报告失败时，怎样把高压操作、验证窗口、备用资源和寿命指标连起来？</p></div>
</div>

<div class="callout">Flash 测试不能只重复 SRAM 的 March 操作：它必须同时处理非易失状态、擦除/编程粒度、busy 状态、ECC、坏块、扰动和保持时间。</div>

---

# 本章采用两层来源

<div class="grid-2">
  <div class="concept">
    <h3>[1] 历史基线</h3>
    <p>第 8、9 章提供 RAM 故障模型、March、诊断、冗余分析、BIRA/BISR 和成品率抽象。</p>
    <p>这些内容用于解释“测试—诊断—修复”的共同结构，不自动等同于 Flash 操作语义。</p>
  </div>
  <div class="concept">
    <h3>当前/公开补充</h3>
    <p>SPI NOR 命令生命周期、raw NAND 的 page/OOB/ECC/bad-block、公开模拟器和控制器案例。</p>
    <p>开源项目能证明软件或协议路径，不能单独证明某颗 Flash 的工艺可靠性。</p>
  </div>
</div>

<div class="formula"><span class="formula-label">共同分析顺序</span>物理对象 → 操作/状态 → 观测结果 → 诊断 → 修复或再验证</div>

---

<!-- _class: divider -->
<!-- _header: '' -->

# 第一节课 · 45 分钟

## SPI NOR：验证通过，究竟证明了什么？

<p>对象、命令、擦除/编程粒度、回读验证和公开协议案例。</p>

<span class="source">当前补充：[2]–[4]；历史基线：[1] 第 8、9 章</span>

---

# 两颗 MLC NAND 的真实读回实验

<div class="compare">
<figure style="margin:0;text-align:center">
<img src="assets/ch06/fukami-flash-bench.jpg" alt="Fukami 等使用的 NAND 测试板与 FPGA 平台" style="display:block;width:100%;height:320px;object-fit:contain">
<figcaption style="font-size:18px">来源：<a href="https://ghose.cs.illinois.edu/papers/17dfrwseu_flashforensics.pdf#page=6">Fukami 等，Digital Investigation 2017，图 6</a></figcaption>
</figure>
<div class="compare-panel">
<p>照片中的 FPGA 控制两款不同厂商的 2y-nm MLC NAND。研究人员分组改变编程／擦除次数（P/E）和写入后等待时间，再读回并统计纠错前的比特错误。</p>
<p>比较老化程度时固定等待时间。比较数据保持时固定 P/E 次数。下一页可用曲线分别读出两者的作用。</p>
</div>
</div>

---

# 读 NAND 实测曲线：平均错误率与 ECC 门槛

<div class="compare">
<figure style="margin:0;text-align:center">
<img src="assets/ch06/fukami-rber.png" alt="两颗 NAND 的原始比特错误率随编程擦除次数和数据保持时间变化" style="display:block;width:100%;height:320px;object-fit:contain">
<figcaption style="font-size:18px">来源：<a href="https://ghose.cs.illinois.edu/papers/17dfrwseu_flashforensics.pdf#page=7">Fukami 等，Digital Investigation 2017，图 7</a></figcaption>
</figure>
<div class="compare-panel">
<p>横轴是 P/E 次数，纵轴是纠错前的错误率，两轴均为对数刻度。横向看同一条线，纵向比较同一循环次数下的不同等待时间。</p>
<p>红虚线是论文采用的 ECC 能力参考。芯片 B 的平均值低于该线，表 1 仍记录了个别不可纠正页。判定还要看每个 ECC 数据块的错误分布。</p>
</div>
</div>

---

# 案例 1：固件回读不一致，先查什么？

<div class="storyboard">
  <div class="story-card">
    <span class="scene">SPI NOR 固件验证</span>
    <blockquote>“固件写入后大部分地址读回正确，少数区域出现 0xFF 或局部位差异。应先归因于命令状态、地址边界、保护位还是 Flash 阵列？”</blockquote>
    <p class="stakes">测试记录必须把命令、状态、地址、期望数据、实际数据和重试次数分开。</p>
  </div>
  <div class="scene-facts">
    <div class="scene-fact"><strong>已知</strong><span>器件支持 JEDEC ID、状态寄存器、页编程和扇区擦除。</span></div>
    <div class="scene-fact"><strong>未知</strong><span>错误发生在主机传输、保护状态、命令忙状态还是介质。</span></div>
    <div class="scene-fact"><strong>限制</strong><span>没有型号和数据手册时，不假定页大小、擦除值或错误位位置。</span></div>
  </div>
</div>

---

# Flash 类型决定测试单位

<table>
<tr><th>类型</th><th>常见操作单位</th><th>必须记录的状态</th><th>本章关注</th></tr>
<tr><td>SPI/并行 NOR</td><td>page program、sector/block erase</td><td>WEL、WIP、保护位、错误位</td><td>命令序列、边界、回读验证</td></tr>
<tr><td>raw NAND</td><td>page read/program、block erase</td><td>ECC、OOB、坏块标记、R/B</td><td>页/OOB、坏块、扰动</td></tr>
<tr><td>嵌入式 Flash</td><td>宏特定的高压编程/擦除</td><td>busy、verify、fail address</td><td>片内 BIST、修复、寿命</td></tr>
</table>

<div class="callout warning">SPI NOR 的 page program buffer 与 NAND 的 page（data+OOB）不是同一单位；raw NAND 也不等于 eMMC、UFS 或 SSD 的逻辑块。</div>

---

# Flash 单元不是 SRAM：先改变阈值，再读出状态

<div class="figure-explainer compact">
  <figure><img src="assets/ch06/flash-cell-states.svg" alt="Flash 擦除、编程和读取对应不同阈值状态"></figure>
  <div class="readout"><h3>图示说明</h3><ul><li>擦除和编程改变电荷与阈值窗口。</li><li>读取通过感测电流和参考窗口判断状态。</li><li>读回正确只说明当前条件下的响应。</li></ul><p>具体电荷机制、极性和多级状态必须按器件手册确认。</p></div>
</div>

<span class="source">[1] 的 RAM 单元模型只作对照；Flash 状态语义属于当前器件补充。</span>

---

# 一次 Flash 操作的四元组

<div class="formula"><span class="formula-label">操作定义</span>OP = (mode, address, data, time/status)</div>

<div class="grid-3">
  <div class="concept"><h3>mode</h3><p>read、program、erase、status、verify。</p></div>
  <div class="concept"><h3>address/data</h3><p>地址粒度和数据长度由 NOR/NAND/宏接口决定。</p></div>
  <div class="concept"><h3>time/status</h3><p>busy、完成、超时、错误位、重试和验证窗口。</p></div>
</div>

<div class="callout">只记录“发了写命令”不能证明编程完成；只记录“读回相同”也不能证明保持、耐久或物理根因。</div>

---

# 擦除和编程的粒度不同

<div class="figure-explainer compact">
  <figure><img src="assets/ch06/flash-command-lifecycle.svg" alt="SPI NOR 写使能、编程或擦除、忙状态、状态读取和验证生命周期"></figure>
  <div class="readout"><h3>图示说明</h3><ul><li>WREN 设置 WEL，后续操作才可能被接受。</li><li>PP/SE 启动后进入 WIP busy。</li><li>RDSR 和 read verify 共同构成通过判据。</li></ul><p>具体 opcode、状态位和超时按器件手册核对。</p></div>
</div>

---

# WEL、WIP 和错误位是协议证据

<table>
<tr><th>字段</th><th>含义</th><th>错误解释</th></tr>
<tr><td>WEL</td><td>Write Enable Latch</td><td>未置位时 program/erase 可能被拒绝</td></tr>
<tr><td>WIP</td><td>Write In Progress</td><td>仍忙时读取或下一命令可能不合法</td></tr>
<tr><td>E_ERR/P_ERR</td><td>擦除/编程错误位（若器件提供）</td><td>比单纯回读差异更接近控制器状态</td></tr>
<tr><td>保护位</td><td>块保护、锁定或安全状态</td><td>可能表现为“写失败”而非阵列故障</td></tr>
</table>

<span class="source">状态位名称和位置必须按具体 SPI NOR 数据手册核对。</span>

---

# JEDEC ID 和 SFDP 识别器件，但不等于测试通过

<div class="grid-2">
  <div class="concept"><h3>识别</h3><p>JEDEC ID、容量、擦除类型和 SFDP 参数帮助主机选择命令与边界。</p></div>
  <div class="concept"><h3>验证</h3><p>还要执行擦除、编程、状态轮询、回读和错误处理。</p></div>
</div>

<div class="callout warning">读到正确 ID 只能说明识别事务成功；它不能证明数据阵列、保护位、页边界或长期可靠性。</div>

---

# Page Program 的边界必须显式检查

<div class="grid-3">
  <div class="concept"><h3>页内范围</h3><p>一次 program 的数据不得无条件跨 page buffer；跨页行为依器件定义。</p></div>
  <div class="concept"><h3>写入极性</h3><p>典型 NOR 只能把 1 编程为 0；0→1 需要先擦除。</p></div>
  <div class="concept"><h3>验证记录</h3><p>记录起始地址、长度、页边界、状态和失败偏移。</p></div>
</div>

<div class="callout">不要把“写命令接受”当成“所有字节已写入”。必须等 WIP 清零并执行回读比较。</div>

---

# 擦除单位通常大于编程单位

<table>
<tr><th>动作</th><th>典型粒度</th><th>测试问题</th></tr>
<tr><td>page program</td><td>页内缓冲区</td><td>页边界、写入长度、0→1限制</td></tr>
<tr><td>sector erase</td><td>小擦除扇区</td><td>地址对齐、保护位、blank verify</td></tr>
<tr><td>block/chip erase</td><td>更大区域或整片</td><td>时间、功耗、误擦风险</td></tr>
</table>

<div class="callout warning">“擦除页”不是通用 Flash 术语；应写具体 erase sector/block，并给出器件型号或数据手册依据。</div>

---

# 数据背景要覆盖操作和地址风险

<div class="grid-3">
  <div class="concept"><h3>全 0 / 全 1</h3><p>检查固定值、擦除值和基本回读。</p></div>
  <div class="concept"><h3>地址编码</h3><p>把地址位映射到数据，暴露地址线、端序和页边界错误。</p></div>
  <div class="concept"><h3>伪随机/交错</h3><p>增加数据转换和局部模式，但不能自动证明物理覆盖。</p></div>
</div>

<div class="callout">数据背景是激励选择，不是 Flash 介质故障模型本身；测试记录应绑定背景、地址和验证方式。</div>

---

# Program Verify：逐字节/逐位比较并保留失败位置

<div class="formula"><span class="formula-label">比较定义</span>m<sub>i</sub> = 1[d<sub>i</sub> ≠ r<sub>i</sub>]；FAIL = ∨<sub>i</sub>m<sub>i</sub></div>

<div class="grid-3">
  <div class="metric"><strong>expected</strong><p>待写入或待验证数据。</p></div>
  <div class="metric"><strong>readback</strong><p>WIP 清零后的实际读回数据。</p></div>
  <div class="metric"><strong>diagnosis</strong><p>失败地址、字节偏移、位掩码和状态位。</p></div>
</div>

<div class="callout">CRC/hash 可以压缩比较，但不能替代失败位置记录，也不能把碰撞概率写成物理覆盖率。</div>

---

# Erase Verify：blank check 只是当前窗口的检查

<div class="compare">
  <div class="compare-panel"><h3>可检查</h3><p>目标区域是否读回擦除状态，是否有保护拒绝或错误位。</p></div>
  <div class="compare-panel highlight"><h3>不能推出</h3><p>没有推出长期保持、耐久次数、邻近扰动或所有高压失效机理。</p></div>
</div>

<div class="callout warning">擦除验证、编程验证和读取错误必须分开记录；一次 blank check 不能代替可靠性试验。</div>

---

# 地址、数据和协议错误会伪装成介质错误

<table>
<tr><th>现象</th><th>优先检查</th></tr>
<tr><td>跨页后数据错位</td><td>page boundary、CS、地址长度、端序</td></tr>
<tr><td>全区域仍为 0xFF</td><td>WEL/WIP、保护位、命令 opcode、片选时序</td></tr>
<tr><td>固定 bit 反复错误</td><td>数据线、lane 配置、供电和介质状态</td></tr>
<tr><td>读回偶发错误</td><td>时钟模式、dummy cycles、温度、电压和重试</td></tr>
</table>

---

# SPI NOR 失败分类

<div class="flow">
  <div class="flow-step">传输/CRC</div>
  <div class="flow-step">命令/保护</div>
  <div class="flow-step">busy/timeout</div>
  <div class="flow-step">program/erase fail</div>
  <div class="flow-step">verify mismatch</div>
  <div class="flow-step">可靠性待测</div>
</div>

<p>分类的目的不是立即给出物理根因，而是决定下一项可区分的检查。</p>

---

# 手算 1：SPI NOR 的页数、擦除数和时间

<div class="worked-box">
  <div class="worked-step"><b>1</b><p>教学假设：B=1 MiB，page program P=256 B，sector erase E=4 KiB。</p></div>
  <div class="worked-step"><b>2</b><p>N<sub>P</sub>=ceil(B/P)=4096 页；N<sub>E</sub>=ceil(B/E)=256 扇区。</p></div>
  <div class="worked-step"><b>3</b><p>假设每次擦除45 ms、每次编程0.7 ms，忽略总线传输和并行。</p></div>
  <div class="worked-step"><b>4</b><p>T≈256×45 ms+4096×0.7 ms≈11.02 s，再加状态轮询和验证读。</p></div>
</div>

<div class="callout warning">这是序列估算，不是器件性能承诺；挂起/恢复、并行 die、传输带宽和轮询策略会改变实际时间。</div>

---

# OpenFlash：公开的 SPI NOR 命令级案例

<div class="figure-explainer compact"><figure><img src="assets/ch06/flash-open-source-cases.svg" alt="OpenFlash、NORbert、Linux nandsim 和 Cosmos OpenSSD 的开源 Flash 案例层次"></figure><div class="readout"><h3>可观察内容</h3><ul><li>OpenFlash README 描述 identify、read、erase、program、verify 路径。</li><li>其公开状态明确区分可用路径和未构建的微控制器固件。</li><li>它适合讲命令生命周期和回读验证。</li></ul><p>不能把仓库状态写成生产测试器或 Flash 寿命结果。</p></div></div>

<span class="source">公开补充：[2] OpenFlash，MIT License；访问地址见第90页。</span>

---

# NORbert：用 FPGA 模拟 SPI NOR 协议状态

<div class="grid-2"><div class="concept"><h3>可演示</h3><p>JEDEC ID、SFDP、page program、sector/block/chip erase、status 和多线读取。</p></div><div class="concept"><h3>边界</h3><p>FPGA+SDRAM 仿真不是实际 NOR 阵列；协议通过不能证明硅片耐久、保持或工艺缺陷。</p></div></div>

<div class="callout">NORbert 适合测试“主机如何处理 busy、状态和错误路径”，不适合替代器件级可靠性试验。</div>

<span class="source">公开补充：[3] NORbert，FPGA SPI NOR emulator；访问地址见第90页。</span>

---

# 两个 SPI NOR 开源案例能证明什么？

<table>
<tr><th>项目</th><th>能证明</th><th>不能证明</th></tr>
<tr><td>OpenFlash</td><td>命令识别、擦除、编程、回读验证的软件/主机路径</td><td>所有硬件后端、介质物理覆盖、寿命</td></tr>
<tr><td>NORbert</td><td>协议状态、命令边界、仿真器错误注入思路</td><td>真实 NOR 单元、温度、电压和耐久</td></tr>
</table>

<div class="callout warning">公开仓库的 README、仿真通过和设备回读都属于有限层级证据，不能越级写成产品签核结论。</div>

---

# SPI NOR 诊断矩阵

<table>
<tr><th>症状</th><th>候选</th><th>下一项检查</th></tr>
<tr><td>WIP 长时间不清零</td><td>命令、保护、供电、介质</td><td>RDSR、错误位、复位和超时记录</td></tr>
<tr><td>全区仍为擦除值</td><td>WEL、保护、地址、命令</td><td>状态寄存器和最小页编程复测</td></tr>
<tr><td>固定偏移失配</td><td>页边界、端序、lane</td><td>边界前后小块回读对照</td></tr>
<tr><td>局部位差异</td><td>传输、介质、时序</td><td>原始数据、温度、电压、重复读</td></tr>
</table>

---

# 擦写耐久、保持和扰动不是同一测试

<div class="grid-3"><div class="concept"><h3>Endurance</h3><p>按物理 sector/block 统计 P/E cycles，观察错误增长或失败。</p></div><div class="concept"><h3>Retention</h3><p>在规定温度和时间后读取状态，检查阈值漂移或数据错误。</p></div><div class="concept"><h3>Disturb</h3><p>重复读或编程邻近对象，观察受害对象变化。</p></div></div>

<div class="callout warning">一次 program/erase/read-back 通过不能推出 retention 或 endurance 通过。</div>

---

# 第一节小结

<ul class="takeaways"><li>SPI NOR 的 page program 和 sector/block erase 是不同粒度。</li><li>WEL、WIP、保护位、错误位和验证读共同构成操作记录。</li><li>回读失配先分协议、地址、保护和介质候选。</li><li>OpenFlash/NORbert 可用于命令和协议层验证，不替代芯片可靠性测试。</li></ul>

---

# 课堂练习 1：写一份 SPI NOR 测试记录

<div class="exit-card"><h2>给定 1 MiB 镜像和符号化器件参数</h2><ol><li>计算 page program 和 sector erase 次数。</li><li>写出 WREN→PP/SE→WIP→RDSR→verify 序列。</li><li>分别记录命令拒绝、超时、回读失配和错误位。</li><li>说明哪一项仍不能证明 retention/endurance。</li></ol></div>

---

<!-- _class: divider -->
<!-- _header: '' -->

# 第二节课 · 45 分钟

## raw NAND：ECC 纠正了，是否就算通过？

<p>页/OOB、坏块、ECC、扰动和公开软件/控制器案例。</p>

---

# 案例 2：数据可读，但 ECC corrected 一直上升

<div class="storyboard"><div class="story-card"><span class="scene">raw NAND 介质检查</span><blockquote>“页数据还能读出，但 ECC corrected 计数增加，某些 OOB 字节与坏块标记异常。应把它当作软件问题、坏块还是介质退化？”</blockquote><p class="stakes">必须同时记录 data、OOB、ECC 状态、坏块表和访问历史。</p></div><div class="scene-facts"><div class="scene-fact"><strong>已知</strong><span>页大小、OOB 大小、ECC 步长、块结构和控制器日志。</span></div><div class="scene-fact"><strong>未知</strong><span>错误是否可纠正、标记是否被覆盖、是否来自读扰动或耐久退化。</span></div><div class="scene-fact"><strong>限制</strong><span>raw NAND、managed NAND、eMMC/UFS 的可见层级不同。</span></div></div></div>

---

# NAND 的几何单位

<div class="figure-explainer compact"><figure><img src="assets/ch06/nand-page-oob.svg" alt="NAND block、page、data、OOB 和坏块标记关系"></figure><div class="readout"><h3>图示说明</h3><ul><li>page 是读写常见单位。</li><li>data 旁有 OOB/spare。</li><li>block 是擦除常见单位。</li></ul><p>ECC、坏块标记和元数据位置依器件/控制器定义。</p></div></div>

---

# NAND 一次事务包含页地址和内部忙状态

<div class="flow"><div class="flow-step">READ PAGE</div><div class="flow-step">tR 内部读取</div><div class="flow-step">输出 data/OOB</div><div class="flow-step">PROGRAM PAGE</div><div class="flow-step">R/B busy</div><div class="flow-step">ERASE BLOCK</div></div>

<div class="callout">NAND 的命令序列、R/B、页地址、列地址和 OOB 访问必须与控制器日志一起解释。</div>

---

# Page Program 与 Block Erase 的约束

<table><tr><th>约束</th><th>典型含义</th><th>测试记录</th></tr><tr><td>program 极性</td><td>常见模型为 1→0</td><td>是否先擦除，页是否重复编程</td></tr><tr><td>页顺序</td><td>同块页编程顺序可能受限</td><td>page index、命令状态、失败页</td></tr><tr><td>erase 粒度</td><td>block 级</td><td>block address、R/B、blank verify</td></tr></table>

<div class="callout warning">具体 page program 次数、顺序和状态位不能从 SRAM 或另一颗 NAND 推断，必须查器件数据手册。</div>

---

# OOB 不是“多出来的用户空间”

<div class="grid-3"><div class="concept"><h3>ECC 字节</h3><p>保存校验信息，可能由控制器重排或隐藏。</p></div><div class="concept"><h3>坏块标记</h3><p>区分 factory bad block 和 grown bad block，不能被普通擦写覆盖。</p></div><div class="concept"><h3>元数据</h3><p>FTL、页状态或应用标志的位置依系统定义。</p></div></div>

---

# raw NAND 与 managed NAND 不是同一层

<table><tr><th>层</th><th>可见对象</th><th>典型测试</th></tr><tr><td>raw NAND</td><td>page、OOB、ECC、坏块、R/B</td><td>介质接口与控制器策略</td></tr><tr><td>eMMC/UFS</td><td>逻辑块、协议、内部管理</td><td>协议和设备级数据一致性</td></tr><tr><td>SSD</td><td>主机 LBA、FTL、NAND 后端</td><td>系统策略与寿命指标</td></tr></table>

<div class="callout">不能把读到一个逻辑块正确写成“raw NAND 页和 OOB 都已通过”。</div>

---

# ECC 链路改变“通过”的含义

<div class="figure-explainer compact"><figure><img src="assets/ch06/flash-ecc-bbt.svg" alt="NAND 页读、ECC、策略和坏块表路径"></figure><div class="readout"><h3>图示说明</h3><ul><li>原始错误可能被 ECC 纠正。</li><li>corrected、uncorrectable 和 syndrome 是不同状态。</li><li>策略可能重试、迁移、标坏块或继续使用。</li></ul><p>corrected 不等于 raw 位完全无错误。</p></div></div>

---

# ECC margin 的条件性计算

<div class="formula"><span class="formula-label">条件性 margin</span>M = t − e</div>

<div class="worked-box"><div class="worked-step"><b>1</b><p>假设某 ECC 每个 codeword 最多纠正 t=8 位。</p></div><div class="worked-step"><b>2</b><p>某次页读报告 e=3 个可纠正位。</p></div><div class="worked-step"><b>3</b><p>M=5，只表示这次观测到的纠错余量。</p></div><div class="worked-step"><b>4</b><p>若 e&gt;t 并由控制器报告 uncorrectable，才记为该次不可纠正。</p></div></div>

<div class="callout warning">t、e、ECC 步长、控制器计数和判定阈值必须有来源；不能从一次 corrected 读推断寿命。</div>

---

# Data、OOB、ECC 和坏块表的记录表

<table><tr><th>字段</th><th>例</th><th>不能省略</th></tr><tr><td>data</td><td>页数据 CRC/compare</td><td>期望/实际、页号</td></tr><tr><td>OOB</td><td>ECC、标记、元数据</td><td>布局和控制器是否重排</td></tr><tr><td>ECC</td><td>corrected/failed、bit count</td><td>统计分母和 ECC 配置</td></tr><tr><td>BBT</td><td>factory/grown</td><td>原始标记、跳过策略、映射版本</td></tr></table>

---

# Factory bad block 与 grown bad block

<div class="compare"><div class="compare-panel"><h3>Factory</h3><p>出厂时已标记；测试不得擦除或覆盖标记位置。</p></div><div class="compare-panel highlight"><h3>Grown</h3><p>运行中因不可纠正错误、耐久或其他策略加入坏块表。</p></div></div>

<div class="callout">坏块表是管理数据，不等于物理故障定位；必须保留原始标记和发现原因。</div>

---

# Read disturb：攻击页与受害页必须分开

<div class="figure-explainer compact"><figure><img src="assets/ch06/nand-disturb.svg" alt="NAND endurance、retention、read disturb 和 program disturb 风险"></figure><div class="readout"><h3>图示说明</h3><ul><li>重复读 aggressor 页。</li><li>观察同块或邻近 victim 页。</li><li>比较前后 raw bit error、ECC count 和数据。</li></ul><p>扰动测试必须给出操作次数和温度/电压。</p></div></div>

---

# Program disturb 与 Pass disturb

<div class="grid-2"><div class="concept"><h3>Program disturb</h3><p>编程攻击页时，未选中页或邻近字线可能因电压耦合受影响。</p></div><div class="concept"><h3>Pass disturb</h3><p>通过电压和未选中单元的累积应力可能改变阈值窗口。</p></div></div>

<div class="callout warning">这些是介质和高压结构的应力机制，不能直接套用 SRAM 的耦合故障记号。</div>

---

# Disturb 测试矩阵

<table><tr><th>维度</th><th>必须固定</th></tr><tr><td>aggressor</td><td>页、块、读/编程命令、次数</td></tr><tr><td>victim</td><td>同页、同块、邻页、邻块</td></tr><tr><td>状态</td><td>前后 data/OOB/ECC/BBT</td></tr><tr><td>环境</td><td>温度、电压、读取策略、重试策略</td></tr></table>

---

# NAND 可靠性指标

<div class="formula"><span class="formula-label">错误率</span>RBER = raw error bits / observed data bits</div>
<div class="formula"><span class="formula-label">不可纠正页率</span>UER = uncorrectable pages / tested pages</div>

<div class="callout">corrected-page ratio 只有在控制器暴露真实 corrected count、统计分母固定时才有意义。</div>

---

# 手算 2：NAND data+OOB 传输量

<div class="worked-box"><div class="worked-step"><b>1</b><p>教学假设：1024 个 block，每 block 64 页，每页 data=2048 B，OOB=64 B。</p></div><div class="worked-step"><b>2</b><p>总页数=1024×64=65,536 页。</p></div><div class="worked-step"><b>3</b><p>data-only=65,536×2048≈128 MiB；data+OOB=65,536×2112≈132 MiB。</p></div><div class="worked-step"><b>4</b><p>差额约4 MiB，不属于用户 data 容量，但影响原始读取和 ECC/OOB 流量。</p></div></div>

<div class="callout warning">这是几何算例，不是某颗 NAND 的容量规格。</div>

---

# Linux nandsim：raw NAND 软件层案例

<div class="figure-explainer compact"><figure><img src="assets/ch06/flash-open-source-cases.svg" alt="OpenFlash、NORbert、Linux nandsim 和 Cosmos OpenSSD 的开源 Flash 案例层次"></figure><div class="readout"><h3>可演示内容</h3><ul><li>nandsim 模拟几何、命令、延迟和 MTD 访问。</li><li>可承托 MTD/UBI/UBIFS 软件路径测试。</li><li>可讨论 bit flip、ECC 和错误注入的接口层。</li></ul><p>它不是真实 NAND cell、工艺保持或扰动试验。</p></div></div>

<span class="source">公开补充：[4] Linux nandsim，源码地址见第90页。</span>

---

# nandsim 的证据边界

<table><tr><th>可证明</th><th>不可证明</th></tr><tr><td>软件如何处理 page/OOB/ECC/错误状态</td><td>真实 cell 阈值、retention、disturb、工艺坏块分布</td></tr><tr><td>MTD/UBI/UBIFS 的接口行为</td><td>某颗 NAND 的 P/E 寿命和高压可靠性</td></tr></table>

---

# Xilinx/AMD nandpsu：控制器功能路径案例

<div class="grid-2"><div class="concept"><h3>示例覆盖</h3><p>初始化控制器、erase、write、read-back compare，采用 polled 路径。</p></div><div class="concept"><h3>缺少什么</h3><p>ECC 强度、OOB 布局、坏块管理、disturb 和 endurance 不能由该例程自动证明。</p></div></div>

<div class="callout">仓库例程适合讲“驱动路径如何建立”，不应称为 NAND cell tester。</div>

<span class="source">公开补充：[5] AMD/Xilinx nandpsu 官方 API 例程，地址见第90页。</span>

---

# Cosmos OpenSSD：从 NAND 控制器到 FTL

<div class="grid-3"><div class="concept"><h3>host</h3><p>主机 LBA、协议和队列。</p></div><div class="concept"><h3>controller/FTL</h3><p>映射、磨损均衡、坏块、ECC 和调度。</p></div><div class="concept"><h3>media</h3><p>NAND page/block、OOB、R/B 和物理状态。</p></div></div>

<div class="callout warning">OpenSSD 平台可用于控制器、FTL、固件和 RTL 讨论，但平台日志不能自动证明任一 NAND die 的物理可靠性。</div>

---

# 第二节小结

<ul class="takeaways"><li>NAND 测试必须区分 page、OOB、block、ECC、坏块和逻辑映射。</li><li>corrected、uncorrectable 和 raw data mismatch 是不同判定。</li><li>read disturb、program disturb、pass disturb、retention 和 endurance 是不同应力。</li><li>nandsim、nandpsu、Cosmos OpenSSD 分别处在模拟器、控制器和系统平台层。</li></ul>

---

# 课堂练习 2：写一张 raw NAND 测试记录表

<div class="exit-card"><h2>给定一页 data、OOB、ECC 状态和坏块表变化</h2><ol><li>判断这次是 corrected、uncorrectable、标记异常还是协议错误。</li><li>计算 data-only 和 data+OOB 传输量。</li><li>为 read disturb 设计 aggressor/victim 测试矩阵。</li><li>说明 nandsim 或 nandpsu 能验证哪一层，不能验证哪一层。</li></ol></div>

---

<!-- _class: divider -->
<!-- _header: '' -->

# 第三节课 · 45 分钟

## 嵌入式 Flash：如何把高压、验证、修复和寿命放入 BIST？

<p>嵌入式 Flash 宏、片内 BIST、修复映射、耐久和保持。</p>

---

# 案例 3：eFlash BIST 报告 FAIL，能否直接修复？

<div class="storyboard"><div class="story-card"><span class="scene">嵌入式 Flash BIST</span><blockquote>“BIST 在某个地址报告编程验证失败。故障可能来自单元、sense path、charge pump、测试时序、修复资源或耐久退化。”</blockquote><p class="stakes">必须把高压操作、busy/timeout、verify、失败地址、修复映射和重测分开记录。</p></div><div class="scene-facts"><div class="scene-fact"><strong>已知</strong><span>宏接口、地址范围、状态机、备用行/sector 和测试温度条件。</span></div><div class="scene-fact"><strong>未知</strong><span>失败是阵列、外围高压、比较器、控制器还是寿命退化。</span></div><div class="scene-fact"><strong>限制</strong><span>eFlash 的 BIST、margin read、repair fuse 和高压参数通常是宏/厂商特定。</span></div></div></div>

---

# [1] 的 SRAM 基线与 Flash 的差异

<table><tr><th>[1] 历史基线</th><th>Flash 新增条件</th></tr><tr><td>cell、decoder、read/write、March、诊断、BIRA/BISR</td><td>erase/program 高压、busy、verify、状态窗口、P/E 寿命</td></tr><tr><td>读写操作可直接组合</td><td>擦除和编程会改变介质状态，不能任意回退</td></tr><tr><td>行列备用资源</td><td>宏特定 spare row/sector、repair map 或 fuse/OTP</td></tr></table>

<div class="callout">[1] 的 March 和 BISR 仍可作为抽象基线，但不能把 March C- 当成所有 Flash 的通用测试算法。</div>

---

# eFlash 的物理路径不止阵列

<div class="figure-explainer compact"><figure><img src="assets/ch06/eflash-bist.svg" alt="嵌入式 Flash BIST 控制器、高压/时序、eFlash 阵列和修复映射"></figure><div class="readout"><h3>图示说明</h3><ul><li>控制器生成命令、地址和验证条件。</li><li>高压/时序模块产生 program/erase 脉冲。</li><li>阵列、sense amp、修复资源和状态寄存器共同决定结果。</li></ul><p>普通 SRAM MBIST 控制器不能直接接到 Flash 高压阵列。</p></div></div>

---

# Flash BIST 的扩展操作四元组

<div class="formula"><span class="formula-label">Flash BIST 操作</span>OP = (mode, address, data, HV/time/status)</div>

<div class="grid-3"><div class="concept"><h3>mode</h3><p>erase、program、verify、margin read、read。</p></div><div class="concept"><h3>HV/time</h3><p>高压路径、脉冲、等待、稳定时间和超时。</p></div><div class="concept"><h3>status</h3><p>busy、pass/fail、失败地址、错误位和修复状态。</p></div></div>

---

# eFlash BIST 状态机

<div class="flow"><div class="flow-step">init / reset</div><div class="flow-step">erase</div><div class="flow-step">erase verify</div><div class="flow-step">program pattern</div><div class="flow-step">program verify</div><div class="flow-step">log / repair</div><div class="flow-step">retest</div></div>

<div class="callout warning">每个状态都要定义完成、失败、超时、复位和掉电路径；不能只画一条 pass/fail 箭头。</div>

---

# Program Verify 与 Erase Verify

<div class="compare"><div class="compare-panel"><h3>Program verify</h3><p>在编程完成后读取目标状态，记录失败地址、期望状态、实际状态和错误位。</p></div><div class="compare-panel highlight"><h3>Erase verify</h3><p>擦除后执行 blank/状态窗口检查；具体擦除值、参考窗口和错误位按宏规格。</p></div></div>

<div class="callout">读回正确不能替代高压脉冲、busy 完成、温度条件和后续保持/耐久。</div>

---

# Margin Read 是宏特定的扩展

<div class="grid-2"><div class="concept"><h3>可能用途</h3><p>改变参考或感测窗口，观察弱编程/弱擦除单元的裕量。</p></div><div class="concept"><h3>必须核验</h3><p>接口是否公开、阈值如何定义、是否可重复、是否会影响介质状态。</p></div></div>

<div class="callout warning">没有宏规格或厂商资料时，不能编造 margin read 电压、阈值或通过条件。</div>

---

# 数据背景和地址顺序仍然重要，但含义已改变

<div class="grid-3"><div class="concept"><h3>全状态</h3><p>检查擦除值、编程值和回读窗口。</p></div><div class="concept"><h3>地址相关</h3><p>暴露译码、字线/位线和 sector/page 边界。</p></div><div class="concept"><h3>历史相关</h3><p>把 P/E 次数、前一状态、等待时间和温度纳入条件。</p></div></div>

---

# 失败记录字段

<table><tr><th>字段</th><th>示例</th></tr><tr><td>位置</td><td>宏、row/sector、地址、bit</td></tr><tr><td>操作</td><td>erase/program/verify/margin</td></tr><tr><td>状态</td><td>busy、timeout、pass/fail、错误位</td></tr><tr><td>条件</td><td>温度、电压、脉冲、等待、P/E cycle</td></tr><tr><td>后续</td><td>重试、修复、重映射、重测、拒绝</td></tr></table>

---

# ECC 和 BIST 比较的对象必须先写清

<div class="grid-3"><div class="concept"><h3>raw</h3><p>原始感测或未纠正数据，可能不可由系统直接访问。</p></div><div class="concept"><h3>corrected</h3><p>ECC 修正后的数据，仍需记录 corrected count/syndrome。</p></div><div class="concept"><h3>uncorrectable</h3><p>超出 ECC 能力或控制器判定失败的状态。</p></div></div>

<div class="callout">比较器比较 raw、corrected、syndrome 还是 uncorrectable，必须写进 BIST 规格。</div>

---

# Flash 修复资源的粒度取决于宏

<table><tr><th>资源</th><th>可能作用</th><th>限制</th></tr><tr><td>spare row</td><td>替换一组行</td><td>大粒度、容量/地址映射变化</td></tr><tr><td>spare sector/block</td><td>屏蔽或替换坏区域</td><td>管理和重映射复杂</td></tr><tr><td>fuse/OTP map</td><td>保存永久修复映射</td><td>一次性、验证和安全边界</td></tr></table>

---

# BIRA/BISR 如何迁移到 Flash

<div class="flow"><div class="flow-step">BIST 发现失败</div><div class="flow-step">记录地址/状态</div><div class="flow-step">BIRA 分配资源</div><div class="flow-step">BISR 保存/启用映射</div><div class="flow-step">修复后重测</div></div>

<div class="callout warning">BIRA 分配成功不是最终通过；正常模式地址重映射、备用资源和修复后完整流程都要验证。</div>

---

# Flash 故障分配可以表示为二部图

<div class="grid-2"><div class="concept"><h3>左侧</h3><p>失败实例：row、sector、page、bit 或宏区域。</p></div><div class="concept"><h3>右侧</h3><p>备用资源：row、sector、repair entry 或屏蔽位。</p></div></div>

<div class="formula">存在边 = 该备用资源能覆盖该失败实例；求覆盖全部失败的资源匹配</div>

---

# 手算 3：备用资源是否足够？

<div class="worked-box"><div class="worked-step"><b>1</b><p>故障实例：F1/F2 同一 row，F3 独立 sector，F4 与 F3 共享 sector。</p></div><div class="worked-step"><b>2</b><p>资源：2 个 spare row、1 个 spare sector。</p></div><div class="worked-step"><b>3</b><p>分配 row→F1/F2，sector→F3/F4，得到一组可行覆盖。</p></div><div class="worked-step"><b>4</b><p>如果 F3/F4 不能共享 sector，资源就不足；坏点数量本身不能决定答案。</p></div></div>

---

# 映射与再验证

<div class="grid-3"><div class="concept"><h3>地址访问</h3><p>访问原故障地址是否真正命中备用资源？</p></div><div class="concept"><h3>资源测试</h3><p>备用 row/sector、映射寄存器和控制逻辑自身是否可用？</p></div><div class="concept"><h3>完整重测</h3><p>program/erase/verify、ECC/状态和容量约束是否仍满足？</p></div></div>

---

# 修复率不等于最终良率

<div class="formula"><span class="formula-label">历史基线定义</span>RR = 成功修复的坏存储块数 / 全部坏存储块数</div>

<div class="callout warning">RR 是修复能力指标，不等于 Flash 寿命、最终产品良率或系统可靠性。</div>

---

# [1] 成品率公式只作历史抽象基线

<div class="formula">Y<sub>m</sub>=exp(−A<sub>m</sub>D<sub>m</sub>)</div><div class="formula">Y′<sub>m</sub>=Y<sub>m</sub>+(1−Y<sub>m</sub>)RR</div><div class="formula">Y<sub>mbisr</sub>=[Y<sub>m</sub>+(1−Y<sub>m</sub>)RR]Y<sub>bisr</sub></div>

<p>这些公式依赖 Poisson 缺陷、独立模块和简化面积假设；不能由一次 Flash 试验反推。</p>

---

# Endurance：按物理 block/sector 记录 P/E cycles

<table><tr><th>记录项</th><th>必须说明</th></tr><tr><td>粒度</td><td>哪个 physical block/sector</td></tr><tr><td>pattern</td><td>数据背景、顺序、verify</td></tr><tr><td>环境</td><td>温度、电压、频率、等待</td></tr><tr><td>失败判据</td><td>ECC、读回、timeout、margin、不可纠正</td></tr></table>

<div class="callout">不要写“整颗芯片写了 N 次”而不说明物理擦除单位和循环策略。</div>

---

# Endurance 循环

<div class="flow"><div class="flow-step">erase</div><div class="flow-step">erase verify</div><div class="flow-step">program pattern</div><div class="flow-step">program verify</div><div class="flow-step">read/ECC</div><div class="flow-step">记录 cycle 与错误</div></div>

---

# Retention、Endurance 与 Disturb 分开测试

<div class="grid-3"><div class="concept"><h3>Endurance</h3><p>P/E 循环增加后，错误和失败如何增长？</p></div><div class="concept"><h3>Retention</h3><p>停止操作后，在规定温度/时间读取是否保持？</p></div><div class="concept"><h3>Disturb</h3><p>读或编程邻近对象后，受害对象是否改变？</p></div></div>

---

# 可靠性统计

<div class="formula">F(n)=failed population / tested population；S(n)=1−F(n)</div>
<div class="formula">可选 Weibull：F(n)=1−exp[−(n/η)<sup>β</sup>]</div>

<div class="callout warning">Weibull 参数需要足够样本、固定失效判据和删失处理；不能凭一个失败样本声称寿命参数。</div>

---

# 手算 4：周期失败比例与删失

<div class="worked-box"><div class="worked-step"><b>1</b><p>测试 100 个 physical blocks，到 10k cycles 有 2 个失败，F(10k)=2/100=2%。</p></div><div class="worked-step"><b>2</b><p>其余 98 个仍通过，是右删失样本，不是“已经证明寿命超过10k”。</p></div><div class="worked-step"><b>3</b><p>若判据改为 uncorrectable page，F(n) 会与 raw bit error 判据不同。</p></div><div class="worked-step"><b>4</b><p>报告必须同时给样本量、温度、pattern 和失败定义。</p></div></div>

---

# Flash BIST 的硬件成本

<div class="grid-3"><div class="metric"><strong>HV</strong><p>charge pump、开关、隔离和脉冲控制。</p></div><div class="metric"><strong>诊断</strong><p>失败地址、状态、ECC/syndrome 和日志存储。</p></div><div class="metric"><strong>安全</strong><p>busy、timeout、掉电、复位和测试模式锁定。</p></div></div>

<div class="callout">共享控制器可以省面积，但接口适配、序列时间、诊断带宽和高压安全边界会增加。</div>

---

# Vendor-specific 边界

<div class="grid-2"><div class="concept"><h3>必须查规格</h3><p>margin read、repair fuse、编程脉冲、错误位、地址映射和启动时序。</p></div><div class="concept"><h3>资料不足时</h3><p>写“待核验”，不编造电压、阈值、寄存器或修复算法。</p></div></div>

---

# 公开项目如何落位？

<div class="figure-explainer compact"><figure><img src="assets/ch06/flash-open-source-cases.svg" alt="四个公开 Flash 项目处在协议、模拟器、控制器和 FTL 层"></figure><div class="readout"><h3>证据层级</h3><ul><li>OpenFlash/NORbert：SPI NOR 协议和主机路径。</li><li>nandsim/nandpsu：raw NAND 软件/控制器层。</li><li>Cosmos OpenSSD：NAND 控制器、FTL 和平台层。</li></ul><p>没有一个项目可直接证明厂商 eFlash BIST、物理耐久或量产良率。</p></div></div>

---

# 常见误解

<div class="misconception"><strong>“March C- 是 Flash 通用算法。”</strong> Flash 需要擦除/编程/验证和寿命条件。</div><div class="misconception"><strong>“BIST PASS 就没有缺陷。”</strong> 只能在指定模型、条件和观察层级下通过。</div><div class="misconception"><strong>“ECC corrected 就没有错误。”</strong> corrected 说明发生过可纠正错误。</div><div class="misconception"><strong>“修复成功就是最终良率。”</strong> 还要检查映射、重测、BISR 自身和产品约束。</div>

---

# 课堂练习 3：写一份 eFlash 纸面测试规格

<div class="exit-card"><h2>不填写未核验的宏参数</h2><ol><li>画出 erase/program/verify 状态机。</li><li>列出失败地址、状态、温度、脉冲和重试字段。</li><li>给出 spare row/sector 的匹配分配。</li><li>分别写 P/E、retention 和 disturb 的判据。</li><li>把“已知、假设、待核验”分栏。</li></ol></div>

---

# 补充例题：SPI NOR 失败记录如何分层

<table><tr><th>记录</th><th>现象</th><th>优先解释</th></tr><tr><td>WEL=0</td><td>program/erase 未改变数据</td><td>写使能、保护或命令路径</td></tr><tr><td>WIP 超时</td><td>忙状态长期不清零</td><td>供电、高压、介质或控制器超时</td></tr><tr><td>WIP=0 但回读失配</td><td>部分字节/位错误</td><td>地址边界、传输、介质或 verify 条件</td></tr><tr><td>多次读值变化</td><td>同一地址不稳定</td><td>时序、供电、温度或介质可靠性</td></tr></table>

<div class="callout">状态寄存器把“命令没有被接受”和“介质已经接受但结果不对”分开，是 Flash 诊断的第一层。</div>

---

# 补充例题：SPI NOR 的页边界测试

<div class="worked-box"><div class="worked-step"><b>1</b><p>选取页末地址 P−2、P−1、P、P+1 四个位置。</p></div><div class="worked-step"><b>2</b><p>分别做单页 program、跨边界 program 和分两页 program。</p></div><div class="worked-step"><b>3</b><p>比较期望数据、实际数据、状态寄存器和地址偏移。</p></div><div class="worked-step"><b>4</b><p>跨边界行为若未在手册中定义，只记录为待核验，不归因于 cell。</p></div></div>

---

# 补充例题：raw NAND 的一页完整记录

<table><tr><th>字段</th><th>教学记录</th><th>解释</th></tr><tr><td>page</td><td>block 17, page 23</td><td>物理位置</td></tr><tr><td>data</td><td>CRC match</td><td>用户数据比较通过</td></tr><tr><td>OOB</td><td>ECC bytes / marker</td><td>必须按控制器布局解释</td></tr><tr><td>ECC</td><td>corrected=3</td><td>存在可纠正原始错误</td></tr><tr><td>BBT</td><td>unchanged</td><td>不能由一次 corrected 自动标坏块</td></tr></table>

<div class="callout warning">这条记录不能写成“页面无错误”；更准确的结论是“在本次条件下数据可纠正并读回成功，原始错误数为控制器报告值”。</div>

---

# 补充例题：read disturb 如何设计对照组

<div class="grid-2"><div class="concept"><h3>攻击组</h3><p>固定 aggressor 页和读取次数，重复读同一 block；周期性读取 victim 页的 data/OOB/ECC。</p></div><div class="concept"><h3>对照组</h3><p>相同温度、电压和时间，但不执行重复读取；比较 ΔRBER、corrected count 和 UER。</p></div></div>

<div class="formula">ΔRBER = RBER<sub>attack</sub> − RBER<sub>control</sub></div>

---

# 补充例题：NAND 的错误分类不能只看 data compare

<div class="flow"><div class="flow-step">data compare</div><div class="flow-step">OOB/marker</div><div class="flow-step">ECC corrected/failed</div><div class="flow-step">R/B/status</div><div class="flow-step">BBT policy</div></div>

<p>例如 data compare 通过、ECC corrected 增长、OOB 标记未变：当前页可用，但需要进入可靠性趋势记录；data compare 失败且 ECC uncorrectable：需要重试、迁移或坏块策略。</p>

---

# 补充例题：eFlash BIST 失败的四个候选层

<table><tr><th>层</th><th>可观察字段</th><th>下一项验证</th></tr><tr><td>命令/状态机</td><td>busy、timeout、abort</td><td>复位、重试、状态序列</td></tr><tr><td>高压路径</td><td>脉冲完成、pump ready</td><td>宏规格和电源条件</td></tr><tr><td>阵列/sense</td><td>失败地址、verify margin</td><td>重复验证和邻近地址</td></tr><tr><td>修复资源</td><td>map、备用行/sector</td><td>重映射后完整重测</td></tr></table>

---

# 补充例题：Flash 修复分配的必要条件

<div class="formula"><span class="formula-label">二部图覆盖</span>每个失败实例至少连接一个可用 spare；每个 spare 的使用次数不超过宏限制。</div>

<div class="callout">必要条件通过不等于完整分配存在。还要检查资源粒度、映射编码、备用资源自身故障和修复后访问路径。</div>

---

# 补充例题：P/E、保持和扰动的样本表

<table><tr><th>样本组</th><th>应力</th><th>判据</th><th>报告字段</th></tr><tr><td>A</td><td>P/E cycles</td><td>verify/ECC/timeout</td><td>physical block、cycle</td></tr><tr><td>B</td><td>retention</td><td>规定时间后读回</td><td>温度、等待时间</td></tr><tr><td>C</td><td>read disturb</td><td>victim RBER/ECC</td><td>aggressor count</td></tr><tr><td>D</td><td>program disturb</td><td>邻页变化</td><td>wordline/页关系</td></tr></table>

<div class="callout warning">四组试验不能合并成一个“可靠性通过”数字；每组的物理应力和失败判据不同。</div>

---

# 补充例题：公开项目的证据等级

<div class="grid-3"><div class="concept"><h3>协议层</h3><p>OpenFlash、NORbert：命令、状态、读写和仿真边界。</p></div><div class="concept"><h3>软件/控制器层</h3><p>nandsim、nandpsu：几何、MTD、驱动、erase/write/read-back。</p></div><div class="concept"><h3>平台层</h3><p>Cosmos OpenSSD：NAND 控制器、FTL、固件和 RTL 分层。</p></div></div>

<div class="callout">没有这些项目能直接证明某颗嵌入式 Flash 的高压参数、P/E 寿命、保持或量产良率。</div>

---

<!-- _class: dense -->

# 三个 Flash 案例的对照

<table><tr><th>案例</th><th>单位</th><th>主要状态</th><th>主要观测</th><th>不能直接推出</th></tr><tr><td>SPI NOR</td><td>page/sector/block</td><td>WEL/WIP/protection</td><td>命令、状态、回读</td><td>endurance/retention</td></tr><tr><td>raw NAND</td><td>page+OOB/block</td><td>ECC/BBT/R-B</td><td>raw/corrected/OOB/错误率</td><td>cell 根因/寿命</td></tr><tr><td>eFlash</td><td>宏/row/sector</td><td>HV/busy/verify/repair</td><td>失败地址、映射、重测</td><td>未公开宏接口行为</td></tr></table>

---

# 章末检查清单

<ul class="takeaways"><li>program、erase、verify、read 和 ECC 状态是否分开记录？</li><li>page、OOB、block、坏块、spare 资源的粒度是否明确？</li><li>corrected、uncorrectable、timeout 和物理失败是否分开？</li><li>每个数字是否绑定器件、条件、样本和判据？</li><li>开源项目的层级和不能证明的内容是否写清？</li></ul>

---

# 综合纸面任务与参考

<div class="exit-card"><h2>为一个未指定型号的 Flash 选择测试层级</h2><ol><li>选择 SPI NOR、raw NAND 或 eFlash，并说明依据。</li><li>列出操作状态、数据字段、失败分类和验证顺序。</li><li>给出一项可用的公开开源案例，并说明它不能证明什么。</li><li>分别写出 program/erase、ECC/坏块、repair/endurance 的待核验项。</li></ol></div>

<div class="small two-column"><p>[1] L.-T. Wang, C.-W. Wu, and X. Wen, Eds., <em>VLSI Test Principles and Architectures: Design for Testability</em>. Morgan Kaufmann, 2006, Chapters 8–9. 历史基线。</p><p>[2] <a href="https://github.com/bobberdolle1/openflash">OpenFlash</a>，MIT License，SPI NOR 主机/模拟器路径。</p><p>[3] <a href="https://github.com/ArthurHeymans/NORbert">NORbert</a>，FPGA SPI NOR emulator。</p><p>[4] <a href="https://github.com/torvalds/linux/blob/master/drivers/mtd/nand/raw/nandsim.c">Linux nandsim</a>，raw NAND 软件模拟器。</p><p>[5] <a href="https://xilinx.github.io/embeddedsw.github.io/nandpsu/doc/html/api/xnandpsu__example_8c.html">AMD/Xilinx nandpsu</a>，erase/write/read-back compare 例程。</p><p>[6] <a href="https://github.com/Cosmos-OpenSSD/Cosmos-plus-OpenSSD">Cosmos+ OpenSSD</a>，NAND 控制器、FTL 和平台层。</p><p>[7] <a href="https://onfi.org/specs.html">ONFI specifications</a>，raw NAND 接口与参数页的公开标准入口。</p></div>

<span class="source">[1] 为历史基线；[2]–[7] 为公开补充。开源项目通过不等于 Flash 芯片物理可靠性或量产签核。</span>

---

<span class="source">教材页码口径：[1] 第 8 章 461–509，第 9 章 517–551；当前补充访问日 2026-12-02。</span>
