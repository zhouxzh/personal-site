---
marp: true
theme: vlsi-testing
paginate: true
size: 16:9
header: '超大规模集成电路测试基础'
footer: '第 7 章 · 边界扫描、核级测试与混合信号测试'
---

<!-- slide: 01 -->
<!-- _class: lead -->
<!-- _header: '' -->
<!-- _footer: '' -->

# 边界扫描、核级测试与混合信号测试

## 数字板级互连、SoC 核与 ADC 的测试方法

<div class="tag-row">
  <span class="tag">三个工程问题</span>
  <span class="tag">边界扫描</span>
  <span class="tag">1500 测试壳</span>
  <span class="tag">ADC 参数</span>
  <span class="tag">标准版本边界</span>
</div>

<p class="small">3 × 45 分钟纯理论课堂 · 90 页 · [1] 第 10、11 章</p>

<span class="source">理论依据：[1] 第 10 章印刷页 557–611，第 11 章印刷页 619–673</span>

---

<!-- slide: 02 -->
# 测不到的节点和参数，怎样判断是否正常？

<div class="three-questions">
  <div>
    <span class="number">01</span>
    <h3>板级互连</h3>
    <p>芯片已经焊上多层板，探针够不到内部网络时，怎样控制并观察芯片间连线？</p>
  </div>
  <div>
    <span class="number">02</span>
    <h3>嵌入式核</h3>
    <p>IP 核位于 SoC 内部，且来自不同供应方时，怎样隔离、接入并复用测试？</p>
  </div>
  <div>
    <span class="number">03</span>
    <h3>连续信号</h3>
    <p>模拟与混合信号没有统一单故障模型时，怎样根据测得的参数判断器件是否符合规格？</p>
  </div>
</div>

<div class="callout">三个层次采用同一条分析顺序：先获得访问，再施加激励，然后捕获响应，最后把响应与明确判据比较。</div>

<span class="source">[1] 第 10 章印刷页 557–587；第 11 章印刷页 619–627</span>

---

<!-- slide: 03 -->
# 三节课围绕三个工程问题展开

<div class="grid-3">
  <div class="concept">
    <h3>第一节课 · 板级互连检查</h3>
    <p>一张四芯片板卡在 ICT 工位无法探测内部网络。需要定位一条可疑互连，并给出可检查的通过/失败记录。</p>
  </div>
  <div class="concept">
    <h3>第二节课 · 高速差分链路</h3>
    <p>一条交流耦合差分链路出现边沿异常，而其端点 SoC 内还有多个待测核。需要区分板级访问与核级访问。</p>
  </div>
  <div class="concept">
    <h3>第三节课 · ADC 终测</h3>
    <p>一颗精密 ADC 的静态与动态指标不一致。需要设计参数验证流程，并判断板级模拟访问能证明什么。</p>
  </div>
</div>

<div class="callout warning">三个案例中的数据均为教学示例。</div>

<span class="source">案例按统一的分析步骤组织；技术范围见 [1] 第 10–11 章，印刷页 557–673</span>

---

<!-- slide: 04 -->
# 三节课采用相同的分析步骤

<div class="lesson-template">
  <div><strong>1 · 问题</strong><span>先提出板级、首硅或终测中的具体问题。</span></div>
  <div><strong>2 · 概念</strong><span>介绍被测对象、相关寄存器和判定条件。</span></div>
  <div><strong>3 · 机制</strong><span>说明怎样施加测试值、捕获响应或计算参数。</span></div>
  <div><strong>4 · 手算</strong><span>完成链长、周期、TAM 时间或 ADC 指标推导。</span></div>
  <div><strong>5 · 限制</strong><span>说明哪些故障可能漏测，以及采用的是哪一版标准。</span></div>
  <div><strong>6 · 课堂练习</strong><span>完成拓展练习，并留下下一节需要回答的问题。</span></div>
</div>

<div class="formula">
  <span class="formula-label">版本要求</span>
  教材架构仍可用，但把教材版本、现行标准和课程未核验事项分开写
</div>

<span class="source">[1] 出版于 2006 年；标准状态按课程参考资料和 2026-11-29 官方页面复核</span>

---

<!-- slide: 05 -->
<!-- _class: divider -->
<!-- _header: '' -->

# 第一节课 · 45 分钟

## 板级互连检查：把芯片边界 I/O 串成一条可观察链

<p>IEEE 1149.1 · TAP · 边界扫描寄存器 · 指令 · BSDL · 互连判据</p>

<span class="source">[1] 第 10 章 10.1–10.2.9，印刷页 557–578</span>

---

<!-- slide: 06 -->
# 案例 1：探针接触不到四芯片板卡上的待测连线

<div class="storyboard">
  <div class="story-card">
    <span class="scene">板级返修</span>
    <blockquote>“ICT 只能碰到外部测试点。板上有四颗芯片，疑似一条内部网络在封装后失效。两小时后必须决定返修还是放行。”</blockquote>
    <p class="stakes">在发送端依次施加测试值，检查各接收端的读数是否与板上连线一致。</p>
  </div>
  <div class="scene-facts">
    <div class="scene-fact"><strong>已知</strong><span>四颗器件均声明兼容 1149.1。</span></div>
    <div class="scene-fact"><strong>已知</strong><span>板级链路顺序、器件 BSDL 和候选网络表。</span></div>
    <div class="scene-fact"><strong>未知</strong><span>开路、短路、错误装配还是测试配置问题。</span></div>
  </div>
</div>

<span class="source">板级探测困难与边界单元动机：[1] §10.1，印刷页 558–559</span>

---

<!-- slide: 07 -->
# 先把“能访问”与“能判定”写成两个问题

<div class="compare">
  <div class="compare-panel">
    <h3>访问问题</h3>
    <ul>
      <li>TDI 和 TDO 之间当前经过哪些器件？</li>
      <li>哪颗器件加载 BSR 指令，哪颗器件旁路？</li>
      <li>数据何时更新到驱动端，何时在接收端捕获？</li>
    </ul>
  </div>
  <div class="compare-panel highlight">
    <h3>判定问题</h3>
    <ul>
      <li>驱动 1 和 0 时，接收端各应看到什么？</li>
      <li>观测值与哪种互连假设一致？</li>
      <li>拓扑、旁路状态或时序能否解释异常？</li>
    </ul>
  </div>
</div>

<div class="callout">边界扫描首先恢复芯片边界的可控性与可观察性；它不会自动回答芯片内部哪个门、哪条金属或哪种物理机制失效。</div>

<span class="source">[1] §10.2.1，印刷页 561–562</span>

---

<!-- slide: 08 -->
# 生产线上的边界扫描测试工位

<figure style="margin: 8px auto; text-align: center">
  <img src="assets/ch07/6tl-test-station.jpg" alt="6TL 生产测试工位，正面可见显示器和测试夹具" style="display:block; width:100%; height:370px; object-fit:contain">
  <figcaption style="font-size:18px">6TL 生产测试工位。来源：<a href="https://6tlengineering.com/success-cases/boundary-scan-combined-with-functional-tester/">6TL Engineering 案例</a>。</figcaption>
</figure>

<div class="callout question">哪些连线可以用边界扫描检查？哪些信号还需要夹具探针或功能测试？</div>

---

<!-- slide: 09 -->
# 芯片焊到板上后，有些引脚无法用探针直接访问

<div class="compare">
  <div class="compare-panel">
    <h3>独立芯片测试</h3>
    <p>外部设备可以直接接触 I/O，施加输入并观察输出。</p>
    <p>问题主要在芯片内部逻辑与引脚时序。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>PCB 与多芯片模块</h3>
    <p>表面贴装、多层板和有限通孔使“钉床”探针难以为继。</p>
    <p>芯片间内部网络可能完全不可达。</p>
  </div>
</div>

<div class="flow">
  <div class="flow-step">探针可达性下降</div>
  <div class="flow-step">在每个数字 I/O 放边界单元</div>
  <div class="flow-step">把边界单元串成 BSR</div>
  <div class="flow-step">通过串行链控制与观察</div>
</div>

<span class="source">[1] §10.1–10.2.1，印刷页 558、561–562</span>

---

<!-- slide: 10 -->
# 板级互连、片内核和模拟总线各用什么标准？

<table>
<tr><th>标准</th><th>教材所述目标</th><th>在课程中的位置</th></tr>
<tr><td>1149.1</td><td>数字芯片与芯片间互连的边界扫描架构</td><td>第一节课主线</td></tr>
<tr><td>1149.4</td><td>模拟与混合信号测试总线</td><td>第三节课讨论访问边界</td></tr>
<tr><td>1149.6</td><td>交流耦合、差分等高速数字网络扩展</td><td>第二节课前半</td></tr>
<tr><td>1500</td><td>嵌入式核的测试壳、访问与复用</td><td>第二节课后半</td></tr>
</table>

<div class="callout warning">“JTAG 口”只是物理入口的俗称。判断测试能力时，必须说明当前讨论的是哪一层标准、哪条数据寄存器以及由谁生成测试内容。</div>

<span class="source">[1] §10.1.1、§10.3–10.4，印刷页 558–560、579–588</span>

---

<!-- slide: 11 -->
# 一颗兼容器件至少包含 TAP、控制器、IR 与数据寄存器

<div class="flow">
  <div class="flow-step">TAP 引脚</div>
  <div class="flow-step">TAP 控制器</div>
  <div class="flow-step">IR 与译码器</div>
  <div class="flow-step">指令选中的 DR</div>
  <div class="flow-step">内部逻辑与边界</div>
</div>

<div class="grid-2">
  <div class="concept">
    <h3>必需数据寄存器</h3>
    <p>边界扫描寄存器 BSR 和 1 位旁路寄存器 BYPASS。</p>
  </div>
  <div class="concept">
    <h3>可选数据寄存器</h3>
    <p>器件标识寄存器、用户码寄存器与设计专用寄存器。</p>
  </div>
</div>

<div class="callout">TDI 到 TDO 是共享物理通路，但当前连通的是 IR 还是某个 DR，由 TAP 状态与当前指令共同决定。</div>

<span class="source">[1] §10.2.2–10.2.4，印刷页 562–566</span>

---

<!-- slide: 12 -->
# TAP 用四根必需信号建立独立串行协议

<table>
<tr><th>信号</th><th>方向</th><th>采样或变化约定</th></tr>
<tr><td>TCK</td><td>输入</td><td>同步测试逻辑，独立于系统时钟</td></tr>
<tr><td>TMS</td><td>输入</td><td>由 TCK 上升沿采样，决定控制器次态</td></tr>
<tr><td>TDI</td><td>输入</td><td>由 TCK 上升沿采样指令或数据位</td></tr>
<tr><td>TDO</td><td>输出</td><td>通常由 TCK 下降沿更新串行输出</td></tr>
<tr><td>TRST*</td><td>可选输入</td><td>低有效异步复位测试逻辑</td></tr>
</table>

