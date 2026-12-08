---
marp: true
theme: vlsi-testing
paginate: true
size: 16:9
header: '超大规模集成电路测试基础'
footer: '第 8 章 · 纳米测试议题与高速接口'
---

<!-- _class: lead -->
<!-- _header: '' -->
<!-- _footer: '' -->

# 纳米测试议题与高速接口

## 当逻辑故障模型不足以描述速度、物理耦合与异质器件

<div class="tag-row">
  <span class="tag">延迟与完整性</span>
  <span class="tag">异质对象</span>
  <span class="tag">可观测响应</span>
  <span class="tag">2006 基线</span>
  <span class="tag">现代标准</span>
</div>

<p class="small">3 × 45 分钟纯理论课堂 · 三个工程案例 · [1] 第 12 章</p>

<span class="source">历史依据：[1] 第 12 章，印刷页 679–738</span>

---

# 三个工程问题：同一个“失败”，三种不同的信息缺口

<div class="three-questions">
  <div>
    <span class="number">01</span>
    <h3>速度窗口</h3>
    <p>教学样片低频通过、目标频率失败，固定型覆盖率却很高。怎样证明问题属于延迟，而不是噪声、变异或软错误？</p>
  </div>
  <div>
    <span class="number">02</span>
    <h3>异质样机</h3>
    <p>FPGA、MEMS、SerDes 与 RF 同在一块首件板上。直流连通都正常，系统验收失败，先测哪一个对象？</p>
  </div>
  <div>
    <span class="number">03</span>
    <h3>堆叠封装</h3>
    <p>供应方声称裸片“已知合格”，封装后仍失败；IJTAG、在役监视和 AI 诊断各能提供哪些信息？</p>
  </div>
</div>

<div class="callout warning">三个案例都是用于课堂推理的构造情景，不是芯片实测、良率统计或产品结论。</div>

---

<!-- _class: divider -->
<!-- _header: '' -->

# 第一节课 · 45 分钟

## 速度窗口：低频通过、目标频率失败，先怀疑什么

<p>从固定型模型之外出发，建立延迟、完整性、变异与软错误的结论限制。</p>

---

# 案例 1：目标频率失败，但报表说固定型覆盖很高

<div class="storyboard">
  <div class="story-card">
    <span class="scene">全速测试表征</span>
    <blockquote>“同一批教学样片在低速功能测试通过；升到目标时钟后出现间歇失败。供应商要求立刻归因于工艺变异，设计团队怀疑测试图形不够激进。”</blockquote>
    <p class="stakes">你只有有限的重跑次数，必须把相互竞争的假设变成可区分实验。</p>
  </div>
  <div class="scene-facts">
    <div class="scene-fact"><strong>已知</strong><span>固定型测试通过；失败只在较高时钟或特定活动模式下出现。</span></div>
    <div class="scene-fact"><strong>未知</strong><span>是单门慢故障、分布式路径延迟、供电噪声，还是瞬态软错误。</span></div>
    <div class="scene-fact"><strong>约束</strong><span>不能把“更慢也能过”当成无害；也不能把一次失败直接称为物理根因。</span></div>
  </div>
</div>

---

# 固定型覆盖率回答的是逻辑值，不是到达时间

<div class="flow">
  <div class="flow-step">固定型模型</div>
  <div class="flow-step">激活节点并传播错误值</div>
  <div class="flow-step">在较慢采样时刻观察</div>
  <div class="flow-step">得到一个静态 0 / 1 判据</div>
</div>

<div class="grid-2">
  <div class="concept">
    <h3>它能证明</h3>
    <p>在所建模故障和测试条件下，错误逻辑值能够传到输出。</p>
  </div>
  <div class="concept">
    <h3>它不能证明</h3>
    <p>所有被敏化路径都能在目标时钟周期内稳定，也不覆盖分布式小延迟和波形完整性问题。</p>
  </div>
</div>

<div class="callout warning">固定型覆盖率很高，只能排除该模型下的一部分缺陷；不能单独签核 at-speed 行为。</div>

<span class="source">[1] 12.2 节，印刷页 685–690</span>

---

# 图示：三个延迟故障模型与统计时序框架

<div class="figure-explainer compact">
  <figure><img src="assets/ch08/delay-model-scope.svg" alt="Transition、gate-delay、path-delay 三个故障模型，以及独立的统计时序分析框架"></figure>
  <div class="readout">
    <h3>图示说明</h3>
    <ul>
      <li>Transition 把缺陷近似成端点的大迟到。</li>
      <li>Gate-delay 引入局部延迟增量与裕量。</li>
      <li>Path-delay 规定整条路径时限；统计时序用于选择和评估风险。</li>
    </ul>
    <p>统计时序是分析框架，不是第四种故障模型。</p>
  </div>
</div>

<span class="source">[1] 12.2.2 节，印刷页 687–692</span>

---

# Transition fault 把缺陷近似为“大迟到”

<div class="definition-box">
  <span class="term">Gross-delay model</span>
  <strong>每个门考虑 slow-to-rise 与 slow-to-fall</strong>
  <p>先施加 <code>v1</code> 初始化，再用 <code>v2</code> 激活跳变并敏化到输出。模型假设增量大到无论经过哪条可传播路径都应被看见。</p>
</div>

<div class="grid-2">
  <div class="concept">
    <h3>优点</h3>
    <p>故障数与门数近似线性；可以改造固定型 ATPG 和故障仿真流程。</p>
  </div>
  <div class="concept">
    <h3>盲点</h3>
    <p>短路径有较大裕量，小延迟可能仍按时到达；多门小缺陷累积也不在模型内。</p>
  </div>
</div>

<span class="source">[1] 12.2.2 节，印刷页 687–688</span>

---

# Gate-delay fault 把延迟大小与路径裕量放进判据

<div class="formula">
  <span class="formula-label">一阶可检测条件</span>
  Δd<sub>defect</sub> &gt; slack<sub>sensitized path</sub>
</div>

<div class="grid-3">
  <div class="concept"><h3>对象</h3><p>仍假设异常集中在单个门，但允许指定延迟增量。</p></div>
  <div class="concept"><h3>时间</h3><p>必须知道路径名义延迟、捕获周期与用于判定的有效裕量。</p></div>
  <div class="concept"><h3>结论</h3><p>同一缺陷长路径可检出、短路径可逃逸；检测阈值随测试路径改变。</p></div>
</div>

<div class="callout warning">公式是一阶判据。噪声、串扰、时钟不确定度、hazard 与测量分辨率都要并入有效裕量，不能只用名义延迟相减。</div>

<span class="source">[1] 12.2.2 节，印刷页 688–690</span>

---

# Path-delay fault 直接规定“整条路径不得超过时限”

<div class="grid-2">
  <div class="concept">
    <h3>路径规格</h3>
    <p>有序门与互连集合，加上起点处要施加的上升或下降跳变。</p>
  </div>
  <div class="concept">
    <h3>检测条件</h3>
    <p>跳变沿目标路径传播，并在规定捕获时刻前到达终点存储单元或主输出。</p>
  </div>
  <div class="concept">
    <h3>适合</h3>
    <p>分布式小延迟、关键路径签核，以及需要解释累积时序风险的对象。</p>
  </div>
  <div class="concept">
    <h3>代价</h3>
    <p>路径数可能随门数指数增长；只能选择长路径、阈值路径或统计关键路径。</p>
  </div>
</div>

<span class="source">[1] 12.2.2 节，印刷页 688–690</span>

---

# 图示：at-speed 测试必须同时安排“跳变”和“捕获”

<div class="figure-explainer compact">
  <figure><img src="assets/ch08/at-speed-waveform.svg" alt="两向量 at-speed 测试的初始化、发射和捕获窗口"></figure>
  <div class="readout">
    <h3>图示说明</h3>
    <ul>
      <li>v1 建立初值，v2 激活跳变并敏化路径。</li>
      <li>捕获沿到发射沿的间隔就是功能时钟周期。</li>
      <li>响应必须与无故障模型在同一模式比较。</li>
    </ul>
    <p>捕获窗口由时钟路径和屏蔽条件共同决定。</p>
  </div>
</div>

<span class="source">[1] 12.2.1 节，印刷页 686–687</span>

---

# Launch-on-capture 与 launch-on-shift 改变的是第二向量来源

<div class="compare">
  <div class="compare-panel">
    <h3>Launch-on-capture · LOC</h3>
    <ul>
      <li>v1 先进入扫描链并更新功能状态。</li>
      <li>第二向量由捕获模式下的组合逻辑次态产生。</li>
      <li>不需要额外移一位就能发射，但第二向量受设计约束。</li>
    </ul>
  </div>
  <div class="compare-panel highlight">
    <h3>Launch-on-shift · LOS</h3>
    <ul>
      <li>施加上一向量后，再移一位形成 v2。</li>
      <li>扫描使能或时钟路径的时序本身成为测试条件。</li>
      <li>需要严格控制移位与捕获边界，不能把扫描时钟误当功能时钟。</li>
    </ul>
  </div>
</div>

<div class="callout warning">两种方法都可形成两向量，但可生成的 v2、时钟路径风险和 ATPG 约束不同；不能只写“做了 at-speed”。</div>

<span class="source">[1] 12.2.1 节，印刷页 687</span>

---

# 用裕量把“能否看见”写成可检查的不等式

<div class="formula">
  <span class="formula-label">Setup 侧一阶预算</span>
  slack = T<sub>capture</sub> − T<sub>path</sub> − T<sub>uncertainty</sub>
</div>

<div class="grid-3">
  <div class="metric"><strong>T<sub>capture</sub></strong><h3>观测窗口</h3><p>由功能时钟、PLL 波形或测试时钟产生。</p></div>
  <div class="metric"><strong>T<sub>path</sub></strong><h3>被敏化延迟</h3><p>门、互连、负载和当前活动模式共同决定。</p></div>
  <div class="metric"><strong>T<sub>uncertainty</sub></strong><h3>不确定度</h3><p>时钟偏斜、抖动、测量误差和噪声预留。</p></div>
</div>

<div class="callout">只有“缺陷增量超过当前敏化路径的有效裕量”时，静态捕获结果才可能出现一阶超时；这不等于物理根因已被确认。</div>

---

# N-detect 与更激进图形增加多样性，但不自动保证时序覆盖

<div class="grid-2">
  <div class="concept">
    <h3>N-detect 的作用</h3>
    <p>让每个固定型故障在多个激活和观测条件下被检测，增加碰到不同物理缺陷形态的机会。</p>
  </div>
  <div class="concept">
    <h3>仍需回答</h3>
    <p>这些条件是否包含长路径、最坏串扰、供电噪声和真实捕获窗口？</p>
  </div>
  <div class="concept">
    <h3>缺陷驱动测试</h3>
    <p>从版图枚举可能的桥接、开路和参数缺陷，再映射到逻辑模型与关键路径。</p>
  </div>
  <div class="concept">
    <h3>边界</h3>
    <p>版图枚举只覆盖被提出的缺陷类型；N 次命中不等于 N 种物理机制都覆盖。</p>
  </div>
</div>

<span class="source">[1] 12.3.2 节，印刷页 696–698</span>

---

# Faster-than-at-speed 会制造额外风险，因此必须说明屏蔽与退速复测

<div class="compare">
  <div class="compare-panel">
    <h3>更快捕获的动机</h3>
    <p>缩短观测窗口可提高对小延迟缺陷的敏感度，而不必只依赖所选路径恰好接近临界。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>必须补偿的副作用</h3>
    <ul>
      <li>超过功能周期的路径、hazard 或时钟不确定性可能造成误判。</li>
      <li>需要屏蔽不满足条件的捕获端。</li>
      <li>被屏蔽故障还需在较慢或分组时钟下复测。</li>
    </ul>
  </div>
</div>

<div class="callout warning">更快的捕获时钟不是“更严格所以更好”。没有屏蔽、分组和复测规则时，它可能把正常芯片判坏，也可能让报告难以复核。</div>

<span class="source">[1] 12.2.2 节，印刷页 689–690</span>

---

# 图示：信号完整性是波形有没有留在安全带内

<div class="figure-explainer compact">
  <figure><img src="assets/ch08/signal-integrity-window.svg" alt="信号完整性中的电压、时间和抖动安全带"></figure>
  <div class="readout">
    <h3>图示说明</h3>
    <ul>
      <li>幅度窗口约束过冲、欠冲和振铃。</li>
      <li>时间窗口约束建立、保持和抖动。</li>
      <li>越界面积只是风险代理。</li>
    </ul>
    <p>有毛刺不等于失效；必须越出定义阈值并影响判据。</p>
  </div>
</div>

<span class="source">[1] 12.3.1 节，印刷页 692–696</span>

---

# 电源完整性把测试图形变成瞬态电流问题

<div class="flow">
  <div class="flow-step">大量同步翻转</div>
  <div class="flow-step">瞬时电流变化</div>
  <div class="flow-step">封装与片上阻抗形成压降</div>
  <div class="flow-step">门延迟和保持裕量改变</div>
</div>

<div class="formula">
  <span class="formula-label">一阶供电扰动</span>
  ΔV ≈ L · di/dt + I · R
</div>

<div class="grid-2">
  <div class="concept">
    <h3>为什么难生成</h3>
    <p>最坏电流波形依赖具体输入模式、同时翻转数量、时钟域与封装网络。</p>
  </div>
  <div class="concept">
    <h3>为什么难观察</h3>
    <p>外部引脚电压不能代表片内局部压降；片内监测点会引入面积、负载与校准问题。</p>
  </div>
</div>

<span class="source">[1] 12.1、12.3.1 节，印刷页 680–681、693–696</span>

---

# 工艺变异把“唯一关键路径”改为“实例相关的概率集合”

<div class="timeline">
  <div><strong>参数随机</strong><span>沟道长度、阈值、互连厚度和介质厚度等偏离名义值。</span></div>
  <div><strong>延迟相关</strong><span>邻近器件的偏差并非独立事件；需要用相关随机变量描述。</span></div>
  <div><strong>路径改变</strong><span>不同芯片实例上的关键路径集合可能不同。</span></div>
  <div><strong>统计测试</strong><span>路径筛选、统计时序与统计约束 ATPG 共同确定测试对象。</span></div>
</div>

<div class="callout warning">统计模型需要概率分布、相关性与缺陷模型。只给一个“最坏角”或一个均值，不能冒充统计延迟测试。</div>

<span class="source">[1] 12.2.3 节，印刷页 691–692</span>

---

# 软错误来自瞬态电荷扰动，不是可重复的制造缺陷

<div class="compare">
  <div class="compare-panel">
    <h3>物理链</h3>
    <p>粒子穿过硅并电离 → 节点收集电荷 → 存储状态翻转或组合逻辑出现脉冲 → 在错误时刻被捕获。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>测试含义</h3>
    <ul>
      <li>同一位置通常不能按普通硬缺陷重复筛除。</li>
      <li>短时制造测试不一定遇到辐射事件。</li>
      <li>需要在线检测、纠错、重算或结构容错。</li>
    </ul>
  </div>
</div>

<div class="callout">软错误可能无影响，也可能造成系统崩溃或静默数据损坏；是否需要防护取决于应用和状态重要性。</div>