<div class="callout">TCK 独立于系统时钟，才可能在板级时钟频点不一致时仍完成测试数据搬运，也可减少对正常系统时序的依赖。</div>

<span class="source">[1] §10.2.3，印刷页 564–565</span>

---

<!-- slide: 13 -->
# 边界扫描单元用两个存储级把“移位”和“施加”分开

<div class="flow">
  <div class="flow-step">Capture：R1 并行采样 IN</div>
  <div class="flow-step">Shift：沿 SI→SO 移动 R1</div>
  <div class="flow-step">Update：R1 装入 R2</div>
  <div class="flow-step">驱动：R2 经 MUX 到达 OUT</div>
</div>

<div class="compare">
  <div class="compare-panel">
    <h3>正常模式 Mode=0</h3>
    <p>IN 透明传到 OUT，测试单元尽量不干扰功能逻辑。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>测试模式 Mode=1</h3>
    <p>R2 保存的测试值驱动 OUT，使边界值可以被施加到外部网络。</p>
  </div>
</div>

<div class="callout">两级存储的关键价值是：输出端保持当前图形时，移位路径还能准备下一图形。</div>

<span class="source">[1] §10.2.4 与图 10.6，印刷页 565–566</span>

---

<!-- slide: 14 -->
# 16 状态控制器把一条 TMS 序列解释成三类路径

<div class="figure-explainer compact">
  <figure><img src="assets/ch07/tap-state.svg" alt="TAP 控制器复位、指令寄存器路径和数据寄存器路径"></figure>
  <div class="readout">
    <h3>图示说明</h3>
    <ul>
      <li>控制器状态决定当前操作的是 IR 还是 DR。</li>
      <li>Capture、Shift、Update 是两条路径共有的三步。</li>
      <li>任意状态连续 5 个 TCK 上升沿采样 TMS=1，回到复位态。</li>
    </ul>
    <p>状态名不等于当前指令；指令由 IR 内容决定。</p>
  </div>
</div>

<span class="source">[1] §10.2.5 与图 10.7，印刷页 567–569</span>

---

<!-- slide: 15 -->
# 先装载指令，再通过选中的数据寄存器移位

<div class="compare">
  <div class="compare-panel">
    <h3>IR 路径</h3>
    <ol>
      <li>Shift-IR 串行装入操作码。</li>
      <li>Update-IR 锁存并译码。</li>
      <li>译码结果选择 DR 和测试模式。</li>
    </ol>
  </div>
  <div class="compare-panel highlight">
    <h3>DR 路径</h3>
    <ol>
      <li>Capture-DR 并行装入当前状态。</li>
      <li>Shift-DR 移出响应并移入新图形。</li>
      <li>Update-DR 把新图形送到并行输出。</li>
    </ol>
  </div>
</div>

<div class="callout warning">如果在数据搬移前没有完成 Update-IR，后续 Shift-DR 可能仍在操作旧指令选中的寄存器。</div>

<span class="source">[1] §10.2.5–10.2.6，印刷页 567–574</span>

---

<!-- slide: 16 -->
# 四条必需指令覆盖旁路、采样、预装与外部互连

<table>
<tr><th>指令</th><th>主要动作</th><th>典型目的</th></tr>
<tr><td>BYPASS</td><td>芯片只保留 1 位串行路径</td><td>缩短无关器件的搬运路径</td></tr>
<tr><td>SAMPLE</td><td>在 Capture-DR 采样边界当前值</td><td>观察正常运行中的边界状态</td></tr>
<tr><td>PRELOAD</td><td>把图形预装到边界单元输出级</td><td>切换测试模式前建立安全初值</td></tr>
<tr><td>EXTEST</td><td>用 BSR 驱动片外网络并捕获输入</td><td>芯片间与板间互连测试</td></tr>
</table>

<div class="callout">SAMPLE 和 PRELOAD 都不应破坏正常功能路径；EXTEST 才把测试重点转向芯片外部的数字互连。</div>

<span class="source">[1] §10.2.6，印刷页 569–572</span>

---

<!-- slide: 17 -->
# BYPASS 和 IDCODE 都减少无关数据，但用途不同

<div class="compare">
  <div class="compare-panel">
    <h3>BYPASS</h3>
    <p>未参与当前测试的器件把 TDI 到 TDO 的路径缩短为 1 位。</p>
    <p>链上器件越多，旁路对长位流成本的改善越明显。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>IDCODE</h3>
    <p>若实现 32 位器件标识寄存器，可读出厂商、器件号和版本信息。</p>
    <p>它能确认链路对象，但不能证明板级网络连接正确。</p>
  </div>
</div>

<div class="formula">
  <span class="formula-label">数据链长度示意</span>
  L<sub>active</sub> = ΣL<sub>BSR</sub> + N<sub>bypass</sub>
</div>

<span class="source">[1] §10.2.4、§10.2.6，印刷页 566、569–574</span>

---

<!-- slide: 18 -->
# 可选指令扩展安全状态与诊断入口

<div class="grid-3">
  <div class="concept">
    <h3>INTEST</h3>
    <p>通过边界单元向内部逻辑施加图形，并捕获内部输出侧的边界响应。</p>
  </div>
  <div class="concept">
    <h3>CLAMP / HIGHZ</h3>
    <p>保持预装输出或将输出置为不驱动状态，便于测试板上其他对象。</p>
  </div>
  <div class="concept">
    <h3>RUNBIST</h3>
    <p>触发芯片内已有的自测试功能；测试质量仍取决于内部 BIST 设计。</p>
  </div>
</div>

<div class="callout warning">可选指令存在与否必须查具体器件的 BSDL 和说明书。不能因为“支持 JTAG”就假定所有可选能力都可用。</div>

<span class="source">[1] §10.2.6，印刷页 572–574</span>

---

<!-- slide: 19 -->
# BSDL 描述设计相关属性，不替代板级拓扑文件

<div class="compare">
  <div class="compare-panel">
    <h3>标准已经规定</h3>
    <ul>
      <li>TAP 的通用协议。</li>
      <li>必需指令的语义。</li>
      <li>BYPASS 等公共结构。</li>
    </ul>
  </div>
  <div class="compare-panel highlight">
    <h3>BSDL 描述器件差异</h3>
    <ul>
      <li>BSR 长度与单元顺序。</li>
      <li>引脚映射与指令操作码。</li>
      <li>设计专用寄存器和单元属性。</li>
    </ul>
  </div>
</div>

<div class="callout">正确的 BSDL 只说明单颗器件如何实现边界扫描；板级测试生成仍然需要网络表、链顺序和器件实例关系。</div>

<span class="source">[1] §10.2.7，印刷页 574–575</span>

---

<!-- slide: 20 -->
# 多板系统还要决定 TMS、TCK 与数据环如何组织

<table>
<tr><th>架构</th><th>控制能力</th><th>主要代价</th></tr>
<tr><td>共享 TMS 单环</td><td>所有器件同步走相同控制器路径，但 IR 可不同</td><td>长链、单板移除会断环</td></tr>
<tr><td>独立 TMS 单环</td><td>各器件可独立控制</td><td>TMS 走线增多</td></tr>
<tr><td>星形多环</td><td>每板独立测试</td><td>背板走线多</td></tr>
<tr><td>多分支</td><td>共享总线，经可寻址入口选板</td><td>每板增加选择逻辑</td></tr>
</table>

<div class="callout">“连成一条链”不是 1149.1 的唯一板级拓扑。控制架构会直接改变可并行性、故障隔离和走线成本。</div>

<span class="source">[1] §10.2.9 与图 10.14，印刷页 576–579</span>

---

<!-- slide: 21 -->
# 在四芯片板上标出驱动端、接收端和旁路器件

<div class="figure-explainer compact">
  <figure><img src="assets/ch07/board-chain.svg" alt="驱动、无关旁路和接收芯片组成的四芯片板级扫描链"></figure>
  <div class="readout">
    <h3>图示说明</h3>
    <ul>
      <li>先找到目标网络的驱动端和接收端。</li>
      <li>无关器件可 BYPASS，但其 IR 仍在指令路径中。</li>
      <li>驱动单元更新后，接收单元再捕获。</li>
    </ul>
    <p>链顺序必须按实际 TDI→TDO 路径，不是芯片编号顺序。</p>
  </div>
</div>

<span class="source">[1] §10.2.2、§10.2.4、§10.2.8–10.2.9，印刷页 562–566、575–578</span>

---

<!-- slide: 22 -->
# 一条互连测试要经过“选寄存器、装图形、施加、捕获、移出”

<div class="flow">
  <div class="flow-step">Shift-IR</div>
  <div class="flow-step">Update-IR</div>
  <div class="flow-step">Shift-DR</div>
  <div class="flow-step">Update-DR</div>
  <div class="flow-step">Capture-DR</div>
  <div class="flow-step">Shift-DR</div>
</div>

<div class="callout">这就是完整的互连测试流程。任何一步的寄存器选择、边沿或位序错了，最终比较到的都不是预期的“驱动端到接收端”结果。</div>

<span class="source">[1] §10.2.2、§10.2.5–10.2.6，印刷页 563–574</span>

---

<!-- slide: 23 -->
# 从 Update-DR 到 Capture-DR 需要几个时钟？

<div class="timeline">
  <div><strong>Chip1 Update-DR</strong><span>驱动端在 TCK 下降沿把新值送到输出级。</span></div>
  <div><strong>TAP 状态转换</strong><span>TMS 序列把同一链路从 DR 更新路径带向接收端捕获路径。</span></div>
  <div><strong>Chip2 Capture-DR</strong><span>接收值在约定 TCK 上升沿进入捕获级。</span></div>
  <div><strong>后续 Shift-DR</strong><span>再把接收响应移出 TDO。</span></div>
</div>

<div class="formula">
  <span class="formula-label">教材给出的同 TMS 时序示例</span>
  Update(Chip1) 到 Capture(Chip2) 可相隔约 2.5 个 TCK 周期
</div>

<div class="callout warning">2.5 是教材示例语境下的协议延迟，不是所有板级设计的固定常数。真实周期数必须按当前 TMS 路径与器件实现计数。</div>

<span class="source">[1] §10.2.6 与图 10.11，印刷页 571–572</span>

---

<!-- slide: 24 -->
# 比较 TDO 数据前，先核对位序和有效极性

<div class="bitstream">
  <span class="label">shift direction</span>TDI → cell 1 → cell 2 → ... → cell n → TDO<br>
  <span class="label">capture order</span>接收端各引脚必须在板级网络表中逐一映射<br>
  <span class="label">compare</span>实际移出向量必须按同一方向和单元索引对齐
</div>

<div class="grid-3">
  <div class="concept"><h3>链顺序</h3><p>不是按芯片编号自动排列，而是按 PCB 实际 TDI-TDO 路径。</p></div>
  <div class="concept"><h3>单元索引</h3><p>BSDL 给出器件内 BSR 的位置和引脚映射。</p></div>
  <div class="concept"><h3>比较口径</h3><p>ATE 期望向量、仿真和观测位流必须使用同一移位方向。</p></div>
</div>

<span class="source">[1] §10.2.4、§10.2.7，印刷页 565–575</span>

---

<!-- slide: 25 -->
# 驱动端分别送出 1 和 0，接收端应读到什么？

<table>
<tr><th>驱动图形</th><th>正常期望</th><th>异常示例</th><th>可提出的假设</th></tr>
<tr><td>1</td><td>接收 1</td><td>接收 0</td><td>固定低、错连、驱动配置错误</td></tr>
<tr><td>0</td><td>接收 0</td><td>接收 1</td><td>固定高、短接电源、接收配置错误</td></tr>
<tr><td>1 → 0</td><td>接收 1 → 0</td><td>始终相同</td><td>开路偏置、固定型或未真正驱动</td></tr>
</table>

<div class="callout warning">这张表只能产生“与哪个假设一致”的结果。物理开路与另一颗芯片持续驱动可能给出相同逻辑值，仍需拓扑和故障表区分。</div>

<span class="source">[1] §10.2.6 的 EXTEST 流程，印刷页 571–572</span>

---

<!-- slide: 26 -->
# 互连异常解释必须同时保留逻辑值和拓扑信息

<div class="figure-explainer compact">
  <figure><img src="assets/ch07/interconnect-evidence.svg" alt="驱动值、接收观测与开路短路等候选假设对照表"></figure>
  <div class="readout">
    <h3>图示说明</h3>
    <ul>
      <li>同一观测可以对应多个逻辑假设。</li>
      <li>拓扑、驱动方向和多个向量共同缩小候选。</li>
      <li>数字结果不能直接证明物理开路或短路。</li>
    </ul>
    <p>报告“与哪类假设一致”，不要伪称已经找到根因。</p>
  </div>
</div>

<span class="source">[1] §10.2.1、§10.2.6，印刷页 561–562、569–574</span>

---

<!-- slide: 27 -->
# 常见误解：能读 TDO，不等于已经完成“内部逻辑测试”

<div class="misconception">
  <strong>误解：</strong>“芯片支持 JTAG，所以任何内部节点都能像扫描链一样读写。”
  <br>
  <strong>事实：</strong>1149.1 的基础是 I/O 边界。内部扫描、BIST 或调试寄存器必须由芯片另行实现，并通过设计专用指令或寄存器访问。
</div>

<div class="compare">
  <div class="compare-panel"><h3>边界扫描能做</h3><p>控制数字 I/O、捕获边界值、搬运已接入的测试数据、访问器件专用测试能力。</p></div>
  <div class="compare-panel highlight"><h3>仍取决于设计</h3><p>内部扫描链、BIST、时钟控制、模拟节点、调试存储器和测试图形质量。</p></div>
</div>

<span class="source">[1] §10.2.1、§10.2.8，印刷页 561、575–576</span>

---

<!-- slide: 28 -->
# 手算 1：旁路一颗中间器件后，数据链到底有多长

<div class="compare">
  <div class="compare-panel">
    <h3>四器件链顺序</h3>
    <p><code>DRV(12) → MID_A(20) → MID_B(18) → RCV(16)</code></p>
    <p>单位均为各器件的 BSR 位数。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>当前测试配置</h3>
    <p>DRV 与 RCV 参与互连测试；MID_A 保持 BSR；MID_B 加载 BYPASS。</p>
  </div>
</div>

<div class="formula">
  <span class="formula-label">数据寄存器路径长度</span>
  L<sub>DR</sub> = 12 + 20 + 1 + 16 = 49 bit
</div>

<div class="callout">49 bit 只描述当前 DR 串行数据路径。各器件 IR 仍有自己的长度，指令路径不能直接用 49 代替。</div>

<span class="source">[1] §10.2.2–10.2.4，印刷页 562–566；例题参数为教学构造</span>

---

<!-- slide: 29 -->
# 手算 2：两个驱动图形至少搬移多少位

<div class="formula">
  <span class="formula-label">单向位流</span>
  B<sub>TDI</sub> = 2 × 49 = 98 bit<br>
  B<sub>TDO</sub> = 2 × 49 = 98 bit
</div>

<div class="grid-3">
  <div class="metric"><strong>147</strong><h3>Shift clocks</h3><p>首图形载入 + 中间图形同时载入/读回 + 末图形读回：49+49+49。</p></div>
  <div class="metric"><strong>196</strong><h3>TDI+TDO bits</h3><p>两个方向各搬 98 bit，合计 196 bit。</p></div>
  <div class="metric"><strong>+状态</strong><h3>TAP 状态转换</h3><p>Capture、Update、Pause 和 IR 路径还要额外周期。</p></div>
</div>

<div class="callout warning">147 个移位时钟和 196 个单向位仍不是总测试时间。TMS 路径、IR、捕获和协议延迟必须另计。</div>

<span class="source">[1] §10.2.2、§10.2.5–10.2.6，印刷页 563–572；计算为课程推导</span>

---

<!-- slide: 30 -->
# 手算 3：从 49 位响应中找出接收端的值

<table>
<tr><th>步骤</th><th>本案例记录</th><th>结论限制</th></tr>
<tr><td>配置</td><td>DRV=EXTEST，MID_A=BSR，MID_B=BYPASS，RCV=EXTEST</td><td>必须有链顺序与器件实例</td></tr>
<tr><td>激励</td><td>目标位先后驱动 1、0</td><td>需确认驱动单元与方向控制</td></tr>
<tr><td>响应</td><td>按 49 位路径移出接收端边界值</td><td>需按单元索引和移位方向对齐</td></tr>
<tr><td>结论</td><td>“网络在当前配置下对两图形均符合期望”，记录 147 个移位时钟与 196 个单向位</td><td>不等于物理根因或长期可靠性已证明</td></tr>
</table>

<span class="source">[1] §10.2.6–10.2.7，印刷页 569–575；记录表为课程构造</span>

---

<!-- slide: 31 -->
# 方法边界：1149.1 解决板级数字互连，但有三类明显缺口

<div class="grid-3">
  <div class="concept">
    <h3>交流耦合</h3>
    <p>串联电容阻断直流电平，传统 EXTEST 的稳态值不能保证到达接收端。</p>
  </div>
  <div class="concept">
    <h3>高速差分</h3>
    <p>差分接收容错与低负载要求，使单个接收边界单元可能漏掉单端开路。</p>
  </div>
  <div class="concept">
    <h3>深埋核</h3>
    <p>芯片内部 IP 与核间互连没有天然的“板级引脚边界”，需要核级标准。</p>
  </div>
</div>

<div class="callout">第一节课结束时，应该同时写出“已观察到的逻辑响应”和“仍不能区分的物理或内部原因”。</div>

<span class="source">[1] §10.3–10.4，印刷页 579–587</span>

---

<!-- slide: 32 -->
# 课堂练习 1：给返修台写一张四芯片测试记录

<div class="exit-card">
  <h2>只允许使用板级 1149.1 信息</h2>
  <ol>
    <li>四颗器件的当前数据链长度是多少，哪一颗被旁路？</li>
    <li>目标网络需要哪两条指令，Update 与 Capture 的顺序是什么？</li>
    <li>驱动 1、0 时，接收端各应捕获什么？</li>
    <li>哪两种异常仍无法仅凭 TDO 位流区分？</li>
    <li>如果板卡换成交流耦合差分链路，哪项观察会失效？</li>
  </ol>
</div>

<div class="callout question">下一节课：一条交流耦合差分链路的边沿异常，怎样把板级观察推进到高速网络和嵌入式核？</div>

<span class="source">[1] 第 10 章 10.1–10.3，印刷页 557–585</span>

---

<!-- slide: 33 -->
<!-- _class: divider -->
<!-- _header: '' -->

# 第二节课 · 45 分钟

## 高速差分链路：从交流耦合边沿，到 1500 核级隔离

<p>IEEE 1149.6 · 边沿捕获 · IEEE 1500 测试壳 · TAM · CTL</p>

<span class="source">[1] §10.3–10.5，印刷页 579–611</span>

---

<!-- slide: 34 -->
# 案例 2：板级直流检查通过，高速链路却表现异常

<div class="storyboard">
  <div class="story-card">
    <span class="scene">高速差分链路测试</span>
    <blockquote>“交流耦合差分链路在低速率下看似正常，边沿压力下却出现间歇错误。端点 SoC 内还有 SerDes、CPU 和存储器核，现有测试台不知道该在哪一层检查。”</blockquote>
    <p class="stakes">要回答的问题不是“换一颗芯片”，而是：链路边沿是否真实存在、SoC 核能否被隔离访问、核内测试内容由谁提供。</p>
  </div>
  <div class="scene-facts">
    <div class="scene-fact"><strong>已知</strong><span>链路为交流耦合差分网络。</span></div>
    <div class="scene-fact"><strong>已知</strong><span>SoC 含不同来源的多个嵌入式核。</span></div>
    <div class="scene-fact"><strong>未知</strong><span>单端开路、核间互连还是核内部测试失败。</span></div>
  </div>
</div>

<span class="source">本案例将 [1] §10.3 的链路问题与 §10.4 的核级问题连成同一测试场景，印刷页 579–606</span>

---

<!-- slide: 35 -->
# 怎样确认 BSDL 文件与实物芯片一致？

<div class="grid-2">
  <div class="concept">
    <h3>StarTest：用实际芯片验证 1149.1 和 1149.6</h3>
    <p>被测芯片装在夹具或验证板上。验证板为芯片供电，并引出 TAP 和待查的 I/O。</p>
    <p><a href="https://start-test.com/Solutions/BSDLValidation.php" target="_blank" rel="noopener">打开验证设备配图与说明</a></p>
  </div>
  <div class="concept">
    <h3>看图时找两条路径</h3>
    <p>一条通过 TAP 装入指令和测试数据，另一条经过被测 I/O。验证时将引脚响应与 BSDL 中的描述对照。</p>
    <p>该案例展示的是器件 I/O 验证。片内核的 IEEE 1500 测试接口见本节后半部分。</p>
  </div>
</div>

<div class="callout question">测试交流耦合连线时，接收端应捕获稳态电平还是信号边沿？</div>

---

<!-- slide: 36 -->
# 先检查板上信号的边沿，再讨论怎样访问片内核

<div class="lecture-roadmap">
  <div>交流耦合失效</div>
  <div>1149.6 边沿接收</div>
  <div>SoC 核访问问题</div>
  <div>1500 壳与 TAM</div>
  <div>串并行时间计算</div>
</div>