<span class="source">[1] 12.3.3–12.3.4 节，印刷页 698–705</span>

---


# 实例：TI 怎样区分 ADC 的瞬态错误？

<div class="compare">
<figure style="margin:0;text-align:center">
<img src="assets/ch07/ti-adc-test-socket.jpg" alt="安装在开盖测试插座中的 ADC" style="width:100%;height:245px;object-fit:contain">
<figcaption style="font-size:17px">来源：<a href="https://www.ti.com/lit/rr/slay056/slay056.pdf#page=2">TI，SLAY056，图 3</a></figcaption>
</figure>
<div class="compare-panel">
<p>TI 对这颗 ADC 进行重离子照射，同时观察输出码、功能状态与供电电流。</p>
<p>输出偶发异常且马上恢复、功能中断需恢复、供电电流异常升高，是三类不同的观测结果。报告分别统计单粒子翻转、功能中断和闩锁。</p>
</div>
</div>

<div class="callout question">如果只在照射结束后读一次输出，最容易漏掉哪一类事件？</div>

---


# Q = CV 只说明节点储能，不能单独预测 SER

<div class="formula">
  <span class="formula-label">一阶节点电荷</span>
  Q<sub>node</sub> ≈ C<sub>node</sub> · V<sub>node</sub>
</div>

<div class="grid-3">
  <div class="concept"><h3>下降因素</h3><p>更小电容和更低电压会降低可承受的存储电荷。</p></div>
  <div class="concept"><h3>抵消因素</h3><p>更小收集面积、结构屏蔽和器件设计会改变实际收集效率。</p></div>
  <div class="concept"><h3>系统因素</h3><p>芯片晶体管数量、工作时间和应用状态影响系统级错误暴露。</p></div>
</div>

<div class="callout warning">不能由 <code>Q=CV</code> 单独推出当前工艺的 soft error rate。SER 还依赖粒子环境、截面、收集效率、电路拓扑与掩蔽。</div>

<span class="source">[1] 12.3.3 节，印刷页 699–701</span>

---

# 测试与容错互补：一个负责暴露，一个负责运行中承受

| 机制 | 主要作用 | 代价或边界 |
|---|---|---|
| 空间冗余 | 复制计算并比较或表决 | 面积、功耗、检查器自身可测性 |
| 时间冗余 | 重复执行后比较 | 难区分稳定复现的硬故障，状态保存有成本 |
| 信息冗余 | Parity、ECC 等编码 | 校验位、编解码逻辑、多位错误边界 |
| 缺陷容忍 | 备用行、列、块或资源重映射 | 备用资源也会坏，收益会递减 |
| 在线测试 | 运行中监视、周期自检或后台测试 | 性能、功耗、功能干扰和观测盲区 |

<div class="callout">容错可能把制造缺陷藏在正确输出后面。冗余结构、检查器和剩余纠错能力也必须被测试。</div>

<span class="source">[1] 12.3.3–12.3.5 节，印刷页 698–705</span>

---

# 手算 1：同一个延迟缺陷何时跨过观测窗口

<div class="compare">
  <div class="compare-panel">
    <h3>已知量</h3>
    <ul>
      <li>捕获周期：<code>T<sub>capture</sub> = 2.50 ns</code></li>
      <li>名义路径延迟：<code>T<sub>path</sub> = 2.10 ns</code></li>
      <li>时钟与测量不确定度：<code>0.08 ns</code></li>
    </ul>
  </div>
  <div class="compare-panel highlight">
    <h3>先算裕量</h3>
    <p><code>slack = 2.50 − 2.10 − 0.08 = 0.32 ns</code></p>
    <p>因此一阶检测阈值是 <code>Δd &gt; 0.32 ns</code>。</p>
  </div>
</div>

<div class="worked-box">
  <div class="worked-step"><b>1</b><p>若缺陷增量 <code>0.20 ns</code>，新路径为 <code>2.30 ns</code>，仍有 <code>0.12 ns</code> 有效裕量，单看该路径会通过。</p></div>
  <div class="worked-step"><b>2</b>若缺陷增量 <code>0.45 ns</code>，新路径为 <code>2.55 ns</code>，超过 2.50 ns 捕获周期，可能失败。</p></div>
  <div class="worked-step"><b>3</b><p>结论只对“这条路径被敏化且不确定性预留正确”成立，不是物理缺陷尺寸的测量值。</p></div>
</div>

---

# 手算 2：为什么 transition ATPG 可能选中一条会漏检的短路径

| 路径 | 名义延迟 | 同一缺陷增量 | 更新后延迟 | 2.50 ns 捕获 |
|---|---:|---:|---:|---|
| P-late | 2.25 ns | +0.30 ns | 2.55 ns | 超时 |
| P-mid | 1.80 ns | +0.30 ns | 2.10 ns | 按时 |
| P-short | 1.10 ns | +0.30 ns | 1.40 ns | 按时 |

<div class="callout warning">若测试只把故障传播到 P-short，它仍可能“检测到逻辑跳变”却没有暴露同一缺陷的时序后果。应优先敏化长路径、接近临界裕量的路径，或按统计关键性选择测试路径。</div>

<p class="small">表格是构造算例。真实选择还受可测性、hazard、遮蔽、时钟不确定度和图形数量约束。</p>

<span class="source">模型与短路径问题：[1] 12.2.2–12.2.3 节，印刷页 688–692</span>

---

# 课堂练习 1：把“目标频率失败”写成验证流程

<div class="exit-card">
  <h2>用六行决定下一轮测试</h2>
  <ol>
    <li>失败只在哪个时钟、电压、温度和活动模式下出现？</li>
    <li>两向量是什么，捕获边沿在哪里，哪些单元被屏蔽？</li>
    <li>候选路径的名义延迟、有效裕量和缺陷阈值是多少？</li>
    <li>如果换成长路径，哪条竞争假设会被排除？</li>
    <li>供电噪声、串扰和统计变异中，哪一个还没有被观测？</li>
    <li>你只能写“候选原因”，还是已有物理失效位置？</li>
  </ol>
</div>

<div class="callout question">下一课：当对象不是一条数字路径，而是 FPGA、MEMS、SerDes 与 RF 的混合系统，怎样为每种对象选择一个不可替代的观察量？</div>

---

<!-- _class: divider -->
<!-- _header: '' -->

# 第二节课 · 45 分钟

## 异质首件：同一个“系统失败”，四套不同的观察量

<p>用 FPGA、MEMS、高速 I/O 与 RF 建立对象—刺激—响应—规格链。</p>

---
# USB 2.0：能枚举，还要测什么？

<figure style="margin:0;text-align:center">
<img src="assets/ch08/tek-usb2-bench.jpg" alt="USB 2.0 示波器、夹具与报告界面" style="display:block;width:100%;height:300px;object-fit:contain">
<figcaption style="font-size:18px">来源：<a href="https://download.tek.com/datasheet/MSO6-Series_Datasheet-48W613536.pdf#page=18">Tektronix，6 Series MSO 数据手册，第 18 页</a></figcaption>
</figure>

照片中，桌面小板是测试夹具，线缆把信号送到示波器。左屏显示测试报告。能枚举只说明这次通信可以建立，发射波形还要按规定的测试点和条件检查。

---

# 图示：FPGA 的可编程性把“系统功能”变成配置位状态

<div class="figure-explainer compact">
  <figure><img src="assets/ch08/fpga-test.svg" alt="FPGA 配置存储、逻辑块、布线资源和应用相关路径"></figure>
  <div class="readout">
    <h3>图示说明</h3>
    <ul>
      <li>配置位控制 LUT、开关和 I/O 模式。</li>
      <li>逻辑与布线资源在执行应用时共同工作。</li>
      <li>应用测试只覆盖实际使用的配置。</li>
    </ul>
    <p>“应用通过”不能证明未配置资源健康。</p>
  </div>
</div>

<span class="source">[1] 12.4 节，印刷页 706–708</span>

---

# FPGA 既要测逻辑与布线，也要测控制它们的配置位

<div class="grid-2">
  <div class="concept">
    <h3>逻辑/布线故障</h3>
    <p>固定型、线段开路或短路、桥接、开关 stuck-off 与 stuck-on。</p>
  </div>
  <div class="concept">
    <h3>配置故障</h3>
    <p>控制 LUT、布线和 I/O 的配置位自身可能 stuck-at-0 或 stuck-at-1。</p>
  </div>
  <div class="concept">
    <h3>为什么需要多配置</h3>
    <p>同一物理资源在不同配置下才可控制和观察；资源模式也需要覆盖。</p>
  </div>
  <div class="concept">
    <h3>历史边界</h3>
    <p>[1] 给出的阵列、配置大小与配置次数是 2006 年器件经验，不能当作当代常数。</p>
  </div>
</div>

<span class="source">[1] 12.4.1–12.4.2 节，印刷页 706–708</span>

---

# 图示：FPGA logic BIST 把部分逻辑块临时变为 TPG 与 ORA

<div class="figure-explainer compact">
  <figure><img src="assets/ch08/fpga-bist.svg" alt="FPGA logic BIST 的 TPG、同构 BUT、比较式 ORA 和角色翻转"></figure>
  <div class="readout">
    <h3>图示说明</h3>
    <ul>
      <li>部分逻辑块被配置为 TPG 或 ORA。</li>
      <li>同构 BUT 在不同配置下执行测试。</li>
      <li>比较结果只定位到比较区域。</li>
    </ul>
    <p>角色翻转可改善覆盖与诊断，但配置时间也是成本。</p>
  </div>
</div>

<span class="source">[1] 12.4.3 节，印刷页 708–709</span>

---

# Routing BIST 用比较或奇偶校验覆盖线段与开关

<div class="compare">
  <div class="compare-panel">
    <h3>比较式</h3>
    <p>TPG 同时驱动两组待测线；另一端的 ORA 比较响应。适合检测差异，也可通过分区改善诊断。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>奇偶式</h3>
    <p>发送端产生奇偶参考，接收端对实测线网重算奇偶并比较。布线开销较小，但错误定位和奇偶碰撞需要分析。</p>
  </div>
</div>

<div class="grid-3">
  <div class="concept"><h3>Stuck-off</h3><p>开关无法闭合时，连续性测试常能暴露。</p></div>
  <div class="concept"><h3>Stuck-on</h3><p>开关本应断开却导通，需要施加相反逻辑并观察两侧。</p></div>
  <div class="concept"><h3>Bridge/open</h3><p>线网短路与线段开路需要不同图形和观测路径。</p></div>
</div>

<span class="source">[1] 12.4.4 节，印刷页 709–710</span>

---

# FPGA 报告必须说明“应用相关”还是“应用无关”

<div class="grid-2">
  <div class="concept">
    <h3>Application-independent</h3>
    <p>尝试覆盖器件全部可编程资源，适合制造测试，但配置数量和测试时间更高。</p>
  </div>
  <div class="concept">
    <h3>Application-dependent</h3>
    <p>只测目标应用实际使用的资源，配置更少，但不能证明未使用资源健康。</p>
  </div>
  <div class="concept">
    <h3>失败记录</h3>
    <p>若目标是资源规避或修复，比较区域、回读位置和角色翻转顺序都必须保留。</p>
  </div>
  <div class="concept">
    <h3>结论限制</h3>
    <p>通过用户设计只说明该配置下功能正常，不等于配置存储器、未用布线和专用核全部合格。</p>
  </div>
</div>

<span class="source">[1] 12.4.2–12.4.5 节，印刷页 708–710</span>

---

# 图示：MEMS 的输出是机械位移经电容耦合后的电信号

<div class="figure-explainer compact">
  <figure><img src="assets/ch08/mems-bist.svg" alt="MEMS 可动质量、电容读出、灵敏度与对称性 BIST"></figure>
  <div class="readout">
    <h3>图示说明</h3>
    <ul>
      <li>激励产生位移，差分电容把位移转成电信号。</li>
      <li>Sensitivity BIST 用静电力替代外部机械刺激。</li>
      <li>Symmetry BIST 检查中心电压是否保持平衡。</li>
    </ul>
    <p>吸合、方向、校准和封装应力仍是模型外风险。</p>
  </div>
</div>

<span class="source">[1] 12.5.1 节，印刷页 711–712</span>

---

# 互补调制把中心质量电压变成位移代理量

<div class="flow">
  <div class="flow-step">上下固定极板施加互补调制</div>
  <div class="flow-step">可动质量与两侧形成差分电容</div>
  <div class="flow-step">电荷守恒求中心电压</div>
  <div class="flow-step">幅度与相位映射位移和方向</div>
</div>

<div class="formula">
  <span class="formula-label">小位移结果的形式</span>
  v<sub>M</sub> 的调制幅度 ∝ V<sub>0</sub> · x / d<sub>0</sub>
</div>

<p class="small">图示：先确认激励来自真实加速度还是静电力，再确认读出的电压代表位移，而不是驱动源自身的幅度漂移。</p>

<span class="source">[1] 12.5.1 节，印刷页 712–713</span>

---

# 灵敏度 BIST 用静电力替代外部机械刺激

<div class="formula">
  <span class="formula-label">平行板静电吸引力</span>
  F<sub>d</sub> = ε<sub>0</sub>S V<sub>d</sub><sup>2</sup> / (2d<sup>2</sup>)
</div>

<div class="grid-3">
  <div class="concept"><h3>刺激</h3><p>在驱动极板施加测试电压，产生可重复的静电力。</p></div>
  <div class="concept"><h3>响应</h3><p>测量可动质量位移对应的电信号，与已校准好件范围比较。</p></div>
  <div class="concept"><h3>能力</h3><p>可在没有外部振动台的场景检查部分机械响应链。</p></div>
</div>

<div class="callout warning">静电力与电压平方相关。测试电压、极板面积、间隙和驱动方向必须写入条件；不能用单一电压幅值代表所有机械激励。</div>

<span class="source">[1] 12.5.2.1 节，印刷页 713</span>

---

# 对称性 BIST 利用“好件中心电压应保持零”

<div class="formula">
  <span class="formula-label">差分读出</span>
  V<sub>M</sub> = V<sub>mp</sub> · (C<sub>1</sub> − C<sub>2</sub>) / (C<sub>1</sub> + C<sub>2</sub>)
</div>

<div class="grid-2">
  <div class="concept">
    <h3>对称好件</h3>
    <p><code>C1 = C2</code>，理想中心电压为零；移动过程中对称结构仍应维持关系。</p>
  </div>
  <div class="concept">
    <h3>局部缺陷</h3>
    <p>吸合、极板缺失或左右刚度异常破坏对称，产生非零电压；相位可帮助判断异常方向。</p>
  </div>
</div>

<div class="callout">“中心电压为零”是特定分区、互补激励和校准条件下的判据，不能脱离读出路径单独解释。</div>

<span class="source">[1] 12.5.2.2–12.5.2.3 节，印刷页 713–716</span>

---

# MEMS 测试的硬边界：吸合、方向与模型外失效