<div class="exercise">
  <h3>练习目标</h3>
  <p>针对一条差分链路和两个嵌入式核，分别选择 1149.6、1500 串行口或 1500 并行口，并写出可观察量、时间假设与标准版本边界。</p>
</div>

<span class="source">分析步骤为问题、概念、机制、手算、限制和课堂练习；技术范围见 [1] 印刷页 579–611</span>

---

<!-- slide: 37 -->
# 耦合电容让“稳态直流电平”不再是有意义的长期判据

<div class="compare">
  <div class="compare-panel">
    <h3>直流耦合网络</h3>
    <p>EXTEST 驱动高或低，接收端在稳定后仍可判断同一电平。</p>
    <p>固定型式驱动与捕获关系较直观。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>交流耦合网络</h3>
    <p>串联电容隔离直流。驱动电平会随时间衰减，接收端稳态可能进入未定义区域。</p>
    <p>必须在有限时间内捕获，或改变观察对象。</p>
  </div>
</div>

<div class="callout">1149.6 的核心变化不是“继续测直流值”，而是把判据改成有效数据跃迁与边沿。</div>

<span class="source">[1] §10.3.1，印刷页 579</span>

---

<!-- slide: 38 -->
# 差分对断开一根线时，接收器仍可能读到正确逻辑值

<div class="flow">
  <div class="flow-step">差分发送器</div>
  <div class="flow-step">两条耦合/传输路径</div>
  <div class="flow-step">差分接收器</div>
  <div class="flow-step">单个接收边界单元</div>
  <div class="flow-step">仍可能读到正确电平</div>
</div>

<div class="grid-2">
  <div class="concept">
    <h3>开路端被偏置</h3>
    <p>一个输入引脚悬空后可能被终端或偏置拉到阈值附近，差分缓冲器仍可依据另一端输出可接受逻辑值。</p>
  </div>
  <div class="concept">
    <h3>真正问题在边沿</h3>
    <p>低速逻辑检查可能通过，但工作频率下返回路径、幅度或时序已经不足。</p>
  </div>
</div>

<span class="source">[1] §10.3.1 与图 10.16，印刷页 580</span>

---

<!-- slide: 39 -->
# 1149.6 在 1149.1 边界上增加四类专用结构

<div class="grid-2">
  <div class="concept">
    <h3>模拟测试接收器</h3>
    <p>差分两条腿各有一个单端 AC test receiver；两者结果被重构为边沿极性，而不是只看差分缓冲器输出。</p>
  </div>
  <div class="concept">
    <h3>数字驱动逻辑</h3>
    <p>在保持 1149.1 移位/更新结构的同时，产生测试脉冲或连续训练波形。</p>
  </div>
  <div class="concept">
    <h3>数字接收逻辑</h3>
    <p>把两条单端接收器的结果重构为极性敏感的可扫描逻辑值：上升与下降不能被压成同一个“发生了边沿”。</p>
  </div>
  <div class="concept">
    <h3>扩展 TAP 行为</h3>
    <p>通过 Run-Test/Idle 等状态产生 AC 测试控制，支持脉冲类指令。</p>
  </div>
</div>

<div class="callout">1149.6 是 1149.1 的扩展，因此仍需遵守 1149.1 的基本 TAP、IR 与 DR 规则。</div>

<span class="source">[1] §10.3.1–10.3.5，印刷页 580–585</span>

---

<!-- slide: 40 -->
# EXTEST_PULSE 产生反向脉冲，接收器重构上升或下降极性

<div class="flow">
  <div class="flow-step">Update 驱动正确值</div>
  <div class="flow-step">进入 Run-Test/Idle 产生反相</div>
  <div class="flow-step">等待信号按要求衰减</div>
  <div class="flow-step">退出时恢复正确值</div>
  <div class="flow-step">接收端捕获边沿</div>
</div>

<div class="compare">
  <div class="compare-panel">
    <h3>EXTEST_PULSE</h3>
    <p>驱动一个反向脉冲，再回到待捕获值，适合需要明确跃迁的测试。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>EXTEST_TRAIN</h3>
    <p>按 TCK 产生连续训练波形；频率必须兼顾驱动衰减与接收侧逻辑要求。</p>
  </div>
</div>

<span class="source">[1] §10.3.3、§10.3.5 与图 10.18、10.20，印刷页 581–584</span>

---

<!-- slide: 41 -->
# 为什么每个向量前都要清理迟滞记忆

<div class="compare">
  <div class="compare-panel">
    <h3>不清理</h3>
    <p>上一向量已记录同方向跃迁。下一向量即使再次发生同方向跃迁，记忆仍可能保持为 1。</p>
    <p>系统无法区分“发生一次”和“连续发生两次”。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>先初始化</h3>
    <p>Capture 前把迟滞记忆置于已知状态，只让当前向量的有效边沿改变它。</p>
    <p>捕获位才对应本向量的边沿检测结果。</p>
  </div>
</div>

<div class="callout">这里的“记忆”不是故障存储，而是测试接收器判断当前边沿所必需的状态。初始化错误会把协议问题伪装成链路故障。</div>

<span class="source">[1] §10.3.4 与图 10.19，印刷页 582–584</span>

---

<!-- slide: 42 -->
# 沿时间轴读图：驱动波形、接收器状态和捕获位

<div class="figure-explainer compact">
  <figure><img src="assets/ch07/ac-coupled-edge.svg" alt="交流耦合差分链路、自参考接收器和边沿捕获位"></figure>
  <div class="readout">
    <h3>图示说明</h3>
    <ul>
      <li>初始化为迟滞记忆建立已知起点。</li>
      <li>PULSE/TRAIN 在交流耦合链路上产生跃迁。</li>
      <li>差分两条腿的两个单端接收器共同重构边沿极性。</li>
    </ul>
    <p>捕获位不是完整模拟波形，也不能替代眼图与抖动裕量。</p>
  </div>
</div>

<span class="source">[1] §10.3.2、§10.3.4–10.3.5，印刷页 581–584</span>

---

<!-- slide: 43 -->
# 捕获位能区分边沿极性，波形细节需另行测量

<div class="bitstream">
  <span class="label">memory start</span>0<br>
  <span class="label">receiver legs</span>leg P / leg N 各自检测单端跃迁<br>
  <span class="label">captured result</span>1 = 重构为正跃迁；0 = 重构为负跃迁<br>
  <span class="label">next vector</span>先重新初始化，再判断下一次跃迁
</div>

<div class="grid-3">
  <div class="concept"><h3>能证明</h3><p>当前配置下，两条单端接收器的结果符合所期望的边沿极性。</p></div>
  <div class="concept"><h3>不能证明</h3><p>眼图张开度、抖动容限或所有工作速率下的信号质量。</p></div>
  <div class="concept"><h3>仍需条件</h3><p>脉冲宽度、TCK 频率、衰减时间、接收器阈值与初始化时序。</p></div>
</div>

<span class="source">[1] §10.3.2–10.3.4，印刷页 581–584</span>

---

<!-- slide: 44 -->
# 版本边界：教材中的 1149.1-2001 与 1149.6-2003 都不能只写“JTAG 标准”

<div class="compare">
  <div class="compare-panel">
    <h3>教材基线</h3>
    <p>[1] 基于 IEEE Std 1149.1-2001 讲 TAP 与 BSR，基于 1149.6-2003 讲边沿测试。</p>
    <p>“多 Gbps”是 2006 年教材的时代表述。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>课程核验边界</h3>
    <p>1149.1-2013 与 1149.6-2015 均已转为 Inactive-Reserved；两个 P 项目为 Active PAR。</p>
    <p>在研 PAR 只能写“修订项目”，不能冒充已发布标准。</p>
  </div>
</div>

<div class="callout warning">行政状态与工业安装基础是两件事。Inactive-Reserved 不等于既有 TAP 或 1149.6 接口立即消失，也不等于历史版本内容失效。</div>

<span class="source">[1] §10.2、§10.3，印刷页 561–585；版本状态见 [2]–[3]</span>

---

<!-- slide: 45 -->
# 从链路层转到核层：外部边沿正常，仍不能证明 SoC 内部可测

<div class="flow">
  <div class="flow-step">板级链路边沿已验证</div>
  <div class="flow-step">但核间互连仍不可见</div>
  <div class="flow-step">核被功能逻辑包围</div>
  <div class="flow-step">需要 TAM 与测试壳</div>
  <div class="flow-step">核内测试内容仍需提供</div>
</div>

<div class="callout question">“外部链路已通过”为什么不能推出“CPU 核和存储器核都可测”？因为前者验证的是封装外边界，后者需要片内隔离、访问和测试模式控制。</div>

<span class="source">[1] §10.3.6–10.4.1，印刷页 585–587</span>

---

<!-- slide: 46 -->
# 不同类型的 SoC 核怎样共享测试资源？

<div class="grid-3">
  <div class="concept"><h3>技术异构</h3><p>逻辑、处理器、存储器和模拟核可能由不同工艺与供应方提供。</p></div>
  <div class="concept"><h3>深埋与层次</h3><p>核被其他逻辑包围，内部还可能继续嵌套子核。</p></div>
  <div class="concept"><h3>IP 保护</h3><p>集成方未必获得完整内部结构，但必须能复用核供应方的测试。</p></div>
  <div class="concept"><h3>核内高速</h3><p>核工作频率可能高于芯片引脚和外部 ATE 可提供的测试时钟。</p></div>
  <div class="concept"><h3>时间与功耗</h3><p>串行测试时间过长，并行测试又可能超过峰值功耗上限。</p></div>
  <div class="concept"><h3>测试自动化</h3><p>需要标准接口、测试计划与调度，而不是只插一根 JTAG 线。</p></div>
</div>

<span class="source">[1] §10.4.1，印刷页 585–587</span>

---

<!-- slide: 47 -->
# IEEE 1500 规定核的测试接口，核内 DFT 由设计方决定

<div class="compare">
  <div class="compare-panel">
    <h3>1500 负责</h3>
    <ul>
      <li>测试壳与核边界接口。</li>
      <li>核隔离与测试模式控制。</li>
      <li>测试信息交换与复用接口。</li>
    </ul>
  </div>
  <div class="compare-panel highlight">
    <h3>供应方与集成方仍需完成</h3>
    <ul>
      <li>核内 ATPG、BIST、扫描或功能测试。</li>
      <li>系统 TAM、调度、时钟和功耗约束。</li>
      <li>板级、UDL 与核间互连的具体测试。</li>
    </ul>
  </div>
</div>

<div class="callout">1500 把“核怎样被接入和隔离”标准化，使核测试更接近可插拔复用；它不把不同核变成同一种内部结构。</div>

<span class="source">[1] §10.4.1，印刷页 587</span>

---

<!-- slide: 48 -->
# 1500 测试壳由串行口、并行口、WIR、WBY 与 WBR 组成

<div class="figure-explainer compact">
  <figure><img src="assets/ch07/core-wrapper.svg" alt="IEEE 1500 TAM 外部运输和含 WSP、WPP、WIR、WBY、WBR 与 Core 的测试壳"></figure>
  <div class="readout">
    <h3>图示说明</h3>
    <ul>
      <li>TAM 是把测试源/汇连接到壳端口的外部运输网络。</li>
      <li>WSP 是必需串行壳端口，WPP 是可选并行壳端口。</li>
      <li>WIR、WBY、WBR 位于壳边界并控制核访问。</li>
    </ul>
    <p>壳定义访问与隔离；核内测试图形仍由供应方提供。</p>
  </div>
</div>

<span class="source">[1] §10.4.2–10.4.3 与图 10.21–10.23，印刷页 587–590</span>

---

<!-- slide: 49 -->
# WSP 的直接控制信号与 1149.1 的 TAP 控制器不是同一个状态机

<table>
<tr><th>信号</th><th>作用</th></tr>
<tr><td>WRCK</td><td>测试壳专用时钟</td></tr>
<tr><td>WRSTN</td><td>复位测试壳并进入正常模式</td></tr>
<tr><td>SelectWIR</td><td>选择指令寄存器或数据寄存器路径</td></tr>
<tr><td>CaptureWR</td><td>使能捕获事件</td></tr>
<tr><td>ShiftWR</td><td>使能移位事件</td></tr>
<tr><td>UpdateWR</td><td>使能更新事件</td></tr>
</table>

<div class="callout">TransferDR 与 AUXCKn 是可选扩展。教材中的 1500-2005 采用直接控制信号，没有在壳内复制一个 16 状态 TAP 控制器。</div>

<span class="source">[1] §10.4.3，印刷页 589–591</span>

---

<!-- slide: 50 -->
# 四种壳模式分别隔离核、隔离外部网络或建立安全状态

<table>
<tr><th>模式</th><th>受控对象</th><th>被观察对象</th></tr>
<tr><td>Normal</td><td>功能路径透明</td><td>核心功能响应</td></tr>
<tr><td>Inward facing</td><td>核功能输入由 WBR 控制</td><td>核功能输出由 WBR 捕获</td></tr>
<tr><td>Outward facing</td><td>壳外网络和 WPO 由 WBR 驱动</td><td>壳外输入和 WPI 被捕获</td></tr>
<tr><td>Safe</td><td>核输入与壳输出置为非危害状态</td><td>避免其他核测试时误动作</td></tr>
</table>

<div class="callout">读测试壳时先问“面向核还是面向外部”。同一组 WBR 单元在不同朝向下的控制端与观察端完全不同。</div>

<span class="source">[1] §10.4.3，印刷页 592</span>

---

<!-- slide: 51 -->
# Shift、Capture、Update、Transfer 与 Apply 组成壳内事件

<div class="timeline">
  <div><strong>Shift</strong><span>沿 WBR 串行路径移动测试位。</span></div>
  <div><strong>Capture</strong><span>把 CFI 或 CFO 当前值装入单元。</span></div>
  <div><strong>Update</strong><span>把移位级数据装入并行更新级。</span></div>
  <div><strong>Transfer</strong><span>为保留多个捕获值或产生连续激励调整数据位置。</span></div>
</div>

<div class="formula">
  <span class="formula-label">Apply</span>
  其他事件之后，测试数据真正作为激励作用于核输入或壳外输出
</div>

<div class="callout warning">Update 和 Transfer 在 1500 中是可选的单元能力。不能假设每个 WBC 都支持相同的五类事件。</div>

<span class="source">[1] §10.4.3，印刷页 592–595</span>

---

<!-- slide: 52 -->
# 1500 指令比 1149.1 更丰富，但核心仍是旁路、外部测试与内部测试

<div class="grid-3">
  <div class="concept">
    <h3>旁路与外部</h3>
    <p>WS_BYPASS 缩短路径；WS_EXTEST 与 WP_EXTEST 面向核间互连和 UDL。</p>
  </div>
  <div class="concept">
    <h3>预装与安全</h3>
    <p>WS_PRELOAD、WP_PRELOAD 先建立安全图形；WS_CLAMP 和 WS_SAFE 控制静默状态。</p>
  </div>
  <div class="concept">
    <h3>内部测试</h3>
    <p>至少需要一种 Wx_INTEST；WS_INTEST_SCAN 可将核内扫描链接入 WBR。</p>
  </div>
</div>

<div class="callout">串行、并行和混合指令以 <code>W&lt;S/P/H&gt;</code> 前缀区分。必须按具体的 1500 版本和器件支持表解释，而不是只看助记符。</div>

<span class="source">[1] §10.4.4，印刷页 597–601</span>

---

<!-- slide: 53 -->
# CTL 分别描述核的测试模式和集成条件

<div class="compare">
  <div class="compare-panel">
    <h3>复用内容</h3>
    <ul>
      <li>信号、图形、时序与宏定义。</li>
      <li>核内扫描链和测试模式。</li>
      <li>故障模型、图形目的与覆盖信息。</li>
    </ul>
  </div>
  <div class="compare-panel highlight">
    <h3>集成时补充</h3>
    <ul>
      <li>壳实例与核端子映射。</li>
      <li>外部 UDL、TAM 与芯片连接。</li>
      <li>最大链长、运行时间和测试功耗约束。</li>
    </ul>
  </div>
</div>

<div class="callout">教材把 CTL 描述为 STIL 的扩展，并用 Environment 与测试模式块组织信息。CTL 是交换语言，不是 ATPG 算法。</div>

<span class="source">[1] §10.4.5，印刷页 601–603</span>

---

<!-- slide: 54 -->
# TAM 的组织方式决定并行度、走线与控制复杂度

<table>
<tr><th>并行 TAM</th><th>优点</th><th>主要代价</th></tr>
<tr><td>多路复用</td><td>同一时刻只让一个核占用线组</td><td>核间互连并行测试能力弱</td></tr>
<tr><td>菊花链</td><td>所有核可共享同一组线，顺序测试</td><td>旁路未测核困难，图形切换时间增加</td></tr>
<tr><td>直接访问</td><td>把可用线宽分配给多个核</td><td>需要布线分配和调度</td></tr>
<tr><td>本地控制</td><td>各核可同时执行测试</td><td>专用控制器和硬件开销大</td></tr>
</table>

<div class="callout warning">并行度提高不必然缩短整个测试计划。峰值功耗、测试顺序、线宽分配和核间互连约束都可能成为上限。</div>

<span class="source">[1] §10.4.6 与图 10.31，印刷页 603–606</span>

---

<!-- slide: 55 -->
# 访问嵌套核时，要逐层设置测试壳

<div class="flow">
  <div class="flow-step">顶层控制器</div>
  <div class="flow-step">选择子核或子层</div>
  <div class="flow-step">分配 TAM 与时钟</div>
  <div class="flow-step">转发测试模式</div>
  <div class="flow-step">捕获并回溯定位</div>
</div>

<div class="compare">
  <div class="compare-panel">
    <h3>扁平化</h3>
    <p>访问路径统一，但测试布线可能与功能布线显著不同，面积和拥塞上升。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>层次化</h3>
    <p>局部控制更强、全局布线更短，但多个控制器和跨层协议必须协同。</p>
  </div>
</div>

<span class="source">[1] §10.4.7，印刷页 606–610</span>

---

<!-- slide: 56 -->
# 1500 相对 1149.1 的关键变化是并行口、直接控制和时序自由度

<table>
<tr><th>维度</th><th>1149.1</th><th>1500</th></tr>
<tr><td>主要对象</td><td>板级数字互连与芯片边界</td><td>嵌入式核边界与复用</td></tr>
<tr><td>并行数据</td><td>基础协议无并行 DR 口</td><td>可选 WPP</td></tr>
<tr><td>控制器</td><td>16 状态 TAPC</td><td>教材版本无内建 TAP 状态机，直接施加 WSC</td></tr>
<tr><td>时序延迟</td><td>Shift、Capture、Update 间存在协议迁移</td><td>直接控制可缩短特定更新到捕获的间隔</td></tr>
<tr><td>必需指令</td><td>BYPASS、SAMPLE、PRELOAD、EXTEST</td><td>WS_BYPASS、WS_EXTEST、至少一种 Wx_INTEST，并按规定预装</td></tr>
</table>

<span class="source">[1] §10.5 与表 10.2，印刷页 610–611</span>

---

<!-- slide: 57 -->
# 版本边界：1500-2005 的细节不能自动等同于 1500-2022

<div class="compare">
  <div class="compare-panel">
    <h3>教材基线</h3>
    <p>[1] 基于 IEEE Std 1500-2005，介绍 WSP、WPP、WIR、WBY、WBR、指令族与 CTL。</p>
    <p>适用于理解“核测试壳＋TAM＋测试信息复用”的架构思想。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>当前标准入口</h3>
    <p>IEEE Std 1500-2022 为 Active Standard。</p>
    <p>具体指令编码、时序规则与 CTL 语法应按 2022 版复核，不能直接照抄 2005 版表格。</p>
  </div>
</div>

<div class="callout warning">本节只采用跨版本相对稳定的标准关系。任何实现或签核结论都必须落到项目采用的精确标准版本。</div>

<span class="source">[1] §10.4，印刷页 587–603；版本边界见 [4]</span>

---

<!-- slide: 58 -->
# 手算：串行 WSP 与 16+16 位 WPP 的理想搬运时间

<div class="compare">
  <div class="compare-panel">
    <h3>已知假设</h3>
    <p>800 个图形；每图形输入 256 bit、输出 256 bit。</p>
    <p>WSP 每方向 1 bit；WPP 为 WPI 16 bit + WPO 16 bit。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>理想周期下界</h3>
    <p><code>T<sub>WSP</sub>≈800×256=204,800</code></p>
    <p><code>T<sub>WPP</sub>≈800×16=12,800</code></p>
  </div>
</div>

<div class="formula">
  <span class="formula-label">加速比</span>
  T<sub>WSP</sub> / T<sub>WPP</sub> = 16
</div>

<div class="callout warning">这里假设输入与输出在两个方向都可重叠搬运，并忽略指令加载、Capture、等待、调度、旁路和测试功耗约束。16 倍是架构下界示例，不是实测结果。</div>

<span class="source">[1] §10.4.2、§10.4.6，印刷页 588–589、603–606；计算为课程推导</span>

---

<!-- slide: 59 -->
# 常见误解：有 1500 壳就自动拥有可复用测试

<div class="misconception">
  <strong>误解：</strong>“核包上 1500 shell 后，系统集成方可以自动生成全部核测试。”
  <br>
  <strong>事实：</strong>壳解决隔离与访问；核供应方仍需提供图形、模式、时序、故障模型与覆盖边界，集成方还需设计 TAM、调度和外部连接。
</div>