<div class="misconception"><strong>吸合边界：</strong>一维平行板近似中，位移接近 <code>d<sub>0</sub>/3</code> 时可能发生正反馈吸合；测试驱动不能把器件驱入不可逆接触。</div>
<div class="misconception"><strong>单向测试：</strong>只向上驱动可能漏掉向下驱动极板或反向刚度问题，完整测试需要考虑双向激励。</div>
<div class="misconception"><strong>电信号等同机械合格：</strong>读出链、寄生和校准都可能掩盖局部机械异常，反之亦然。</div>
<div class="misconception"><strong>模型覆盖全部 MEMS：</strong>[1] 的差分电容与梳齿加速度计例子不能直接套到压阻、压电、谐振或光学 MEMS。</div>

<div class="callout warning">报告应写明 MEMS 类型、驱动轴、偏置、位移范围、校准件和可能遗漏的耦合模态。</div>

<span class="source">[1] 12.5.2–12.5.4 节，印刷页 713–719</span>

---

# 图示：公共时钟接口把整个时钟周期当作共享预算

<div class="figure-explainer compact">
  <figure><img src="assets/ch08/io-signaling.svg" alt="公共时钟、源同步和嵌入式时钟接口的时序预算差异"></figure>
  <div class="readout">
    <h3>图示说明</h3>
    <ul>
      <li>公共时钟共享周期，偏斜与飞行时间进入预算。</li>
      <li>源同步把选通与数据一起发送。</li>
      <li>嵌入式时钟增加均衡、CDR 与协议层。</li>
    </ul>
    <p>高速接口不能只用一张低速逻辑时序图解释。</p>
  </div>
</div>

<span class="source">[1] 12.6.1 节，印刷页 719–721</span>

---

# 源同步接口把参考选通与数据一起传送

<div class="grid-2">
  <div class="concept">
    <h3>改变</h3>
    <p>发送端同时送出数据和 strobe，接收端用伴随选通采样，从而消除系统级时钟域偏斜。</p>
  </div>
  <div class="concept">
    <h3>新瓶颈</h3>
    <p>关注点转为同一组内数据与选通的差分偏斜、驱动失配和并行位之间的偏斜。</p>
  </div>
  <div class="concept">
    <h3>时间量</h3>
    <p>数据在选通前沿之前的有效时间与之后的保持时间共同定义可采样窗口。</p>
  </div>
  <div class="concept">
    <h3>历史边界</h3>
    <p>[1] 中的 Mbps/Gbps 数字只描述当时接口背景，不能代表当前链路速率。</p>
  </div>
</div>

<span class="source">[1] 12.6.1 节，印刷页 719–721</span>

---

# 嵌入式时钟链路把时序、均衡与协议层叠在一起

<div class="timeline">
  <div><strong>编码</strong><span>保证跳变密度、直流平衡或协议可识别性；具体编码随标准而变。</span></div>
  <div><strong>串行化</strong><span>并行数据按时钟域变为高速符号流。</span></div>
  <div><strong>信道</strong><span>损耗、反射、串扰与抖动改变眼图。</span></div>
  <div><strong>恢复与判决</strong><span>CDR 恢复采样相位，均衡和协议层处理残余错误。</span></div>
</div>

<div class="callout warning">PHY 眼图正常不等于链路层正确；协议训练、流控、纠错和重传都可能成为失败来源。</div>

<span class="source">[1] 12.6.1 节，印刷页 721–724</span>

---
# 读 TI 的 USB 2.0 实测眼图

<figure style="margin:0;text-align:center">
<img src="assets/ch08/ti-usb2-eye.png" alt="TI USB 2.0 主机发射眼图，蓝色轨迹避开红色模板区域" style="display:block;width:100%;height:300px;object-fit:contain">
<figcaption style="font-size:18px">来源：<a href="https://www.ti.com/lit/an/sprab15/sprab15.pdf#page=7">TI，SPRAB15，图 3；判定见表 6</a></figcaption>
</figure>

蓝线是多个比特周期的叠加，红色是模板禁入区。480 Mb/s 的一个比特约为 2.08 ns。先看轨迹是否侵入模板，再看边沿在横轴上散布了多宽。TI 报告将本项判为通过，接收端误码率须另测。

---

# 环回把发射与接收接成一条可控制路径

<div class="compare">
  <div class="compare-panel">
    <h3>I/O wrap</h3>
    <p>输出经内部或测试接口回到输入，在下一时钟检查响应。主要用于粗略延迟与接口功能。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>AC I/O loopback</h3>
    <p>移动 strobe 相对数据的相位，分别压缩前后有效窗口，测量组合时序裕量。</p>
  </div>
</div>

<div class="grid-3">
  <div class="concept"><h3>T<sub>vb</sub></h3><p>选通前数据已经有效的时间，对应一侧建立裕量。</p></div>
  <div class="concept"><h3>T<sub>va</sub></h3><p>选通后数据继续有效的时间，对应一侧保持裕量。</p></div>
  <div class="concept"><h3>校准</h3><p>诱导延迟若未校准，只能做相对或缺陷式比较。</p></div>
</div>

<span class="source">[1] 12.6.3 节，印刷页 725–727</span>

---

# 图示：RF 指标从模块规格汇聚到系统规格

<div class="figure-explainer compact">
  <figure><img src="assets/ch08/rf-chain.svg" alt="共享本振的 RF 接收支路和发射支路，以及各自的指标"></figure>
  <div class="readout">
    <h3>图示说明</h3>
    <ul>
      <li>接收支路：RF → LNA → 下变频 → 基带/ADC。</li>
      <li>发射支路：基带/DAC → 上变频 → PA → RF。</li>
      <li>两支路共享本振但指标、参考面与负载不同。</li>
    </ul>
    <p>NF、TOI、ACPR、EVM 不可脱离支路与条件比较。</p>
  </div>
</div>

<span class="source">[1] 12.7.1 节，印刷页 728–730</span>

---

# Gain 与 conversion gain 都要求写明参考面和频率条件

<div class="compare">
  <div class="compare-panel">
    <h3>电压比</h3>
    <p><code>A<sub>dB</sub> = 20 log<sub>10</sub>(|V<sub>out</sub>| / |V<sub>in</sub>|)</code></p>
    <p>只有阻抗关系明确时，才能与功率比换算。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>功率比</h3>
    <p><code>G<sub>dB</sub> = 10 log<sub>10</sub>(P<sub>out</sub> / P<sub>in</sub>)</code></p>
    <p>dBm 表示相对 1 mW 的绝对功率。</p>
  </div>
</div>

<div class="formula">
  <span class="formula-label">教材换算例</span>
  P<sub>out</sub> = −6 dBm，P<sub>in</sub> = −10 dBm ⇒ G<sub>c</sub> = 4 dB
</div>

<div class="callout warning">混频器转换增益还依赖输入频率、LO 频率和 LO 功率；同一个“4 dB”脱离条件不可比较。</div>

<span class="source">[1] 12.7.2.1–12.7.2.2 节，印刷页 730–731</span>

---

# Noise factor 与 noise figure 描述系统给信噪比增加了多少恶化

<div class="formula">
  <span class="formula-label">线性噪声因子与 dB 表示</span>
  F = SNR<sub>in</sub> / SNR<sub>out</sub>，NF<sub>dB</sub> = 10 log<sub>10</sub>(F)
</div>

<div class="grid-3">
  <div class="concept"><h3>频率</h3><p>NF 随频率变化，必须绑定测量频点或频带。</p></div>
  <div class="concept"><h3>源阻抗</h3><p>源匹配与输入网络决定可用功率和噪声匹配。</p></div>
  <div class="concept"><h3>带宽</h3><p>积分带宽、测量方法与校准噪声源影响读数。</p></div>
</div>

<div class="callout warning">教材以 <code>NF</code> 表示信噪比之比；现代表述常把线性量称 noise factor <code>F</code>，把 <code>10 log<sub>10</sub>F</code> 称 noise figure。低 NF 也不保证高灵敏度，系统噪声预算仍需整体核算。</div>