<div class="grid-3">
  <div class="concept"><h3>接口正确</h3><p>只证明壳端口和协议关系正确。</p></div>
  <div class="concept"><h3>图形可用</h3><p>要求测试图形在集成环境中满足时序、功耗和数据约束。</p></div>
  <div class="concept"><h3>覆盖成立</h3><p>还要求故障模型、未测项和覆盖口径被明确报告。</p></div>
</div>

<span class="source">[1] §10.4.1、§10.4.5，印刷页 587、601–603</span>

---

<!-- slide: 60 -->
# 课堂练习 2：为一条差分链路和两个核写三层验证计划

<div class="exit-card">
  <h2>限定条件：板级边沿可用 1149.6，SoC 提供 1500 WSP 与 16+16 位 WPP</h2>
  <ol>
    <li>先写 1149.6 的初始化、驱动、捕获与判定对象。</li>
    <li>再说明哪个核用 WSP 串行试跑，哪个核适合 WPP 并行运行。</li>
    <li>用 800 图形、256 bit 输入与 256 bit 输出重算两种时间下界。</li>
    <li>指出 16 倍加速比忽略了哪三项实际成本。</li>
    <li>分别说明 1149.6-2015 和 1500-2022 的版本边界。</li>
  </ol>
</div>

<div class="callout question">下一节课：当访问问题解决后，连续信号的“通过”为什么仍然必须由 LSB、SNR、SNDR、DNL/INL 和测试条件共同定义？</div>

<span class="source">[1] §10.3–10.5，印刷页 579–611</span>

---

<!-- slide: 61 -->
<!-- _class: divider -->
<!-- _header: '' -->

# 第三节课 · 45 分钟

## ADC 终测：把连续信号转换成可检查的参数结果

<p>模拟特性 · 故障分类 · DC/AC 参数 · ADC/DAC 指标 · 1057/1241 · 1149.4</p>

<span class="source">[1] 第 11 章 11.1–11.4，印刷页 619–673</span>

---

<!-- slide: 62 -->
# 案例 3：同一颗 ADC，静态曲线与动态频谱给出不同警告

<div class="storyboard">
  <div class="story-card">
    <span class="scene">混合信号终测</span>
    <blockquote>“一颗 12 位 ADC 的静态码宽检查接近上限，频谱测试的 SNDR 又低于预期。板上的模拟节点没有探针，供应方声称器件仍在规格内。”</blockquote>
    <p class="stakes">任务是重建完整验证流程：参考电压与 LSB、静态误差、动态噪声与失真、采样与激励条件，以及 1149.4 能提供的板级访问边界。</p>
  </div>
  <div class="scene-facts">
    <div class="scene-fact"><strong>已知</strong><span>满量程范围、分辨率、测试频率和板级网络表。</span></div>
    <div class="scene-fact"><strong>未知</strong><span>静态非线性、噪声、失真还是装置条件造成异常。</span></div>
    <div class="scene-fact"><strong>约束</strong><p>不能直接探测内部模拟节点，也不能用单个频谱峰值代替全部规格。</p></div>
  </div>
</div>

<span class="source">教学案例基于 [1] §11.2–11.4 的参数测试范围构造，印刷页 627–673；不代表实测数据</span>

---

<!-- slide: 63 -->
# 参数字段必须同时记录对象、激励、条件、指标与判定阈值

<div class="grid-3">
  <div class="concept">
    <h3>对象</h3>
    <p>ADC、DAC、放大器、滤波器，还是板上模拟互连与无源器件？</p>
  </div>
  <div class="concept">
    <h3>条件</h3>
    <p>供电、共模、负载、温度、采样率、输入幅度、频率和记录长度。</p>
  </div>
  <div class="concept">
    <h3>判据</h3>
    <p>LSB、offset、gain、DNL、INL、SNR、THD、SNDR、ENOB 与允许范围。</p>
  </div>
</div>

<div class="callout warning">“SNDR=68 dB”不构成完整结论。没有满量程定义、输入频率、采样率、窗口和噪声带宽，就无法与其他器件或批次比较。</div>

<span class="source">[1] §11.2.1、§11.3.3–11.3.6，印刷页 627–629、647–658</span>

---

<!-- slide: 64 -->
# ADC 评估板与芯片测试插座

<div class="grid-2" style="display:grid; grid-template-columns:1fr 1fr; gap:24px">
  <figure style="margin:0; text-align:center">
    <img src="assets/ch07/ad4052-board.jpg" alt="ADI AD4052 ADC 评估板" style="display:block; width:100%; height:300px; object-fit:contain">
    <figcaption style="font-size:18px">AD4052 评估板。来源：<a href="https://www.analog.com/media/en/technical-documentation/user-guides/eval-ad4050-ad4052-ug-2222.pdf#page=1">Analog Devices，UG-2222，图 1</a>。</figcaption>
  </figure>
  <figure style="margin:0; text-align:center">
    <img src="assets/ch07/ti-adc-test-socket.jpg" alt="TI ADC12DJ3200QML-SP 装在开盖测试插座中" style="display:block; width:100%; height:300px; object-fit:contain">
    <figcaption style="font-size:18px">辐照表征中使用的 ADC 与开盖插座。来源：<a href="https://www.ti.com/lit/rr/slay056/slay056.pdf#page=2">Texas Instruments，SLAY056，图 3</a>。</figcaption>
  </figure>
</div>

<div class="callout question">在左图找模拟输入接口，在右图指出被测芯片和测试插座。</div>

---

<!-- slide: 65 -->
# 模拟、混合与数字信号的差别首先是时间、幅度和分辨率的离散性

<div class="grid-3">
  <div class="concept">
    <h3>模拟</h3>
    <p>时间和幅度连续。需要同时关心幅度、斜率、过冲、建立时间、带宽和相位。</p>
  </div>
  <div class="concept">
    <h3>混合信号</h3>
    <p>在时间和幅度上离散，但幅度分辨率通常远高于普通二值数字信号。</p>
  </div>
  <div class="concept">
    <h3>数字</h3>
    <p>主要在离散时刻判断逻辑高、逻辑低及边沿时序。</p>
  </div>
</div>

<div class="callout">把模拟波形强行压缩成 0/1，会丢掉判断模拟规格所需的连续量信息；但保留整段波形也不等于已经定义判据。</div>

<span class="source">[1] §11.1 与图 11.1–11.2，印刷页 619–621</span>

---

<!-- slide: 66 -->
# 模拟电路为什么难测？

<div class="grid-3">
  <div class="concept"><h3>连续信号</h3><p>规格覆盖波形形状与参数，不只覆盖逻辑值。</p></div>
  <div class="concept"><h3>电路种类多</h3><p>放大器、滤波器、稳压器、混频器和 RF 模块目标各异。</p></div>
  <div class="concept"><h3>全局非线性</h3><p>大信号模型非线性，只在小工作范围可近似线性。</p></div>
  <div class="concept"><h3>反馈歧义</h3><p>反馈环路异常可能来自前向增益、反馈网络或负载。</p></div>
  <div class="concept"><h3>因果复杂</h3><p>一个器件偏差影响多个规格，一个规格又可由多种偏差导致。</p></div>
  <div class="concept"><h3>模型与仪器</h3><p>缺少通用故障模型，且时域、频域测量需要不同精密仪器。</p></div>
</div>

<span class="source">[1] §11.1.1，印刷页 620–623</span>

---

<!-- slide: 67 -->
# 制造缺陷、工艺偏差与老化怎样影响电路？

<div class="timeline">
  <div><strong>材料缺陷</strong><span>裂纹、晶体不完整、表面杂质、离子迁移。</span></div>
  <div><strong>工艺偏差</strong><span>氧化层厚度、迁移率、掺杂、扩散深度、介质常数、金属电阻。</span></div>
  <div><strong>时间相关</strong><span>介质击穿、电迁移等随时间演化的机制。</span></div>
  <div><strong>封装</strong><span>接触退化、密封泄漏等封装相关失效。</span></div>
</div>

<div class="callout warning">这些是物理与工艺类别，不是能直接交给 ATPG 的逻辑故障。将它们映射成参数或偏差模型必须说明尺寸、位置、观测规格与统计条件。</div>

<span class="source">[1] §11.1.2，印刷页 623–624</span>

---

<!-- slide: 68 -->
# 硬故障改变拓扑，软故障改变器件或整体规格

<div class="compare">
  <div class="compare-panel">
    <h3>硬故障</h3>
    <ul>
      <li>开路。</li>
      <li>短路。</li>
      <li>多余器件。</li>
      <li>缺失器件。</li>
    </ul>
    <p>通常需要修改电路图才能仿真，严重时导致灾难性失效。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>软故障</h3>
    <p><strong>参数故障：</strong>器件参数改变，例如有效沟道长度或偏置电流。</p>
    <p><strong>偏差故障：</strong>整体规格改变，例如增益、带宽或失调。</p>
  </div>
</div>

<div class="callout">低层模块的偏差故障可以作为更高层模块的参数故障继续传播，形成层次化故障推断。</div>

<span class="source">[1] §11.1.2.1–11.1.2.2，印刷页 625–626</span>

---

<!-- slide: 69 -->
# 阻性开短路也可能表现为参数偏差

<div class="flow">
  <div class="flow-step">微小参数变化</div>
  <div class="flow-step">偏差故障</div>
  <div class="flow-step">阻性短路 / 开路</div>
  <div class="flow-step">明显拓扑效应</div>
  <div class="flow-step">硬故障或系统失效</div>
</div>

<div class="callout warning">教材给出“十倍阻值”的启发式：小于无故障节点阻值约十分之一视为阻性短路，大于约十倍视为阻性开路，中间可作为参数故障语境。该阈值是建模规则，不是所有工艺和电路的安全边界。</div>

<div class="callout">技术报告必须记录故障位置、阻值、工作点和被观察规格，不能只写“短路”或“开路”。</div>

<span class="source">[1] §11.1.2.2，印刷页 626</span>

---

<!-- slide: 70 -->
# 模拟测试有两条路线：逐项规格与波形相关

<div class="compare">
  <div class="compare-panel">
    <h3>Specification-oriented</h3>
    <p>按数据手册逐项测规格，判据直接，但装置多、流程长，更常用于实验室表征。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>Waveform-oriented</h3>
    <p>测量响应波形的少数关键点，用这些点与多个规格的相关性做快速判定。</p>
    <p>更适合在充分相关后用于生产测试。</p>
  </div>
</div>

<div class="formula">
  <span class="formula-label">核心要求</span>
  每个波形测试点至少与一个明确规格相关，并说明相关是模型、仿真还是芯片相关性依据
</div>

<span class="source">[1] §11.2.1，印刷页 627–629</span>

---

<!-- slide: 71 -->
# 正弦、阶跃、斜坡等激励分别测什么？