<span class="source">[1] 12.7.2.4 节，印刷页 733</span>

---

# TOI 用双音测试估计三阶非线性，但必须声明参考面

<div class="formula">
  <span class="formula-label">Output-referred estimate · dB 域</span>
  OIP<sub>3</sub> = P<sub>out</sub> + (P<sub>out</sub> − P<sub>IMD</sub>) / 2
</div>

<div class="grid-2">
  <div class="concept">
    <h3>为什么用双音</h3>
    <p><code>2f1−f2</code> 与 <code>2f2−f1</code> 落在基波附近，后续滤波很难完全移除，因而比远端谐波更危险。</p>
  </div>
  <div class="concept">
    <h3>怎样避免混写</h3>
    <p>若 <code>Pout</code> 与 <code>PIMD</code> 都是输出功率，公式给出 OIP3；输入参考 IIP3 要按增益换算。</p>
  </div>
</div>

<div class="callout">三阶截点是外推量，不是器件真的能在该功率下无损工作；两音间隔、偏置和频率也必须记录。</div>

<span class="source">[1] 12.7.2.3 节，印刷页 731–733</span>

---

# ACPR 与 EVM 检查的是发射频谱和调制质量

<div class="compare">
  <div class="compare-panel">
    <h3>ACPR</h3>
    <p>比较目标信道功率与相邻信道泄漏。它依赖调制、输出功率、PA 非线性和滤波。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>EVM</h3>
    <p>实测星座点相对理想点的归一化矢量误差，综合反映噪声、非线性、相位误差和抖动。</p>
  </div>
</div>

<div class="formula">
  <span class="formula-label">EVM 的概念定义</span>
  EVM<sub>RMS</sub> = RMS(error vector) / RMS(reference vector)
</div>

<div class="callout warning">EVM 的数值只有在标准、调制、带宽、均衡与幅度/相位校正口径一致时才可比较；“3% 比 5% 好”不能脱离协议限值。</div>

<span class="source">[1] 12.7.3 节，印刷页 733–734</span>

---

# 手算 3：把公共时钟接口的剩余时间算出来

<div class="compare">
  <div class="compare-panel">
    <h3>构造条件</h3>
    <ul>
      <li>速率 2.5 Gbit/s，单 UI：<code>400 ps</code></li>
      <li><code>T<sub>co,max</sub> = 120 ps</code></li>
      <li><code>T<sub>flight,max</sub> = 150 ps</code></li>
      <li><code>T<sub>setup</sub> = 30 ps</code></li>
      <li>抖动与偏斜合计：<code>45 ps</code></li>
    </ul>
  </div>
  <div class="compare-panel highlight">
    <h3>剩余裕量</h3>
    <p><code>M = 400 − (120 + 150 + 30 + 45)</code></p>
    <p><code>M = 55 ps</code></p>
    <p>若再加入 60 ps 的板级或恢复不确定度，预算就转为负值。</p>
  </div>
</div>

<div class="callout warning">这是构造算例，不是任何接口的规格。保持时间、占空比、参考时钟和接收器阈值仍需单独验证。</div>

---

# 课堂练习 2：为异质首件选择一个“能反驳假设”的实验

<div class="exit-card">
  <h2>任选两种对象，写出一组区分实验</h2>
  <ol>
    <li>FPGA：哪一个配置或布线实验能区分配置位故障与用户设计失败？</li>
    <li>MEMS：哪一个灵敏度或对称性实验能排除单纯引脚连通问题？</li>
    <li>高速 I/O：哪一种相位扫描或误码观测能区分选通偏斜与信道损耗？</li>
    <li>RF：哪一个带频率和功率条件的指标能排除“模块正常、系统仍失败”？</li>
    <li>写出实验仍不能证明的物理机制或协议层风险。</li>
  </ol>
</div>

<div class="callout question">下一课：把数字核、存储器、FPGA、I/O、RF、MEMS 和堆叠封装放入同一张全课程测试记录表。</div>

---

<!-- _class: divider -->
<!-- _header: '' -->

# 第三节课 · 45 分钟

## 堆叠与在役：2006 年之后，验证流程怎样跨过封装边界

<p>用当期标准状态、综合测试表与置信度计算限定现代补充。</p>

---
# imec 混合键合：截面看什么，电测看什么

<figure style="margin:0;text-align:center">
<img src="assets/ch08/imec-d2w-sem.jpg" alt="imec 裸片到晶圆混合键合试样的截面 SEM 图，标出 2 微米节距" style="display:block;width:100%;height:300px;object-fit:contain">
<figcaption style="font-size:18px">来源：<a href="https://www.imec-int.com/en/press/imec-demonstrates-die-wafer-hybrid-bonding-cu-interconnect-pad-pitch-2mm">imec，2024 年 ECTC 成果说明，图 1</a></figcaption>
</figure>

图中 2 µm 是相邻焊盘的节距。imec 对试样另报 Kelvin 电测合格率高于 85%，菊花链电测合格率高于 70%。前者用于检查局部连接电阻，后者检查串联连接；任一处开路都可能让整链失败。两项比例都针对试样。

---

# 2.5D 与 3D 改变了“芯片边界”和“测试时点”

<div class="compare">
  <div class="compare-panel">
    <h3>2.5D</h3>
    <p>多颗裸片通过中介层或封装互连并排集成。单颗裸片可能仍可预测试，但裸片间通道和封装系统必须整体验证。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>3D</h3>
    <p>裸片垂直堆叠，层间互连与内部节点可能在键合后不可直接访问；越晚发现缺陷，损失越大。</p>
  </div>
</div>

<div class="callout warning">这是结构分类，不是某个标准的强制实现。层数、键合方式、已知合格裸片定义和可访问性都由具体产品决定。</div>

<span class="source">现代补充：通用三维测试概念；标准状态见 [5]–[10]，访问日 2026-10-26</span>

---

# 图示：堆叠测试必须明确 pre-bond、inter-die 与 post-bond

<div class="figure-explainer compact">
  <figure><img src="assets/ch08/stack-test-stages.svg" alt="pre-bond、可选 mid-bond、post-bond 和 package 测试阶段，以及层间互连测试对象"></figure>
  <div class="readout">
    <h3>图示说明</h3>
    <ul>
      <li>Pre-bond 只证明裸片或晶圆阶段的结果。</li>
      <li>层间互连可在可选 mid-bond 或 post-bond 访问。</li>
      <li>Package/final test 再加入封装与系统风险。</li>
    </ul>
    <p>Known Good Die 不能自动推出 Known Good Stack。</p>
  </div>
</div>

---

# “Known Good Die”只描述裸片测试结果，不自动等于 Known Good Stack

<div class="formula">
  <span class="formula-label">独立逃逸模型</span>
  P(no escaped die defect) = (1 − e)<sup>n</sup>
</div>

<div class="grid-3">
  <div class="metric"><strong>e</strong><h3>单裸片逃逸概率</h3><p>来自预键合测试覆盖、测试逃逸和模型外缺陷。</p></div>
  <div class="metric"><strong>n</strong><h3>堆叠裸片数</h3><p>裸片越多，至少一颗带逃逸缺陷的机会越高。</p></div>
  <div class="metric"><strong>P<sub>assembly</sub></strong><h3>装配良率</h3><p>还要乘上键合、对准、填充、翘曲和互连形成良率。</p></div>
</div>

<div class="callout warning">这个乘积假设缺陷事件独立。真实工艺存在空间相关、批次相关和共同原因，必须用相应模型修正。</div>

---

# IEEE 1838-2019 提供堆叠裸片的测试访问架构入口

<div class="compare">
  <div class="compare-panel">
    <h3>已发布标准</h3>
    <p>IEEE Std 1838-2019，[5]，2020-03-13 发布；课程资料在 2026-10-26 记录为 <strong>Active Standard</strong>。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>在研修订</h3>
    <p>P1838a，[10]，2024-02-15 批准为 <strong>Active PAR</strong>，方向涉及外部互连边界扫描测试修订；不能写成已发布修订。</p>
  </div>
</div>

<div class="flow">
  <div class="flow-step">裸片级访问</div>
  <div class="flow-step">堆叠访问路径</div>
  <div class="flow-step">层间互连观察</div>
  <div class="flow-step">隔离与诊断</div>
</div>

<div class="callout warning">标准提供架构语言和一致性入口，不保证某封装的可测性、故障覆盖率或工具支持已达标。</div>

<span class="source">现代标准依据：[5]、[10]；状态按课程资料访问日 2026-10-26</span>

---

# 1500 与 1450 分别处理核测试壳和测试数据交换

<div class="grid-2">
  <div class="concept">
    <h3>IEEE 1500-2022 · [6]</h3>
    <p>2022-10-12 发布；2026-10-26 记录为 <strong>Active Standard</strong>。用于嵌入式核测试壳、核访问与控制。</p>
  </div>
  <div class="concept">
    <h3>IEEE 1450-2023 · [11]</h3>
    <p>2024-04-24 发布；2026-10-26 记录为 <strong>Active Standard</strong>。用于 STIL 等测试数据交换语境。</p>
  </div>
  <div class="concept">
    <h3>1500 不能替代什么</h3>
    <p>它不自动定义 3D 层间互连测试、模拟 RF 指标或产品级诊断质量。</p>
  </div>
  <div class="concept">
    <h3>1450 不能替代什么</h3>
    <p>格式可交换不等于图形充分、时序正确或 ATE 行为已经验证。</p>
  </div>
</div>

<span class="source">现代标准依据：[6]、[11]；状态按课程资料访问日 2026-10-26</span>

---

# 图示：IJTAG 把片内仪器组织成可寻址网络

<div class="figure-explainer compact">
  <figure><img src="assets/ch08/ijtag-network.svg" alt="IJTAG 访问口和仪器网络，ICL 与 PDL 作为描述和操作输入，原始日志记录执行结果"></figure>
  <div class="readout">
    <h3>图示说明</h3>
    <ul>
      <li>ICL 描述可访问仪器网络的结构。</li>
      <li>PDL 描述操作，由工具或重定向器解释。</li>
      <li>原始日志记录本次执行结果。</li>
    </ul>
    <p>PDL 不是串联在硬件中的流水级；能访问也不等于已校准。</p>
  </div>
</div>

<span class="source">现代标准结构：IEEE 1687 系列，[7]–[9]</span>

---

# ICL 描述网络，PDL 描述操作，原始日志回答“发生了什么”

<div class="grid-3">
  <div class="concept">
    <h3>ICL</h3>
    <p>描述仪器、寄存器、端口和访问网络的静态结构。</p>
  </div>
  <div class="concept">
    <h3>PDL</h3>
    <p>描述通过该网络执行的操作序列与条件。</p>
  </div>
  <div class="concept">
    <h3>日志与结果</h3>
    <p>证明某次运行选择了哪些仪器、得到什么读数、在哪一步失败。</p>
  </div>
</div>

<div class="callout warning">结构描述加操作脚本，仍不证明仪器已校准、读数覆盖目标风险或失败可定位。</div>

<span class="source">现代标准结构：[7]–[9]</span>

---

# IEEE 1687-2014 已转为 Inactive-Reserved，修订仍在 PAR 阶段

<div class="compare">
  <div class="compare-panel">
    <h3>[7] IEEE 1687-2014</h3>
    <p>2014-12-05 发布；课程资料在 2026-10-26 记录为 <strong>Inactive-Reserved</strong>，2025-03-27 转入该状态。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>[8] P1687 与 [9] P1687.1</h3>
    <p>P1687 于 2022-03-24、P1687.1 于 2025-02-13 批准为 <strong>Active PAR</strong>。后者涉及网络接口与控制器扩展。</p>
  </div>
</div>

<div class="callout warning">不能把 1687-2014 写成“当前 Active Standard”，也不能把两个 Active PAR 写成已发布标准。</div>

<span class="source">现代标准状态：[7]–[9]；按课程资料访问日 2026-10-26</span>

---

# 低功耗设计把新的状态与电源序列带入测试

<div class="grid-2">
  <div class="concept">
    <h3>测试活动</h3>
    <p>并行扫描、at-speed 捕获和多核并发可能形成高于功能模式的瞬时电流与局部热点。</p>
  </div>
  <div class="concept">
    <h3>结构状态</h3>
    <p>电源门控、保持模式、隔离单元和睡眠/唤醒序列增加新的控制状态。</p>
  </div>
  <div class="concept">
    <h3>[1] 的早期线索</h3>
    <p>教材已指出 drowsy 存储状态可能形成新模式，且驱动睡眠再唤醒会拉长测试时间。</p>
  </div>
  <div class="concept">
    <h3>边界</h3>
    <p>低功耗结构降低平均功耗，不代表测试模式不会产生局部过流或状态覆盖空洞。</p>
  </div>
</div>

<span class="source">历史线索：[1] 12.1 节，印刷页 680；其余为一般机制补充</span>

---

# 在役测试把“何时测、用什么活动测”延伸到寿命期

<div class="flow">
  <div class="flow-step">片内监视</div>
  <div class="flow-step">周期自检或后台测试</div>
  <div class="flow-step">老化 / 间歇故障 / 软错误线索</div>
  <div class="flow-step">隔离、告警、修复或降级</div>
</div>

<div class="grid-3">
  <div class="concept"><h3>收益</h3><p>可能观察制造终测无法覆盖的寿命期退化与现场状态。</p></div>
  <div class="concept"><h3>代价</h3><p>性能、功耗、面积、功能干扰、隐私与诊断数据管理。</p></div>
  <div class="concept"><h3>边界</h3><p>监控器自身会漂移或失效；没有校准与故障注入，日志不能自证可信。</p></div>
</div>

<div class="callout warning">在线存在“监测”不等于已经获得可操作诊断；必须写明采样、阈值、响应动作和误报处理。</div>

---

# AI 辅助测试可分为预测、生成与分析三类

<div class="grid-3">
  <div class="concept">
    <h3>预测</h3>
    <p>从结构或图特征预测难测节点和测试点收益，辅助传统可测性分析。</p>
  </div>
  <div class="concept">
    <h3>生成</h3>
    <p>学习图形选择、故障排序或刺激分布，减少无效搜索。</p>
  </div>
  <div class="concept">
    <h3>分析</h3>
    <p>从响应、日志与失效特征产生候选，交给物理诊断和工程实验验证。</p>
  </div>
</div>

<p class="small">资料依据：可测性预测专著 [2]、机器学习与 VLSI 专著 [3]、数字测试机器学习综述 [4]。这里只采用方法分类。</p>

<span class="source">研究资料：[2]–[4]；课程未复现任何 AI 测试性能数字</span>

---

# 手算 4：预键合逃逸如何被堆叠规模放大

<div class="compare">
  <div class="compare-panel">
    <h3>构造假设</h3>
    <ul>
      <li>每颗裸片逃逸概率 <code>e = 0.001</code></li>
      <li>四颗裸片独立进入装配</li>
      <li>装配良率 <code>0.98</code></li>
      <li>暂不计层间新增缺陷与共同原因</li>
    </ul>
  </div>
  <div class="compare-panel highlight">
    <h3>计算</h3>
    <p><code>(1−0.001)<sup>4</sup> ≈ 0.996006</code></p>
    <p><code>P(good stack) ≈ 0.996006 × 0.98 ≈ 0.976086</code></p>
    <p>10 万件中约有 <code>2391</code> 件在此模型下失败。</p>
  </div>