<table>
<tr><th>激励</th><th>主要观察</th><th>适合的规格</th></tr>
<tr><td>正弦</td><td>基波、谐波、噪声、幅度与相位</td><td>频响、THD、SNR、SNDR</td></tr>
<tr><td>阶跃</td><td>斜率、过冲、建立时间、阻尼</td><td>时域瞬态与大信号行为</td></tr>
<tr><td>慢斜坡</td><td>ADC 码箱计数与转换电平</td><td>offset、gain、DNL、INL</td></tr>
<tr><td>三角</td><td>较高频动态响应</td><td>高阶系统动态行为</td></tr>
<tr><td>chirp / 多音</td><td>频率响应与互调分量</td><td>带宽、滤波与通信非线性</td></tr>
</table>

<span class="source">[1] §11.2.1–11.2.2，印刷页 628–631</span>

---

<!-- slide: 72 -->
# 如何读时域响应图：先标激励，再把采样点映射到规格

<div class="timeline">
  <div><strong>DC 偏置 / 失调</strong><span>稳定平台或初始电平可提供偏置和输入失调信息。</span></div>
  <div><strong>斜率 / 阻尼</strong><span>上升段与振铃形状关联摆率和阻尼因子。</span></div>
  <div><strong>过冲 / 带宽</strong><span>峰值和上升时间关联过冲与频率响应。</span></div>
  <div><strong>建立 / 增益</strong><span>后段收敛时间和最终幅度关联建立时间与直流增益。</span></div>
</div>

<div class="callout warning">若图中只标“看起来正常”，没有采样点、时间窗、阈值或对应规格，这张波形就不能作为可检查的测试结果。</div>

<span class="source">[1] §11.2.1 与图 11.8、表 11.1，印刷页 627–629</span>

---

<!-- slide: 73 -->
# 测量直流参数时，要计入测试装置的误差

<div class="grid-2">
  <div class="concept">
    <h3>常见直流对象</h3>
    <p>额定输出、输入失调电压与电流、输入输出阻抗、共模范围、电源灵敏度、开环增益和单位增益带宽。</p>
  </div>
  <div class="concept">
    <h3>运放一阶关系</h3>
    <p><code>f<sub>t</sub> = A<sub>o</sub> · f<sub>3dB</sub></code></p>
    <p><code>V<sub>i</sub> ≤ SR / (2π f<sub>t</sub>)</code></p>
  </div>
</div>

<div class="callout">开环增益测量常利用高灵敏分压提升测量分辨力；但探针、寄生、负载和反馈网络也会改变被测工作点。</div>

<span class="source">[1] §11.2.3，印刷页 631–635</span>

---

<!-- slide: 74 -->
# AC 参数把信号分解为基波、谐波与噪声

<div class="formula">
  <span class="formula-label">基本功率比</span>
  SNR = 10log(F² / ΣN<sub>i</sub>²)
  &nbsp;&nbsp;|&nbsp;&nbsp;
  SNDR = 10log[F² / (ΣH<sub>i</sub>² + ΣN<sub>i</sub>²)]
</div>

<div class="grid-3">
  <div class="concept"><h3>SNR</h3><p>只比较基波与噪声，排除已列出的谐波项。</p></div>
  <div class="concept"><h3>Harmonics</h3><p>削顶、饱和、交越失真和差分路径失配形成谐波。</p></div>
  <div class="concept"><h3>SNDR</h3><p>噪声与谐波共同进入分母，更适合描述实际可分辨信号质量。</p></div>
</div>

<div class="callout warning">教材式(11.12)把 THD 写成基波功率与谐波功率之比。行业报告也可能采用“谐波/基波”口径，因此必须写明分子分母；不能只写一个未加定义的 dB 数。</div>

<span class="source">[1] §11.2.4.3，印刷页 639–641</span>

---

<!-- slide: 75 -->
# 双音激励下，三阶互调产物落在基波附近

<div class="formula">
  <span class="formula-label">双音激励</span>
  v(t) = A<sub>1</sub>sin(2πf<sub>1</sub>t) + A<sub>2</sub>sin(2πf<sub>2</sub>t)
</div>

<div class="flow">
  <div class="flow-step">f₁ 与 f₂ 基波</div>
  <div class="flow-step">2f₁ − f₂</div>
  <div class="flow-step">2f₂ − f₁</div>
  <div class="flow-step">谐波与高阶组合</div>
  <div class="flow-step">邻带干扰</div>
</div>

<div class="callout">三次互调项最靠近基波，滤除难度高。读频谱时必须区分谐波、互调与噪声，否则同一个“杂散”结论会指向错误机制。</div>

<span class="source">[1] §11.2.4.4，印刷页 641</span>

---

<!-- slide: 76 -->
# 混合信号通路把每一级误差带到转换器输入

<div class="figure-explainer compact">
  <figure><img src="assets/ch07/mixed-signal-chain.svg" alt="增益、滤波、多路选择、采样保持、ADC 和数字处理组成的混合信号链"></figure>
  <div class="readout">
    <h3>图示说明</h3>
    <ul>
      <li>每一级都可能贡献增益、噪声、非线性或时序误差。</li>
      <li>S/H 的孔径抖动和 droop 会进入最终频谱。</li>
      <li>ADC 指标必须在明确探测点和负载条件下解释。</li>
    </ul>
    <p>前端已削顶时，ADC 的 THD 可能只是报告前级失真。</p>
  </div>
</div>

<span class="source">[1] §11.3.2，印刷页 644–646</span>

---

<!-- slide: 77 -->
# 由满量程和位数计算 ADC 的 1 LSB

<div class="formula">
  <span class="formula-label">教材定义</span>
  LSB = V<sub>PP</sub> / (2<sup>n</sup> − 1)
</div>

<div class="grid-3">
  <div class="metric"><strong>V<sub>PP</sub></strong><h3>转换范围</h3><p>输入从最低码到最高码覆盖的电压范围。</p></div>
  <div class="metric"><strong>n</strong><h3>位数</h3><p>输出码位数，描述名义分辨等级。</p></div>
  <div class="metric"><strong>±0.5 LSB</strong><h3>量化误差</h3><p>理想均匀量化时，最近码的量化误差界限。</p></div>
</div>

<div class="callout warning">教材后文推导理想 SNR 时采用 <code>q=2V<sub>A</sub>/2<sup>n</sup></code> 的满幅正弦模型，而 LSB 定义使用 <code>2<sup>n</sup>−1</code>。报告必须说明采用的满量程与量化步长约定。</div>

<span class="source">[1] §11.3.1，印刷页 642–643</span>

---

<!-- slide: 78 -->
# 理想满幅正弦量化的 SNR 只由位数决定

<div class="formula">
  <span class="formula-label">教材理论结果</span>
  SNR<sub>ideal</sub> = 6.02n + 1.76 dB
</div>

<div class="grid-3">
  <div class="concept"><h3>信号功率</h3><p>满幅正弦的均方功率为 <code>V<sub>A</sub><sup>2</sup>/2</code>。</p></div>
  <div class="concept"><h3>量化噪声</h3><p>把误差近似为幅度 <code>0.5q</code> 的锯齿或三角波，得到 <code>q<sup>2</sup>/12</code>。</p></div>
  <div class="concept"><h3>适用前提</h3><p>理想均匀量化、满幅正弦、误差模型成立，忽略电路噪声与失真。</p></div>
</div>

<div class="callout">这个公式是位数上限基准，不是芯片数据手册中的保证 SNR。实际 SNDR 还受采样抖动、热噪声、非线性、电源噪声和测试装置影响。</div>

<span class="source">[1] §11.3.1，印刷页 643–644</span>

---

<!-- slide: 79 -->
# 手算：12 位、2.048 V 满量程 ADC 的 LSB、SNR 与 ENOB

<div class="compare">
  <div class="compare-panel">
    <h3>已知条件</h3>
    <p><code>V<sub>PP</sub>=2.048 V</code>，<code>n=12</code>。</p>
    <p>假设测试报告给出 <code>SNDR=68.2 dB</code>，这是教学数值。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>计算</h3>
    <p><code>LSB=2.048/(2<sup>12</sup>−1)≈0.500 mV</code></p>
    <p><code>SNR<sub>ideal</sub>=6.02×12+1.76≈74.00 dB</code></p>
  </div>
</div>

<div class="formula">
  <span class="formula-label">有效位数</span>
  ENOB = (68.2 − 1.76) / 6.02 ≈ 11.04 bit
</div>

<div class="callout">该结果表示给定 SNDR 口径下约损失 0.96 个理想位级的动态分辨能力，不代表某个模拟器件或版图位置已经被定位。</div>

<span class="source">[1] §11.3.1、§11.3.3，印刷页 642–644、652；计算为课程构造</span>

---

<!-- slide: 80 -->
# 怎样区分失调、增益误差、DNL 与 INL？

<div class="figure-explainer compact">
  <figure><img src="assets/ch07/adc-metrics.svg" alt="ADC 静态转移曲线与动态频谱指标"></figure>
  <div class="readout">
    <h3>图示说明</h3>
    <ul>
      <li>Offset 与 Gain 描述整体平移和斜率。</li>
      <li>DNL 看局部码宽，INL 看相对参考线的累计弯曲。</li>
      <li>SNR、THD、SNDR 和 ENOB 描述动态响应。</li>
    </ul>
    <p>静态与动态指标回答不同误差，不能互相替代。</p>
  </div>
</div>

<span class="source">[1] §11.3.3，印刷页 647–652</span>

---

<!-- slide: 81 -->
# 手算 DNL：码宽偏离 1 LSB 多少

<div class="compare">
  <div class="compare-panel">
    <h3>给定转换电平</h3>
    <p>以 LSB 为单位：</p>
    <p><code>T<sub>1</sub>=1.0, T<sub>2</sub>=2.8, T<sub>3</sub>=4.0</code></p>
  </div>
  <div class="compare-panel highlight">
    <h3>先算码宽</h3>
    <p><code>W<sub>1</sub>=2.8−1.0=1.8 LSB</code></p>
    <p><code>W<sub>2</sub>=4.0−2.8=1.2 LSB</code></p>
  </div>
</div>

<div class="formula">
  <span class="formula-label">DNL 定义</span>
  DNL<sub>k</sub> = W<sub>k</sub> / 1 LSB − 1
  &nbsp;&nbsp;⇒&nbsp;&nbsp;
  DNL<sub>1</sub>=+0.8, DNL<sub>2</sub>=+0.2 LSB
</div>

<div class="callout warning">DNL 是局部码宽偏差，INL 是相对所选参考线的累计偏差。只报告最大 DNL 不能替代 INL，也不能替代动态 SNDR。</div>

<span class="source">[1] §11.3.3–11.3.5，印刷页 648–650、656–657；数值为课程构造</span>

---

<!-- slide: 82 -->
# 匀速斜坡输入时，码宽越大，计数越多