</div>

<div class="callout warning">这是独立事件的算术例，不是良率预测。真实模型必须考虑批次相关、层间缺陷、测试覆盖、装配偏移和逃逸定义。</div>

---

# 手算 5：零误码观测的置信上限意味着多长的测试

<div class="compare">
  <div class="compare-panel">
    <h3>Observation model</h3>
    <p>独立误码，目标 <code>p = 10<sup>−12</sup></code>，观测零错误，要求 95% 单侧置信上限。</p>
    <div class="formula">n = ln(1−C) / ln(1−p)<br>n ≈ 2.996 × 10<sup>12</sup> bit</div>
  </div>
  <div class="compare-panel highlight">
    <h3>纯测试时间</h3>
    <table>
      <tr><th>有效速率</th><th>时间</th></tr>
      <tr><td>10 Gbit/s</td><td>≈ 299.6 s</td></tr>
      <tr><td>25 Gbit/s</td><td>≈ 119.8 s</td></tr>
      <tr><td>50 Gbit/s</td><td>≈ 59.9 s</td></tr>
    </table>
  </div>
</div>

<div class="callout warning">不含建立、训练、均衡、突发错误相关性、测试仪开销和置信模型偏差。零错误只是置信上限，不是 BER=0。</div>

---

# 截至 2026-10-26 的课程标准状态必须逐项写清

| 项目 | 发布版与日期 | 2026-10-26 行政状态 | 课程用途 |
|---|---|---|---|
| IEEE 1838 [5] | 1838-2019，2020-03-13 | Active Standard | 堆叠测试访问架构 |
| P1838a [10] | 尚无修订发布版 | Active PAR，2024-02-15 | 外部互连 BSR 修订动态 |
| IEEE 1687 [7] | 1687-2014，2014-12-05 | Inactive-Reserved，2025-03-27 | 内嵌仪器访问基础 |
| P1687 [8] | 尚无新发布版 | Active PAR，2022-03-24 | 修订项目 |
| P1687.1 [9] | 尚无发布版 | Active PAR，2025-02-13 | 网络接口与控制器扩展 |
| IEEE 1500 [6] | 1500-2022，2022-10-12 | Active Standard | 核测试壳与访问 |
| IEEE 1450 [11] | 1450-2023，2024-04-24 | Active Standard | STIL 测试数据交换 |

<p class="small">状态来自课程参考资料 README 所记录的 IEEE SA 页面快照；发布日期与行政状态不证明任何产品的工具支持、覆盖率或实测效果。</p>

---

# 图示：一个异质 SoC 的验证流程需要多种访问机制并存

<div class="figure-explainer compact">
  <figure><img src="assets/ch08/heterogeneous-evidence.svg" alt="数字、存储、核访问、IJTAG、堆叠与系统级测试记录表"></figure>
  <div class="readout">
    <h3>图示说明</h3>
    <ul>
      <li>扫描/BIST、MBIST、1500、1687、1838 覆盖不同层。</li>
      <li>1450 描述数据交换，不定义被测对象。</li>
      <li>系统级结果还需互连、I/O、RF、可靠性和在役监测。</li>
    </ul>
    <p>最终签核是条件组合，不是单一标准编号。</p>
  </div>
</div>

<span class="source">现代标准角色：[5]–[11]；图示为课程综合，不代表某产品实现</span>

---

# 回到案例 3：条件放行，而不是被“已知合格”四个字说服

<div class="compare">
  <div class="compare-panel">
    <h3>现有数据只支持</h3>
    <ul>
      <li>部分裸片通过了所执行的预键合测试。</li>
      <li>仪器网络可访问并产生日志。</li>
      <li>AI 分类器对某批历史数据有供应商声称的表现。</li>
    </ul>
  </div>
  <div class="compare-panel highlight">
    <h3>仍需补证</h3>
    <ul>
      <li>层间互连与封装后的定向测试、失败定位与隔离。</li>
      <li>监控器校准、日志完整性、测试逃逸和诊断盲区。</li>
      <li>模型跨批次泛化、与物理诊断的一致性。</li>
      <li>条件放行的批次、样本量、阈值和停线准则。</li>
    </ul>
  </div>
</div>

<div class="callout question">工程上可接受的决定往往是“有边界地继续”，而不是把不确定性从报告中删掉。</div>

---

# 课堂练习 3：为一次条件放行写测试记录表

<div class="exit-card">
  <h2>四颗裸片、一个日志、两种失败假设</h2>
  <ol>
    <li>分别写出 pre-bond、inter-die、post-bond 能回答与不能回答的问题。</li>
    <li>把“1838 入口可用”和“层间互连已覆盖”拆成两条不同断言。</li>
    <li>用 ICL、PDL 与原始日志分别证明什么？</li>
    <li>为在线监测写出一个误报与一个漏报的来源。</li>
    <li>为 AI 报告写出数据集、泛化、因果与签核四项检查。</li>
    <li>给定一个没有置信区间的 BER 数字，标为已验证、材料声称还是未解决？</li>
  </ol>
</div>

<div class="callout question">课堂练习：如果一份报告不能说明“数据来自哪一层、适用于哪个版本、还缺什么”，它就不能支撑放行决定。</div>

---

# 参考文献（一）

[1] L.-T. Wang, C.-W. Wu, and X. Wen, Eds., *VLSI Test Principles and Architectures: Design for Testability*. San Francisco, CA, USA: Morgan Kaufmann, 2006.

[2] H. Ren and J. Hu, Eds., *Machine Learning Applications in Electronic Design Automation*. Cham, Switzerland: Springer, 2022.

[3] A. Kumar, S. L. Tripathi, and K. S. Rao, Eds., *Machine Learning Techniques for VLSI Chip Design*. Hoboken, NJ, USA: Wiley, 2023.

[4] M. Pradhan and B. B. Bhattacharya, "A survey of digital circuit testing in the light of machine learning," *WIREs Data Mining and Knowledge Discovery*, vol. 11, no. 1, e1360, published online 2020.

[5] IEEE, *IEEE Standard for Test Access Architecture for Three-Dimensional Stacked Integrated Circuits*, IEEE Std 1838-2019, 2019.

[6] IEEE, *IEEE Standard for Embedded Core Test*, IEEE Std 1500-2022, 2022.

---

# 参考文献（二）与引用说明

[7] IEEE, *IEEE Standard for Access and Control of Instrumentation Embedded within a Semiconductor Device*, IEEE Std 1687-2014, 2014.

[8] IEEE Standards Association, "P1687: Standard for Access and Control of Instrumentation Embedded within a Semiconductor Device," Project Authorization Request, 2022. <https://standards.ieee.org/ieee/1687/10896/>

[9] IEEE Standards Association, "P1687.1: Standard for the IJTAG Network Interface and Controller," Project Authorization Request, 2025. <https://standards.ieee.org/ieee/1687.1/11961/>

[10] IEEE Standards Association, "P1838a: Standard for Test Access Architecture for Three-Dimensional Stacked Integrated Circuits, Amendment 1," Project Authorization Request, 2024. <https://standards.ieee.org/ieee/1838a/11536/>

[11] IEEE, *IEEE Standard Test Interface Language (STIL) for Digital Test Vector Data*, IEEE Std 1450-2023, 2023.

<p class="small">标准状态核对日：2026-10-26。出版日期、行政状态与在线状态可能变化；讲授或发布前应重新核对 IEEE SA 页面。历史内容只按 [1] 印刷页引用，现代研究只支持方法分类，不把其报告结果当作课程实测。</p>