<div class="flow">
  <div class="flow-step">施加慢速满量程斜坡</div>
  <div class="flow-step">记录每个输出码出现次数</div>
  <div class="flow-step">码箱计数反比于局部斜率</div>
  <div class="flow-step">由计数估计码宽</div>
  <div class="flow-step">计算 DNL / INL</div>
</div>

<div class="grid-3">
  <div class="concept"><h3>理想</h3><p>所有码宽接近 1 LSB，均匀斜坡下码箱计数近似相等。</p></div>
  <div class="concept"><h3>Gain error</h3><p>纯线性增益误差使内部码箱仍近似等高，主要改变边界码和超出输入范围的计数；内部非均匀更指向局部 DNL。</p></div>
  <div class="concept"><h3>Offset</h3><p>整体平移会改变边界码的计数分布。</p></div>
</div>

<span class="source">[1] §11.3.5，印刷页 654–658</span>

---

<!-- slide: 83 -->
# IEEE 1057 提供码箱与测试术语，但教材版本是 1994

<div class="compare">
  <div class="compare-panel">
    <h3>教材使用</h3>
    <p>[1] 以 IEEE 1057-1994 组织波形记录器术语、码箱、静态转换电平、正弦拟合和频域测试。</p>
    <p>教材概括该版本覆盖 39 项规格和 17 类测试方法。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>边界</h3>
    <p>这些术语适合建立 ADC 术语体系，但不能把 1994 版条款当成当前规范。</p>
    <p>记录长度、噪声和激励纯度会改变估计不确定度。</p>
  </div>
</div>

<div class="callout warning">“39 项 / 17 类”是对教材所讲 1994 版的概述，不是对所有现行标准版本的永久描述。</div>

<span class="source">[1] §11.3.4–11.3.6，印刷页 652–658；历史版本见 [5]</span>

---

<!-- slide: 84 -->
# 标准范围要分清：1057 面向波形记录器，ADC 专用术语现由 1241 承担

<div class="compare">
  <div class="compare-panel">
    <h3>IEEE 1057</h3>
    <p>当前已核验版本为 IEEE 1057-2017，Active Standard，对象是电子数字化波形记录器、波形分析仪和数字示波器。</p>
    <p>可提供采样记录与波形分析术语。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>IEEE 1241</h3>
    <p>当前已核验版本为 IEEE 1241-2023，Active Standard，专门给出 ADC 术语和测试方法。</p>
    <p>ADC 的 DNL、INL、SNDR、ENOB 报告应优先核对这一标准入口。</p>
  </div>
</div>

<div class="callout warning">教材把 1057 作为 ADC 测试入口是 2006 年的教学路径；现代课程必须同时核验 1057 与 1241 的范围差异。</div>

<span class="source">[1] §11.3.4，印刷页 652–654；当前范围边界见 [6]–[7]</span>

---

<!-- slide: 85 -->
# IEEE 1149.4 把数字边界扫描思想扩到模拟边界模块和测试总线

<div class="flow">
  <div class="flow-step">AT1 / AT2 外部模拟端口</div>
  <div class="flow-step">TBIC 接口切换</div>
  <div class="flow-step">AB1 / AB2 内部模拟总线</div>
  <div class="flow-step">ABM 模拟边界模块</div>
  <div class="flow-step">模拟引脚与核心</div>
</div>

<div class="grid-3">
  <div class="concept"><h3>ABM</h3><p>连接引脚、内部核、测试总线、VH/VL、VG 与比较器。</p></div>
  <div class="concept"><h3>CD 开关</h3><p>互连测试时断开模拟核心，避免内部电路干扰外部网络。</p></div>
  <div class="concept"><h3>比较器</h3><p>把引脚电压与阈值 VTH 比较，形成可扫描的 1 位判据。</p></div>
</div>

<span class="source">[1] §11.4.1–11.4.2 与图 11.44–11.46，印刷页 659–664</span>

---

<!-- slide: 86 -->
# 如何读 1149.4 开短路测试：H→L→H 是为了证明驱动真的连接

<div class="figure-explainer compact">
  <figure><img src="assets/ch07/mixed-signal-bus.svg" alt="源 ABM 驱动、被测互连和目标 ABM 比较的 IEEE 1149.4 开短路流程"></figure>
  <div class="readout">
    <h3>图示说明</h3>
    <ul>
      <li>源 ABM 在源引脚驱动 VH、VL、VH。</li>
      <li>目标 ABM 对目标引脚与 VTH 比较并捕获结果。</li>
      <li>H→L→H 证明两端真实连接，而不只是测到单一稳态。</li>
    </ul>
    <p>该 1 位判据不能替代完整传输函数测量。</p>
  </div>
</div>

<span class="source">[1] §11.4.4.1 与图 11.48，印刷页 666–667</span>

---

<!-- slide: 87 -->
# 扩展互连测量把无源器件看成一个复阻抗

<div class="formula">
  <span class="formula-label">基本测量目标</span>
  Z<sub>DUT</sub>(s) = V<sub>DUT</sub>(s) / I<sub>DUT</sub>(s)
</div>

<div class="grid-3">
  <div class="concept"><h3>首选施加电流、测量电压</h3><p>高输出阻抗电流源与高输入阻抗电压表可以减少通路衰减。</p></div>
  <div class="concept"><h3>不能忽略寄生</h3><p>AT/AB 总线、开关和探针寄生会进入串并联误差网络。</p></div>
  <div class="concept"><h3>先校准</h3><p>CMOS 开关电阻可远大于理想导线，测量前必须校准测试通道。</p></div>
</div>

<div class="callout">1149.4 提供的是标准化访问路径。最终阻抗结论仍取决于校准模型、激励频率、寄生和器件工作条件。</div>

<span class="source">[1] §11.4.4.2，印刷页 667–671</span>

---

<!-- slide: 88 -->
# 怎样根据静态和动态测试结果判定 ADC 是否合格？

<div class="grid-3">
  <div class="concept">
    <h3>“SNDR 足够就是好 ADC”</h3>
    <p>静态 DNL/INL、输入范围、采样保持建立、抖动和输出负载仍可能不合格。</p>
  </div>
  <div class="concept">
    <h3>“DNL 合格就没有缺失码”</h3>
    <p>需明确 DNL 定义、测试覆盖码和记录长度；不同标准与报告口径可能不同。</p>
  </div>
  <div class="concept">
    <h3>“1149.4 可以观察所有模拟节点”</h3>
    <p>内部测试是可选能力，受总线寄生、信号质量和测试结构成本限制。</p>
  </div>
</div>

<div class="misconception">
  <strong>误解：</strong>“一个有源测试序列或一个标准编号能直接迁移到所有器件。”
  <br>
  <strong>边界：</strong>教材中的 1149.4-1999 是架构基线，当前已核验版本为 1149.4-2024；1057-1994 是教材历史版本，ADC 专用术语还要另核对 IEEE 1241-2023。
</div>

<span class="source">[1] §11.1、§11.3.4、§11.4，印刷页 619–623、652–664；版本边界见 [6]–[9]</span>

---

<!-- slide: 89 -->
# 课堂练习 3：为 ADC 终测建立测试记录表

<div class="exit-card">
  <h2>已知 V<sub>PP</sub>=2.048 V、n=12、SNDR=68.2 dB</h2>
  <ol>
    <li>计算 LSB、理想 SNR 与 ENOB，并写出各自假设。</li>
    <li>给出两个转换电平，计算对应 DNL；说明 INL 为何不能由这两个数直接替代。</li>
    <li>分别写出静态直方图与动态频谱所需激励、条件和判据。</li>
    <li>如果板级只能使用 1149.4，列出一项可获得的测量和一项仍不可获得的信息。</li>
    <li>为 1057、1241 与 1149.4 各写一个精确版本号，并标出未核验项。</li>
  </ol>
</div>

<div class="callout question">填写记录时，写明从哪里施加激励、在哪里读取响应，以及按什么阈值判定。</div>

<span class="source">[1] §11.3–11.4，印刷页 642–673；标准版本见 [5]–[9]</span>

---

<!-- slide: 90 -->
<!-- _class: dense -->
# 本章结论与参考文献

<div class="grid-3">
  <div class="concept"><h3>板级</h3><p>1149.1 提供边界访问；结论必须同时依赖链拓扑、驱动/捕获序列和故障表。</p></div>
  <div class="concept"><h3>核级</h3><p>1149.6 处理高速差分边沿；1500 处理核隔离与访问，但不提供核内测试内容。</p></div>
  <div class="concept"><h3>模拟</h3><p>连续信号用参数与频谱判据；ADC 数值必须连同激励、条件、标准版本与不确定度报告。</p></div>
</div>

<div class="small two-column">
<p>[1] L.-T. Wang, C.-W. Wu, and X. Wen, Eds., <em>VLSI Test Principles and Architectures: Design for Testability</em>. Morgan Kaufmann, 2006, Chapters 10–11.</p>
<p>[2] IEEE, <em>IEEE Standard for Test Access Port and Boundary-Scan Architecture</em>, IEEE Std 1149.1-2013; Inactive-Reserved 2024-03-21; P1149.1 Active PAR. <https://standards.ieee.org/ieee/1149.1/4484/></p>
<p>[3] IEEE, <em>IEEE Standard for Boundary-Scan Testing of Advanced Digital Networks</em>, IEEE Std 1149.6-2015; Inactive-Reserved 2026-03-26; P1149.6 Active PAR. <https://standards.ieee.org/ieee/1149.6/4706/></p>
<p>[4] IEEE, <em>IEEE Standard Testability Method for Embedded Core-based Integrated Circuits</em>, IEEE Std 1500-2022; Active Standard. <https://standards.ieee.org/ieee/1500/7704/></p>
<p>[5] IEEE, <em>IEEE Standard for Digitizing Waveform Recorders</em>, IEEE Std 1057-1994; historical version used by [1].</p>
<p>[6] IEEE, <em>IEEE Standard for Digitizing Waveform Recorders</em>, IEEE Std 1057-2017; Active Standard.</p>
<p>[7] IEEE, <em>IEEE Standard for Terminology and Test Methods for Analog-to-Digital Converters</em>, IEEE Std 1241-2023; Active Standard. <https://standards.ieee.org/ieee/1241/6797/></p>
<p>[8] IEEE, <em>IEEE Standard for a Mixed-Signal Test Bus</em>, IEEE Std 1149.4-2024; Active Standard. <https://standards.ieee.org/ieee/1149.4/10427/></p>
<p>[9] IEEE, <em>IEEE Standard for a Mixed-Signal Test Bus</em>, IEEE Std 1149.4-2010; Inactive-Reserved and superseded by 1149.4-2024. <https://standards.ieee.org/ieee/1149.4/4022/></p>
</div>

<span class="source">教材页码口径：[1] 第 10 章 557–611，第 11 章 619–673；标准状态核验日期 2026-11-29</span>
