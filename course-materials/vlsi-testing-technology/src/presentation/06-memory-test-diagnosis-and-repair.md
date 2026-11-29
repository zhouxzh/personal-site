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

## 从一颗异常 SRAM，到算法、MBIST 与冗余修复闭环

<div class="tag-row">
  <span class="tag">RAM 故障模型</span>
  <span class="tag">March</span>
  <span class="tag">RAMSES / TAGS</span>
  <span class="tag">MBIST</span>
  <span class="tag">BIRA / BISR</span>
</div>

<p class="small">3 × 45 分钟纯理论课堂 · 3 个独立工程故事 · [1] 第 8、9 章</p>

<span class="source">理论依据：[1] 第 8、9 章，印刷页 461–556</span>

---

# 三节课从三张工程工单开始

<div class="three-questions">
  <div><span class="number">01</span><h3>SRAM 良率异常</h3><p>为什么同一条“全 0/全 1”测试通过，棋盘背景却出现大量失败？</p></div>
  <div><span class="number">02</span><h3>SoC 中的 32 个 RAM</h3><p>怎样选择测试算法，并把算法变成受面积、时序和诊断能力约束的 MBIST？</p></div>
  <div><span class="number">03</span><h3>冗余修复决策</h3><p>已有故障位图和少量备用行列，能否修复这颗芯片，最终成品率是否真的提高？</p></div>
</div>

<div class="callout">测试判断阵列是否失败；诊断说明失败发生在哪里、属于什么类型；修复决定是否值得消耗备用资源。</div>

---

# 每节课使用同一张教学模板

<div class="lesson-template">
  <div><strong>1 · 工单 0–5′</strong><span>从良率、面积或修复决策进入问题。</span></div>
  <div><strong>2 · 概念 5–15′</strong><span>定义阵列、故障、操作和响应对象。</span></div>
  <div><strong>3 · 机制 15–24′</strong><span>把算法或硬件拆成可复述的流程。</span></div>
  <div><strong>4 · 手算 24–34′</strong><span>计算地址操作、覆盖率或良率。</span></div>
  <div><strong>5 · 边界 34–40′</strong><span>说明模型遗漏、复杂度和资源限制。</span></div>
  <div><strong>6 · 离堂 40–45′</strong><span>完成一道可迁移的理论任务。</span></div>
</div>

<div class="formula"><span class="formula-label">课堂主线</span>故障条件 → 测试序列 → 失败证据 → 诊断/修复决策</div>

---

# 三节课各自交付什么

<div class="grid-3">
  <div class="concept">
    <h3>第一课 · 模型与算法</h3>
    <p>根据故障地图选择算法，能解释地址顺序、读写序列、复杂度和覆盖边界。</p>
  </div>
  <div class="concept">
    <h3>第二课 · 仿真与 MBIST</h3>
    <p>用 RAMSES/TAGS 评价和生成算法，再把算法映射为片内控制器与数据通路。</p>
  </div>
  <div class="concept">
    <h3>第三课 · 诊断与修复</h3>
    <p>从失败位图到 BIRA/BISR，用修复率、面积和成品率共同评价收益。</p>
  </div>
</div>

<span class="source">[1] 8.1–8.5 节、9.1–9.6 节，印刷页 461–551</span>

---

<!-- _class: divider -->
<!-- _header: '' -->

# 第一节课 · 45 分钟

## 良率异常的 SRAM 为什么只在某些背景失败？

<p>从存储器物理结构、故障模型到 March 测试算法。</p>

---

# 工单 1：全 0/全 1 通过，棋盘背景却大量失败

<div class="storyboard">
  <div class="story-card">
    <span class="scene">Scene 01 · Memory Yield Review</span>
    <blockquote>“Solid pattern 良率 98%，checkerboard 掉到 82%。同一批晶圆、同一套地址，为什么只是换了数据背景？”</blockquote>
    <p class="stakes">问题不在“RAM 坏了”这么简单。某种邻接、跳变或地址译码条件只在特定顺序下被激活。</p>
  </div>
  <div class="scene-facts">
    <div class="scene-fact"><strong>已知</strong><span>RAM 尺寸、端口、地址映射、读写时序和失败地址分布。</span></div>
    <div class="scene-fact"><strong>未知</strong><span>失败是单元、译码器、耦合还是动态访问造成。</span></div>
    <div class="scene-fact"><strong>决定</strong><span>选择哪一条测试序列，才能用可承受时间覆盖关键故障。</span></div>
  </div>
</div>

---

# 本课路线：先构造故障，再把故障变成操作

<div class="lecture-roadmap">
  <div>理解阵列结构</div>
  <div>分类故障</div>
  <div>定义激活条件</div>
  <div>构造算法</div>
  <div>计算复杂度</div>
</div>

<div class="exercise">
  <h3>本课核心问题</h3>
  <p>一条算法“测到了 RAM”，究竟测到了哪类故障？它的地址顺序、数据背景和时间条件为什么能够激活这类故障？</p>
</div>

---

# RAM 的功能路径不止存储阵列

<div class="figure-explainer">
  <figure>
    <img src="assets/ch06/ram-architecture.svg" alt="RAM 地址译码、存储阵列、读写外围和控制时序">
  </figure>
  <div class="readout">
    <h3>如何读图</h3>
    <ul>
      <li>地址经行列译码选择存储位置。</li>
      <li>数据通过读写外围进入或离开单元。</li>
      <li>控制与时钟决定访问是否有效。</li>
    </ul>
    <p>测试对象包括 cell、decoder、sense amplifier、write driver、bus 和时序。</p>
  </div>
</div>

<span class="source">[1] 8.2.1 节，印刷页 463–465</span>

---

# 先定义一次存储操作包含什么

<div class="definition-box">
  <span class="term">存储操作</span>
  <strong>OP = (类型, 地址, 数据, 时间)</strong>
  <p>类型可为 read、write、refresh、wait；地址决定访问哪个字；数据给出写入值或读期望；时间决定何时采样。</p>
</div>

<div class="grid-3">
  <div class="concept"><h3>地址</h3><p>不是抽象索引，最终映射到行、列和 bank。</p></div>
  <div class="concept"><h3>数据</h3><p>包含字级背景与每个位的位置关系。</p></div>
  <div class="concept"><h3>时间</h3><p>包含访问周期、等待、刷新和保持窗口。</p></div>
</div>

<span class="source">[1] 8.1–8.2 节，印刷页 461–466</span>

---

# 地址译码故障表现为“访问错位”

<div class="grid-2">
  <div class="concept">
    <h3>地址不可访问</h3>
    <ul>
      <li>某个地址无法选中任何单元。</li>
      <li>某个单元无法由任何地址访问。</li>
    </ul>
  </div>
  <div class="concept">
    <h3>地址多访问与别名</h3>
    <ul>
      <li>一个地址同时选中多个单元。</li>
      <li>多个地址访问同一个单元。</li>
      <li>表现依赖数据背景与其他端口活动。</li>
    </ul>
  </div>
</div>

<div class="callout">地址译码故障不能通过“每个地址读一次”自动排除；必须比较写入值与读回值，并覆盖不同地址位和邻接状态。</div>

<span class="source">[1] 8.2.1 节，印刷页 463–465</span>

---

# 周边电路故障常被抽象为阵列故障，但物理位置不同

<div class="compare">
  <div class="compare-panel">
    <h3>物理对象</h3>
    <p>cell、row decoder、column mux、sense amplifier、write driver、bitline、wordline、control timing。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>功能模型</h3>
    <p>把周边异常投影成固定型、跳变、保持、耦合或地址故障，便于构造统一测试算法。</p>
  </div>
</div>

<div class="callout warning">逻辑诊断得到“某 cell 故障”时，不必然意味着硅片上的 cell 本身损坏；可能来自译码器、sense amplifier 或时序。</div>

---

# 故障记号把“允许状态”和“错误结果”写在一起

<div class="formula">
  <span class="formula-label">一般记号</span>
  &lt;S / F&gt;：满足激活条件 S 时，输出呈现错误值 F
</div>

<div class="grid-3">
  <div class="concept"><h3>S</h3><p>可以是任意状态、0、1、上升跳变 ↑、下降跳变 ↓，或访问顺序。</p></div>
  <div class="concept"><h3>F</h3><p>一般记号中只表示故障后的 0 或 1；反相行为使用 CFin 等专用故障记号。</p></div>
  <div class="concept"><h3>上下文</h3><p>还需给出地址方向、攻击者位置、保持时间和操作历史。</p></div>
</div>

<span class="source">[1] 8.2.1 节，印刷页 465</span>

---

# 固定型和开路故障

<div class="grid-3">
  <div class="concept">
    <h3>Stuck-at-0</h3>
    <p><code>&lt;∀ / 0&gt;</code>：无论写 0 还是写 1，读回都是 0。</p>
  </div>
  <div class="concept">
    <h3>Stuck-at-1</h3>
    <p><code>&lt;∀ / 1&gt;</code>：无论写入值如何，读回都是 1。</p>
  </div>
  <div class="concept">
    <h3>Stuck-open</h3>
    <p>单元或路径无法正常访问；读出可能保留或暴露上一次读取的数据。只有 SAF 与读写历史无关。</p>
  </div>
</div>

<div class="callout">全 0 与全 1 背景可检测稳定固定型；SOF 还要检查访问是否发生，以及读回是否来自旧数据。</div>

<span class="source">[1] 8.2.1 节，印刷页 465</span>

---

# 跳变故障依赖写入历史

<div class="grid-2">
  <div class="concept">
    <h3>上升跳变故障</h3>
    <p><code>&lt;↑ / 0&gt;</code>：先写 0，再写 1，读回仍为 0。</p>
  </div>
  <div class="concept">
    <h3>下降跳变故障</h3>
    <p><code>&lt;↓ / 1&gt;</code>：先写 1，再写 0，读回仍为 1。</p>
  </div>
</div>

<div class="formula">
  <span class="formula-label">必要操作</span>
  初始化 → 反向写 → 立即读回
</div>

<p>只写一次 0 和一次 1 不代表覆盖两种跳变；必须控制操作顺序并检查跳变后的状态。</p>

<span class="source">[1] 8.2.1 节，印刷页 465–466</span>

---

# 读出历史与保持时间形成动态故障

<div class="compare">
  <div class="compare-panel">
    <h3>Read disturb</h3>
    <p>重复读取会使单元状态发生翻转；随后读回时返回错误值。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>Data retention / recovery</h3>
    <p>保持窗口、刷新、sense amplifier 饱和或地址译码恢复时间参与故障激活。</p>
  </div>
</div>

<div class="callout warning">无等待的 March 序列通常不能证明保持与恢复条件已覆盖；动态故障需要显式引入 pause、refresh 或操作间隔。</div>

<span class="source">[1] 8.2.2 节，印刷页 465–466</span>

---

# 耦合故障由一个单元影响另一个单元

<div class="grid-3">
  <div class="concept">
    <h3>CFin · 反相耦合</h3>
    <p>攻击者发生指定跳变时，受害者值反相。</p>
  </div>
  <div class="concept">
    <h3>CFid · 幂等耦合</h3>
    <p>攻击者跳变把受害者强制为确定值。</p>
  </div>
  <div class="concept">
    <h3>CFst · 状态耦合</h3>
    <p>攻击者只要处于指定状态，就能强制受害者。</p>
  </div>
</div>

<div class="formula">
  <span class="formula-label">多单元形式</span>
  &lt;S₁, S₂, …, Sₘ₋₁, Sₘ / F&gt;
</div>

<span class="source">[1] 8.2.1 节，印刷页 465；第 9 章表 9.1，印刷页 519–520</span>

---

# 耦合故障必须记录攻击者与受害者的空间关系

<div class="workflow">
  <div class="flow">
    <div class="flow-step">先访问攻击者</div>
    <div class="flow-step">满足状态或跳变</div>
    <div class="flow-step">访问受害者</div>
    <div class="flow-step">比较错误值</div>
  </div>
</div>

<div class="grid-3">
  <div class="concept"><h3>顺序</h3><p>攻击者先于受害者，还是相反？</p></div>
  <div class="concept"><h3>位置</h3><p>地址更大、更小、同行或同列？</p></div>
  <div class="concept"><h3>值</h3><p>攻击状态、跳变方向和受害者原值分别是什么？</p></div>
</div>

<span class="source">[1] 8.2.1 节，印刷页 465；9.2 节，印刷页 519–520</span>

---

# 一张故障地图把模型翻译成测试条件

<div class="figure-explainer">
  <figure>
    <img src="assets/ch06/ram-fault-map.svg" alt="RAM 地址、单元、跳变、保持、耦合、动态与端口故障地图">
  </figure>
  <div class="readout">
    <h3>如何读图</h3>
    <ul>
      <li>上半部分是静态与半动态故障类别。</li>
      <li>下半部分引入地址关系、访问历史和物理版图。</li>
      <li>每个类别都需要不同的数据背景或时间条件。</li>
    </ul>
  </div>
</div>

---

# 算法评价至少同时看三件事

<div class="grid-3">
  <div class="metric"><h3>检测</h3><strong>覆盖</strong><p>目标故障集合是否都被激励并观察到？</p></div>
  <div class="metric"><h3>诊断</h3><strong>分辨</strong><p>失败地址、操作和响应能否区分故障类型与位置？</p></div>
  <div class="metric"><h3>成本</h3><strong>操作数</strong><p>测试时间、数据背景、地址方向和外部开销是否可承受？</p></div>
</div>

<div class="callout question">“覆盖率高”与“可诊断”不是同义词；算法可能检测到一个故障，却只留下无法区分位置的单一失败位。</div>

<span class="source">[1] 8.2.3 节，印刷页 466–469</span>

---

# MSCAN 用最少的背景检查固定型

<div class="bitstream">
  <span class="label">sequence</span>w0 → r0 → w1 → r1<br>
  <span class="label">operations</span>N + N + N + N = 4N<br>
  <span class="label">target</span>稳定 stuck-at 0/1
</div>

<div class="grid-2">
  <div class="concept"><h3>优势</h3><p>结构简单、线性复杂度，适合作为基础检查。</p></div>
  <div class="concept"><h3>不足</h3><p>无法覆盖全部跳变、邻接、耦合和动态故障。</p></div>
</div>

<span class="source">[1] 8.2.3 节，表 8.1，印刷页 466–468</span>

---

# Checkerboard 用交错的 0/1 制造邻接背景

<div class="bitstream">
  <span class="label">background A</span>0 1 0 1 0 1<br>
  <span class="label">background B</span>1 0 1 0 1 0<br>
  <span class="label">after write</span>暂停 / 等待 → 全阵列读回
</div>

<div class="callout">Checkerboard 的效果取决于物理行列映射；逻辑地址相邻不保证版图上相邻。</div>

<span class="source">[1] 8.2.3 节，图 8.1–8.3，印刷页 467–469</span>

---

# 物理邻接必须从版图得到

<div class="compare">
  <div class="compare-panel">
    <h3>逻辑地址视图</h3>
    <p>地址 0、1、2、3 看起来连续，但可被 address scrambling 映射到不同 bank、行或列。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>物理版图视图</h3>
    <p>位线、字线、折叠阵列和 mux 结构决定真正的邻接关系。</p>
  </div>
</div>

<div class="callout warning">没有版图或地址映射时，只能把邻接故障当成保守模型，不能断言某个背景已覆盖物理最坏情况。</div>

---

# GALPAT 逐一把一个“基元单元”与全阵列比较

<div class="flow">
  <div class="flow-step">全阵列写背景</div>
  <div class="flow-step">翻转基元单元</div>
  <div class="flow-step">遍历其他单元</div>
  <div class="flow-step">读回基元单元</div>
  <div class="flow-step">对所有基元重复</div>
</div>

<div class="formula">
  <span class="formula-label">复杂度</span>
  O(N²)
</div>

<p>覆盖和定位能力强，但大容量量产测试时间不可接受；更适合小阵列分析或算法参照。</p>

<span class="source">[1] 8.2.3 节，印刷页 468–469</span>

---

# Butterfly 与 MOVI 在覆盖、时间和额外观察之间取舍

<div class="grid-2">
  <div class="concept">
    <h3>Butterfly</h3>
    <p>约 O(N log N)，从 GALPAT 简化，重点覆盖地址与固定型问题。</p>
  </div>
  <div class="concept">
    <h3>MOVI</h3>
    <p>约 O(N log N)，可用于功能测试，也可观察最佳/最差访问时间。</p>
  </div>
</div>

<div class="callout question">若生产测试只要求固定型和跳变，为什么要为 GALPAT 的更强覆盖付出平方级时间？</div>

<span class="source">[1] 表 8.1，印刷页 466–468</span>

---

# March 记号把算法写成紧凑操作语言

<div class="definition-box">
  <span class="term">March element</span>
  <strong>方向 + 每地址连续读写序列</strong>
  <p>⇑ 表示地址递增，⇓ 表示递减，&amp; 表示方向无关；r0/r1 为期望读值，w0/w1 为写入值。单元跳变仍用 ↑/↓ 表示。</p>
</div>

<div class="grid-3">
  <div class="concept"><h3>元素</h3><p>例如 ⇑(r0,w1)：地址升序时先读 0，再写 1。</p></div>
  <div class="concept"><h3>序列</h3><p>多个元素按顺序组成完整 March 测试。</p></div>
  <div class="concept"><h3>长度</h3><p>每地址的操作数乘 N，得到算法操作量。</p></div>
</div>

<span class="source">[1] 8.2.4 节，表 8.2，印刷页 469–471</span>

---

# March C- 由六段组成

<div class="figure-explainer">
  <figure>
    <img src="assets/ch06/march-timeline.svg" alt="March C- 的初始化、升序、降序和最终读操作">
  </figure>
  <div class="readout">
    <h3>如何读图</h3>
    <ul>
      <li>第一段建立全 0 背景。</li>
      <li>中间四段交替覆盖上升与下降跳变。</li>
      <li>最后一段确认恢复后的值。</li>
    </ul>
    <p>每地址共 10 次操作，因此复杂度是 10N。</p>
  </div>
</div>

<span class="source">[1] 8.2.4 节，表 8.2，印刷页 469–471</span>

---

# 手算：1K×8 SRAM 的 March C- 操作数

<div class="worked-box">
  <div class="worked-step"><b>1</b><p><strong>地址数</strong> 1K = 2¹⁰ = 1024 个地址。</p></div>
  <div class="worked-step"><b>2</b><p><strong>每地址</strong> March C- 为 10 次 read/write 操作。</p></div>
  <div class="worked-step"><b>3</b><p><strong>总操作</strong> 1024 × 10 = 10,240 次存储操作。</p></div>
  <div class="worked-step"><b>4</b><p><strong>时间估算</strong> 若每次访问平均 2 个时钟周期，约需 20,480 个测试时钟；刷新与等待另计。</p></div>
</div>

<div class="callout warning">“10N”统计存储操作，不等同于 ATE 时间；端口宽度、总线、page mode、刷新和比较开销都会改变实际时间。</div>

---

# 字导向 RAM 还需要字内数据背景

<div class="compare">
  <div class="compare-panel">
    <h3>字内耦合</h3>
    <p>同一个 word 内不同 bit 之间可能互相影响；写整字操作可能掩盖或激活不同耦合方向。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>背景字</h3>
    <p>0000、1111、0101、0011 等背景改变位间邻接关系；背景越多，覆盖潜力与测试时间同时增加。</p>
  </div>
</div>

<div class="formula">
  <span class="formula-label">Cocktail-March 例子</span>
  [12 + 5 log₂B]N，B 为字长
</div>

<span class="source">[1] 8.2.5–8.2.6 节，表 8.10，印刷页 471–475、485–488</span>

---

# 多端口 RAM 增加并发访问故障

<div class="grid-2">
  <div class="concept">
    <h3>端口间字线短路 WSF</h3>
    <p>两个端口同时访问时，读出可能表现为 AND/OR 或访问干扰。</p>
  </div>
  <div class="concept">
    <h3>端口间位线短路 BSF</h3>
    <p>一个端口可能返回多个单元的组合值，形成地址别名或数据污染。</p>
  </div>
</div>

<div class="callout warning">重复单端口 March 只能覆盖端口内部行为；多端口故障必须安排并发、同列或相邻地址访问。</div>

<span class="source">[1] 8.2.7 节，图 8.6–8.8，印刷页 473–475</span>

---

# 多端口故障规模为什么迅速膨胀

<div class="formula">
  <span class="formula-label">无版图信息时的枚举</span>
  WSF 可到 O(N³)，BSF 可到 O(N²)
</div>

<div class="grid-2">
  <div class="concept"><h3>攻击组合</h3><p>端口数、地址对、数据背景和并发时序共同相乘。</p></div>
  <div class="concept"><h3>版图约束</h3><p>地址扰乱与物理行列知识可剪掉不可能相邻的组合。</p></div>
</div>

<span class="source">[1] 8.2.7 节，印刷页 473–475</span>

---

# 覆盖解释：算法名称不是故障证明

<div class="misconception">
  <strong>常见误解：</strong>“跑了 March C-，所以 RAM 的所有故障都测到了。”
</div>

<div class="grid-3">
  <div class="concept"><h3>需要目标集合</h3><p>SAF、TF、CF、地址故障、保持故障分别有不同覆盖结论。</p></div>
  <div class="concept"><h3>需要前提</h3><p>故障是链接还是非链接、单端口还是多端口、静态还是动态。</p></div>
  <div class="concept"><h3>需要证据</h3><p>覆盖结论应来自定理、故障仿真或实验，不来自名字熟悉。</p></div>
</div>

---

# 第一课小结

<div class="takeaways">
  <li>RAM 的功能模型包括阵列、译码器、读写外围和时序。</li>
  <li>固定型、跳变、保持、读干扰、耦合、端口和动态故障要求不同条件。</li>
  <li>MSCAN、Checkerboard、GALPAT、March 在覆盖、复杂度和诊断能力上取舍不同。</li>
  <li>March 元素必须按地址顺序连续执行；操作数不等于实际测试时间。</li>
  <li>字导向和多端口 RAM 不能只重复单端口测试。</li>
</div>

---

# 离堂题 1：为异常批次选择算法

<div class="exit-card">
  <h2>Checkerboard 失败、Solid pattern 通过</h2>
  <ol>
    <li>这组结果优先提示哪些故障类别？</li>
    <li>为什么不能直接断言是某一个 cell 的固定型故障？</li>
    <li>选择 March C- 还是增加邻接背景？依据是什么？</li>
    <li>为一个 1K×8 RAM 计算 March C- 的存储操作数。</li>
    <li>还需要什么版图或时序信息才能证明物理最坏邻接？</li>
  </ol>
</div>

---

<!-- _class: divider -->
<!-- _header: '' -->

# 第二节课 · 45 分钟

## 32 个嵌入式 SRAM 如何在面积与时序内完成测试？

<p>从故障仿真、算法生成到 MBIST 硬件实现。</p>

---

# 工单 2：算法选完了，怎么放进 SoC？

<div class="storyboard">
  <div class="story-card">
    <span class="scene">Scene 02 · SoC DFT Review</span>
    <blockquote>“有 32 个 SRAM、6 种架构、两条时钟域。每个 RAM 独立配一套 MBIST 会超面积，共享控制器又怕测试时间失控。”</blockquote>
    <p class="stakes">从“算法对”推进到“算法可执行、响应可判断、面积与时间可接受”。</p>
  </div>
  <div class="scene-facts">
    <div class="scene-fact"><strong>对象</strong><span>不同容量、字长、端口、电源域与访问延迟的 SRAM。</span></div>
    <div class="scene-fact"><strong>约束</strong><span>共享控制器、测试时间、峰值功耗和诊断数据量。</span></div>
    <div class="scene-fact"><strong>交付</strong><span>MBIST 架构、算法表、时序预算和故障响应路径。</span></div>
  </div>
</div>

---

# 本课路线：评价、生成、实现

<div class="lecture-roadmap">
  <div>定义测试目标</div>
  <div>仿真复杂性</div>
  <div>RAMSES 评价</div>
  <div>TAGS 生成</div>
  <div>MBIST 实现</div>
</div>

<div class="exercise">
  <h3>本课核心问题</h3>
  <p>怎样证明一个 March 序列不仅“看起来合理”，而且覆盖目标模型、满足长度预算并能被片内硬件正确执行？</p>
</div>

---

# 存储器测试的四个约束同时存在

<div class="grid-2">
  <div class="concept">
    <h3>质量约束</h3>
    <p>目标故障集合、必要故障覆盖率、诊断分辨率和保持/老化要求。</p>
  </div>
  <div class="concept">
    <h3>生产约束</h3>
    <p>测试时间、测试数据量、并发功耗、ATE 通道和失效记录带宽。</p>
  </div>
  <div class="concept">
    <h3>设计约束</h3>
    <p>MBIST 面积、时序收敛、时钟域、电源域和存储器接口适配。</p>
  </div>
  <div class="concept">
    <h3>维护约束</h3>
    <p>诊断能力、修复流程、现场在役测试和后续工艺切换。</p>
  </div>
</div>

---

# 顺序故障仿真直观但代价很高

<div class="flow">
  <div class="flow-step">注入一个故障</div>
  <div class="flow-step">重放全部操作</div>
  <div class="flow-step">比较响应</div>
  <div class="flow-step">记录检测状态</div>
  <div class="flow-step">下一个故障</div>
</div>

<div class="formula">
  <span class="formula-label">顺序仿真量级</span>
  T = k × s
</div>

<p>k 是故障数，s 是测试序列操作数。N 个单元的静态故障与 10N March 组合，已经达到 O(N²)。</p>

<span class="source">[1] 8.3.1 节，印刷页 476–477</span>

---

# RAMSES 用故障描述符与状态标志代替逐个真仿真

<div class="definition-box">
  <span class="term">四个描述符要素</span>
  <strong>AGR · VTM · SPT · RCV</strong>
  <p>AGR 定义激活条件，VTM 定义可观察操作，SPT 定义空间关系，RCV 定义恢复/清除条件。</p>
</div>

<div class="grid-3">
  <div class="concept"><h3>优点</h3><p>新增模型常常只增加描述符，不重写通用仿真循环。</p></div>
  <div class="concept"><h3>输出</h3><p>为每个故障模型给出是否被覆盖的统计。</p></div>
  <div class="concept"><h3>边界</h3><p>描述符必须准确表达模型的激活、观察和恢复条件。</p></div>
</div>

<span class="source">[1] 8.3.2 节，表 8.6，印刷页 477–480</span>

---

# RAMSES 的仿真状态是什么

<div class="grid-3">
  <div class="concept"><h3>写后状态</h3><p>W0/W1 表示当前单元曾被写为 0/1。</p></div>
  <div class="concept"><h3>跳变历史</h3><p>UTR/DTR 记录上升或下降跳变是否发生。</p></div>
  <div class="concept"><h3>读出状态</h3><p>LRV/LWV 等标志记录最近读过、写过的值。</p></div>
</div>

<div class="callout">故障效果由标志匹配推导，不需要真的把受害者单元改坏；这让大量故障模型可以共享一次算法遍历。</div>

<span class="source">[1] 8.3.2 节，印刷页 477–480</span>

---

# 手算 2：RAMSES 如何识别 CFin 的上升攻击

<div class="worked-box">
  <div class="worked-step"><b>1</b><p><strong>初始化</strong> 单元 0–3 全为 0。</p></div>
  <div class="worked-step"><b>2</b><p><strong>攻击</strong> 单元 0 执行 R0 后 W1，记录一个上升跳变。</p></div>
  <div class="worked-step"><b>3</b><p><strong>标记</strong> CFin 描述符匹配第一个条件，写 1 后单元 0 成为候选攻击者。</p></div>
  <div class="worked-step"><b>4</b><p><strong>观察</strong> 如果之后单元 2 的读值出现 1，则“单元 0 → 单元 2”的候选被标记可见。</p></div>
  <div class="worked-step"><b>5</b><p><strong>结论</strong> 只证明该算法覆盖了“单元 0 攻击其他单元”这一类实例，不是物理良率结论。</p></div>
</div>

<span class="source">[1] 8.3.2 节，图 8.10–8.12，印刷页 477–480</span>

---

# RAMSES 能给出可解释覆盖，但不会替你做算法选择

<div class="grid-2">
  <div class="concept">
    <h3>能回答</h3>
    <p>某个测试是否覆盖目标故障类型？在哪个操作/位置关系下检测？</p>
  </div>
  <div class="concept">
    <h3>不能回答</h3>
    <p>该算法是否最省时间、是否适合特定 MBIST 时序、是否能修复、是否能定位到唯一 cell。</p>
  </div>
</div>

<div class="callout warning">覆盖模型正确不等于实际测试有效；模型漏掉的缺陷类型不会出现在覆盖率分母中。</div>

<span class="source">[1] 8.3.2 节，印刷页 477–482</span>

---

# TAGS 用“扩展模板 → 评价 → 过滤”生成测试

<div class="figure-explainer">
  <figure>
    <img src="assets/ch06/ramses-tags.svg" alt="RAMSES 评价已有测试、TAGS 扩展模板并筛选算法">
  </figure>
  <div class="readout">
    <h3>如何读图</h3>
    <ul>
      <li>TAGS 生成候选 March 模板。</li>
      <li>模板必须补充地址顺序、数据背景和时序。</li>
      <li>RAMSES 评估候选的目标故障覆盖。</li>
    </ul>
    <p>搜索空间大，关键是过滤器而不是盲目枚举。</p>
  </div>
</div>

<span class="source">[1] 8.3.3 节，印刷页 480–482</span>

---

# TAGS 的搜索需要剪枝，否则模板空间爆炸

<div class="grid-3">
  <div class="concept"><h3>扩展</h3><p>在已有模板中加入读、写、跳变或不同地址方向。</p></div>
  <div class="concept"><h3>评价</h3><p>用 RAMSES 得到目标故障覆盖率和可诊断信息。</p></div>
  <div class="concept"><h3>淘汰</h3><p>删除被更强模板支配、没有新增覆盖或代价过高的候选。</p></div>
</div>

<div class="callout">TAGS 不是“自动找到唯一最优算法”；它是在目标函数、故障模型和搜索预算下寻找可接受候选。</div>

<span class="source">[1] 8.3.3 节，印刷页 480–482</span>

---

# 长度越长不等于所有覆盖按比例上升

<div class="compare">
  <div class="compare-panel">
    <h3>阈值效应</h3>
    <p>某类故障可能一直未覆盖，直到出现一个特定的读、写和地址方向组合。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>平台效应</h3>
    <p>在目标故障已经覆盖之后继续增加操作，可能只增加测试时间而没有质量收益。</p>
  </div>
</div>

<div class="callout question">若 8N 与 12N 算法都覆盖当前关键故障，还应比较什么？</div>

---

# 算法选择是多目标决策

<div class="grid-3">
  <div class="metric"><h3>覆盖率</h3><strong>目标</strong><p>是否覆盖产品关心的故障模型。</p></div>
  <div class="metric"><h3>时间</h3><strong>成本</strong><p>操作数 × 访问周期 + 刷新/等待。</p></div>
  <div class="metric"><h3>诊断</h3><strong>证据</strong><p>是否保留失败地址、操作序号和响应。</p></div>
</div>

<div class="callout warning">不应用某一个“经典 March 名字”替代算法选择记录；必须写出目标故障、序列、背景、复杂度和限制。</div>

---

# MBIST 规格必须适配存储宏，不是适配一个抽象数组

<div class="grid-2">
  <div class="concept">
    <h3>接口规格</h3>
    <ul>
      <li>地址位宽、字长、端口数量、bank 结构。</li>
      <li>时钟、建立保持、read latency、write mask。</li>
      <li>低功耗、刷新、保持和测试模式。</li>
    </ul>
  </div>
  <div class="concept">
    <h3>测试规格</h3>
    <ul>
      <li>SAF/TF/CF/动态故障集合。</li>
      <li>March 序列、数据背景与地址方向。</li>
      <li>终止策略、错误记录、修复接口。</li>
    </ul>
  </div>
</div>

<span class="source">[1] 8.4 节，印刷页 488–495</span>

---

# MBIST 的基本数据通路

<div class="figure-explainer">
  <figure>
    <img src="assets/ch06/mbist-architecture.svg" alt="MBIST 控制器、序列器、测试图形生成器、RAM、比较器和诊断修复接口">
  </figure>
  <div class="readout">
    <h3>如何读图</h3>
    <ul>
      <li>Controller 选择模式并启动测试。</li>
      <li>Sequencer 生成地址和操作顺序。</li>
      <li>TPG/Timing 生成数据、控制波形和等待。</li>
      <li>Compare 记录 pass/fail 与诊断数据。</li>
    </ul>
  </div>
</div>

<span class="source">[1] 8.4 节，图 8.23 一带，印刷页 488–495</span>

---

# 一个 March 元素如何变成多周期存储波形？

<div class="grid-2">
  <div class="compare-panel">
    <h3>算法层</h3>
    <p><code>r0w1</code> 看起来只有“读一次、写一次”。</p>
    <p>但每个动作都需要地址、控制、数据与观察窗口。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>物理层</h3>
    <p>读周期包含地址建立、使能、访问延迟和比较；写周期包含数据建立、write pulse 与恢复。</p>
  </div>
</div>

<div class="flow">
  <div class="flow-step">地址有效</div>
  <div class="flow-step">读使能</div>
  <div class="flow-step">等待访问延迟</div>
  <div class="flow-step">比较</div>
  <div class="flow-step">写使能与恢复</div>
</div>

<span class="source">[1] 8.4.1–8.4.3 节，印刷页 489–500</span>

---

# Controller 与 Sequencer 不是同一件事

<div class="compare">
  <div class="compare-panel">
    <h3>Controller</h3>
    <p>处理测试模式、启动/停止、时钟切换、错误处理和诊断/修复入口。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>Sequencer</h3>
    <p>按 March 元素产生地址方向、读写命令与操作顺序，不负责全局测试策略。</p>
  </div>
</div>

<div class="callout">将两层混在一起会让共享控制器、诊断模式和多个存储宏的适配变得困难。</div>

<span class="source">[1] 8.4.1–8.4.3 节，印刷页 489–500</span>

---

# TPG 需要同时生成地址、数据与控制

<div class="grid-3">
  <div class="concept"><h3>地址生成</h3><p>升序、降序、行/列遍历、page mode 和 bank 选择。</p></div>
  <div class="concept"><h3>数据生成</h3><p>全 0/1、棋盘、交替位和字内数据背景。</p></div>
  <div class="concept"><h3>控制与时序</h3><p>读/写、使能、write mask、等待和刷新。</p></div>
</div>

<div class="formula">
  <span class="formula-label">测试时间近似</span>
  T<sub>test</sub> ≈ 操作数 × 每操作周期 × 时钟周期 + 刷新/等待
</div>

<span class="source">[1] 8.4.1–8.4.3 节，印刷页 489–499</span>

---

# 接口时序错误会把“算法正确”变成“片上执行失败”

<div class="grid-2">
  <div class="concept">
    <h3>同步接口</h3>
    <p>地址、数据、使能和 compare enable 必须在正确的时钟边沿有效。</p>
  </div>
  <div class="concept">
    <h3>异步/特殊宏</h3>
    <p>可能要求固定恢复时间、write pulse、read latency 或特殊刷新顺序。</p>
  </div>
</div>

<div class="callout warning">正常模式必须让 BIST 输出进入非驱动/高阻状态；测试模式必须避免与存储器或功能逻辑发生驱动冲突。</div>

<span class="source">[1] 8.4.1–8.4.3 节，印刷页 489–499</span>

---

# 比较器与错误记录点决定“检测”还是“诊断”

<div class="compare">
  <div class="compare-panel">
    <h3>只做检测</h3>
    <p>read data 与 expected data 比较，任何差异令 pass/fail 失败，可立即停止或完成全测试。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>支持诊断</h3>
    <p>保存失败地址、操作序号、期望值、实际值；多个失败需要继续测试。</p>
  </div>
</div>

<div class="callout question">如果第一个错误就停止，你能否完成冗余修复？多数情况下不能。</div>

<span class="source">[1] 8.4 节、第 9 章 9.1 节，印刷页 488–495、517–525</span>

---

# 多个 RAM 共享控制器能省面积，但不能省接口适配

<div class="grid-3">
  <div class="metric"><h3>共享</h3><strong>Controller</strong><p>测试模式、状态机和全局错误处理可共用。</p></div>
  <div class="metric"><h3>可按需共享</h3><strong>Sequencer</strong><p>同族算法与相近时序可复用，调度需要协调。</p></div>
  <div class="metric"><h3>通常独立</h3><strong>TPG/Compare</strong><p>数据宽度、地址空间和诊断记录与每个存储宏相关。</p></div>
</div>

<span class="source">[1] 8.4.3–8.4.4 节，印刷页 493–508</span>

---

# BIST 模式不只一种

<div class="grid-2">
  <div class="concept">
    <h3>功能与算法模式</h3>
    <p>March、checkerboard、solid、保持、刷新和保持时间测试。</p>
  </div>
  <div class="concept">
    <h3>制造与维护模式</h3>
    <p>诊断模式、修复模式、老化/压力模式、低功耗模式和现场自检。</p>
  </div>
</div>

<div class="callout">模式越多，控制器和测试时间越复杂；必须明确每种模式的目标故障和输出证据。</div>

<span class="source">[1] 8.4 节，印刷页 488–508</span>

---

# 手算 3：MBIST 时间预算

<div class="worked-box">
  <div class="worked-step"><b>1</b><p><strong>对象</strong> 1K×8 RAM，March C- 为 10,240 次存储操作。</p></div>
  <div class="worked-step"><b>2</b><p><strong>每操作</strong> 同步接口 2 个测试时钟，共 20,480 个时钟。</p></div>
  <div class="worked-step"><b>3</b><p><strong>刷新</strong> 每 64 个操作插入 1 个等待，增加约 160 个等待。</p></div>
  <div class="worked-step"><b>4</b><p><strong>结论</strong> 理论时间约为 20,640 个测试时钟；实际还需加模式切换、诊断卸载和时钟域同步。</p></div>
</div>

<div class="callout warning">这个计算只说明预算方法，不代表任何工艺或存储宏的实测时间。</div>

---

# 面积、测试时间与诊断能力互相制约

<div class="grid-3">
  <div class="metric"><h3>面积</h3><strong>资源</strong><p>共享控制省门数，但接口适配和诊断存储仍会增长。</p></div>
  <div class="metric"><h3>时间</h3><strong>操作</strong><p>更长算法、更多背景和并发端口覆盖增加周期。</p></div>
  <div class="metric"><h3>诊断</h3><strong>证据</strong><p>保存更多失败记录与操作上下文提高分辨率，也增加存储/引脚。</p></div>
</div>

<div class="callout question">为什么不能只看“MBIST 门数”评价一个方案？</div>

---

# 常见误区：BIST 会自动解决测试与诊断

<div class="misconception">
  <strong>常见误解：</strong>“逻辑和存储器都插入 BIST，所以测试问题已经解决。”
</div>

<div class="grid-2">
  <div class="concept"><h3>BIST 负责</h3><p>片内生成激励、执行算法、比较响应并输出摘要。</p></div>
  <div class="concept"><h3>仍需定义</h3><p>测试目标、故障模型、复位、时钟、诊断记录、修复策略和质量判据。</p></div>
</div>

---

# 第二课小结

<div class="takeaways">
  <li>顺序故障仿真用重放全部操作评价算法，但可达到 O(N²) 或更高。</li>
  <li>RAMSES 把故障模型写成可共享的描述符和状态匹配。</li>
  <li>TAGS 用模板扩展、仿真评价和剪枝生成候选测试。</li>
  <li>MBIST 必须适配具体存储宏接口，并明确控制、序列、TPG、比较和诊断路径。</li>
  <li>面积、测试时间和诊断能力必须共同优化。</li>
</div>

---

# 离堂题 2：为 32 个 RAM 选择共享策略

<div class="exit-card">
  <h2>从算法到 MBIST 数据通路</h2>
  <ol>
    <li>哪些逻辑可以共享，哪些必须按 RAM 独立？</li>
    <li>两个 RAM 的地址数和字长不同，如何比较测试时间？</li>
    <li>若只保存第一个失败，是否足够支持 BIRA？</li>
    <li>给出一种需要新增诊断模式的原因。</li>
    <li>为一个小 RAM 计算某 March 算法的操作数和时钟预算。</li>
  </ol>
</div>

---

# 从 BIST 失败到“能否修复”的问题

<div class="callout question">MBIST 报了 FAIL，只说明至少一个读操作与期望不一致。要修复芯片，还缺少什么？</div>

<div class="grid-3">
  <div class="concept"><h3>位置</h3><p>哪个地址、哪个 bit、哪个端口发生错误？</p></div>
  <div class="concept"><h3>类型</h3><p>SAF、TF、耦合、保持或读破坏？</p></div>
  <div class="concept"><h3>资源</h3><p>备用行、备用列或屏蔽是否足以覆盖整个故障集合？</p></div>
</div>

---

<!-- _class: divider -->
<!-- _header: '' -->

# 第三节课 · 45 分钟

## 一张故障位图能否换来一颗可出货的芯片？

<p>从故障位置指示、冗余分析到 BIRA/BISR 与成品率。</p>

---

# 工单 3：备用行只剩两行，这颗芯片还能救吗？

<div class="storyboard">
  <div class="story-card">
    <span class="scene">Scene 03 · Failure Analysis and Repair</span>
    <blockquote>“这颗 die 的 SRAM 有 9 个错误单元，备用行列只剩两行一列。修不修？修完能通过吗？真的值得增加 BISR 面积吗？”</blockquote>
    <p class="stakes">交付物不只是修复算法，还要包括修复后容量、残余错误、硬件面积和最终成品率。</p>
  </div>
  <div class="scene-facts">
    <div class="scene-fact"><strong>输入</strong><span>失败地址、操作序号、读取值、备用资源结构。</span></div>
    <div class="scene-fact"><strong>约束</strong><span>备用资源有限，BISR 自身也占面积并可能有缺陷。</span></div>
    <div class="scene-fact"><strong>验证</strong><span>修复后仍需重测，确认映射正确且剩余故障可接受。</span></div>
  </div>
</div>

---

# 本课路线：从错误位图到修复后成品率

<div class="lecture-roadmap">
  <div>记录诊断证据</div>
  <div>分析故障形状</div>
  <div>分配备用资源</div>
  <div>验证重映射</div>
  <div>计算净收益</div>
</div>

<div class="exercise">
  <h3>本课核心问题</h3>
  <p>怎样把一个逻辑失败地址变成可执行的备用资源分配，并证明修复率、残余错误和面积代价之间的关系？</p>
</div>

---

# 故障位图比“有一个失败”更有信息

<table>
<tr><th>地址</th><th>故障类型</th><th>空间关系</th><th>候选修复方向</th></tr>
<tr><td>A</td><td>SAF</td><td>row 3</td><td>备用行 / 该列</td></tr>
<tr><td>B</td><td>TF</td><td>row 3</td><td>与 A 共享行</td></tr>
<tr><td>C</td><td>CFin</td><td>row 7, col 4</td><td>行或列</td></tr>
<tr><td>D</td><td>DRF</td><td>整行</td><td>通常必须行修复</td></tr>
</table>

<div class="callout">地址、类型与空间关系的组合决定资源是否“够用”，而不只是故障单元数量。</div>

<span class="source">[1] 第 9 章，9.1–9.3 节，印刷页 517–525</span>

---

# 检测、诊断和修复回答不同问题

<div class="compare">
  <div class="compare-panel">
    <h3>检测</h3>
    <p>是否存在至少一个错误？</p>
    <p>只需要 pass/fail。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>诊断</h3>
    <p>错误发生在哪个地址、哪个操作、属于什么类型？</p>
    <p>需要位置与响应模式。</p>
  </div>
</div>

<div class="callout">修复必须同时满足：资源足够、映射可实现、修复后重测通过、最终产品符合容量/性能要求。</div>

---

# FSI 让 BIST 在失败时留下位置证据

<div class="flow">
  <div class="flow-step">March 序列</div>
  <div class="flow-step">检测失配</div>
  <div class="flow-step">暂停/记录地址</div>
  <div class="flow-step">记录操作与期望值</div>
  <div class="flow-step">继续或卸载</div>
</div>

<div class="definition-box">
  <span class="term">Fault Status Indicator</span>
  <strong>把失败位置和错误 syndrome 串行输出</strong>
  <p>FSI 记录失败地址、session 编号和输出 syndrome；期望响应由当前测试命令和算法推导。</p>
</div>

<span class="source">[1] 9.1–9.3 节，印刷页 517–525</span>

---

# March signature 用读操作编码故障行为

<div class="bitstream">
  <span class="label">operations</span>E0 E1 E2 E3 E4 E5 E6 E7 E8<br>
  <span class="label">fault-free</span>0  0  0  0  0  0  0  0  0<br>
  <span class="label">CFin3</span>0  0  0  <span class="fault-bit">1</span> 0  <span class="fault-bit">1</span> 0  0  0<br>
  <span class="label">signature</span>000101000
</div>

<div class="callout">同一失败位流在不同 March 序列下含义不同，因此签名必须与算法和操作编号一起保存。</div>

<span class="source">[1] 9.4 节，表 9.2，印刷页 524–528</span>

---

# 可诊断率描述“故障类型能否被区分”

<div class="formula">
  <span class="formula-label">Diagnosability ratio</span>
  DR = 可区分故障类型数 / 可检测故障类型总数
</div>

<div class="grid-2">
  <div class="concept">
    <h3>[1] 的说明性例子</h3>
    <p>某算法可区分 10 类、可检测 27 类，则 DR≈37%。</p>
  </div>
  <div class="concept">
    <h3>解释边界</h3>
    <p>DR 提高不等于每个失败 cell 都能唯一定位；多个实例仍可能共享同一 signature。</p>
  </div>
</div>

<span class="source">[1] 9.4 节，图 9.10，印刷页 526–528</span>

---

# 精确耦合诊断需要地址方向

<div class="grid-3">
  <div class="concept"><h3>攻击者地址 A</h3><p>触发错误的单元位置。</p></div>
  <div class="concept"><h3>受害者地址 V</h3><p>被影响的单元位置。</p></div>
  <div class="concept"><h3>关系</h3><p>A&lt;V、A&gt;V、同行、同列或特定距离，改变故障类型和修复策略。</p></div>
</div>

<div class="callout warning">只知道“存在耦合”不足以决定备用资源；错误位图的空间关系必须参与。</div>

<div class="callout question">若两个故障来自同一行，行修复通常比两个列修复更节省吗？不一定，仍取决于备用资源数量和故障分布。</div>

---

# 冗余资源有不同粒度

<div class="grid-2">
  <div class="concept">
    <h3>备用行</h3>
    <p>可替换整行；适合整行失效或共享同行的多个故障，但会消耗较大的修复粒度。</p>
  </div>
  <div class="concept">
    <h3>备用列与列组</h3>
    <p>可替换一个列组或按行段分割的局部列；粒度细但地址存储和控制复杂度增加。</p>
  </div>
</div>

<div class="callout">修复不是简单数坏点；资源形状和故障形状必须匹配。</div>

<div class="figure-explainer compact">
  <figure>
    <img src="assets/ch06/repair-bitmap.svg" alt="共享行、共享列、正交故障和备用行列修复位图">
  </figure>
  <div class="readout">
    <h3>如何读图</h3>
    <ul>
      <li>共享同一行的多个故障可能触发“必须行修复”。</li>
      <li>共享同一列的故障可能触发“必须列修复”。</li>
      <li>没有共享关系的正交故障可灵活分配。</li>
    </ul>
  </div>
</div>

---

# 冗余分析是一个资源分配问题

<div class="formula">
  <span class="formula-label">基本形式</span>
  给定 M×N 阵列、r 个备用行、c 个备用列和故障集合 F，是否存在覆盖全部故障的分配？
</div>

<div class="grid-3">
  <div class="concept"><h3>行分配</h3><p>选择一行，覆盖该行所有故障。</p></div>
  <div class="concept"><h3>列分配</h3><p>选择一列或列段，覆盖该列内故障。</p></div>
  <div class="concept"><h3>资源限制</h3><p>每个备用资源通常只能使用一次。</p></div>
</div>

---

# 先用上界与必要条件排除明显不可修复

<div class="grid-2">
  <div class="concept">
    <h3>正交故障</h3>
    <p>若大量故障彼此不共享行或列，每个至少消耗一个备用资源。</p>
  </div>
  <div class="concept">
    <h3>资源饱和</h3>
    <p>当备用列耗尽时，剩余故障只能由行覆盖；备用行耗尽同理。</p>
  </div>
</div>

<div class="formula">
  <span class="formula-label">概念性条件示例</span>
  F<sub>⊥</sub> &gt; r<sub>a</sub> + c<sub>a</sub> ⇒ 当前剩余资源不足以覆盖全部正交故障
</div>

<p>这不等于修复算法完整，只提供一个保守的提前失败判据。</p>

<span class="source">[1] 9.5.1 节，印刷页 529–531</span>

---

# ESP 用行/列枢轴识别“必须修复”的共享关系

<div class="flow">
  <div class="flow-step">按地址收故障</div>
  <div class="flow-step">匹配行/列枢轴</div>
  <div class="flow-step">标记 essential</div>
  <div class="flow-step">消耗备用资源</div>
  <div class="flow-step">处理正交故障</div>
</div>

<div class="callout">“第二个同故障触发行/列 essential”是一种阈值思想；实际阈值和资源规则由设计约束决定。</div>

<span class="source">[1] 9.5.2 节，印刷页 531–534</span>

---

# ESP 手算：从故障坐标到备用资源

<div class="worked-box">
  <div class="worked-step"><b>1</b><p><strong>输入</strong> (1,0)、(1,6)、(2,4)、(3,4)、(5,1)、(5,2)、(5,4)、(5,6)、(5,7)、(7,3)。</p></div>
  <div class="worked-step"><b>2</b><p><strong>共享关系</strong> row 1、row 5、col 4 多次出现。</p></div>
  <div class="worked-step"><b>3</b><p><strong>分配</strong> 行 1、行 5 与列 4 先用备用资源覆盖。</p></div>
  <div class="worked-step"><b>4</b><p><strong>剩余</strong> 正交故障 (7,3) 再选择一行或一列资源。</p></div>
</div>

<div class="callout warning">这是教材说明性例子，不是任何产品的故障位图。</div>

<span class="source">[1] 9.5.2 节，例 9.1，印刷页 531–534</span>

---

# 修复流程要把 must-repair 与 final-repair 分开

<div class="compare">
  <div class="compare-panel">
    <h3>Must-repair</h3>
    <p>某些故障形状迫使必须使用某一类备用资源；先处理，否则后续分配可能失败。</p>
  </div>
  <div class="compare-panel highlight">
    <h3>Final-repair</h3>
    <p>在剩余资源上处理正交或可灵活分配的故障，目标尽量覆盖更多故障。</p>
  </div>
</div>

<div class="callout">最优修复问题具有组合复杂性，规模增大后常需启发式、分支限界或结构约束。</div>

---

# 备用资源本身也可能有缺陷

<div class="grid-3">
  <div class="concept"><h3>先测备用</h3><p>在分配前验证备用行、备用列和相关访问逻辑可用。</p></div>
  <div class="concept"><h3>再测主阵列</h3><p>收集主阵列故障位图，避免把备用资源故障误当成主阵列故障。</p></div>
  <div class="concept"><h3>最后再验证</h3><p>分配后重新访问映射地址，确认重定向、隔离和剩余容量符合预期。</p></div>
</div>

<div class="callout warning">“存在备用资源”不等于“备用资源可用”；修复率必须建立在备用资源和 BISR 控制逻辑也可测试的前提上。</div>

<span class="source">[1] 9.6.1–9.6.2 节，印刷页 537–541</span>

---

# 列组和分段让备用资源更细，但不是免费

<div class="grid-3">
  <div class="concept"><h3>列组</h3><p>把若干列作为一个可替换单元，降低控制成本。</p></div>
  <div class="concept"><h3>分段</h3><p>按行地址高位把列组拆成局部段，提高局部修复精度。</p></div>
  <div class="concept"><h3>代价</h3><p>增加地址存储、比较逻辑、布线与验证复杂度。</p></div>
</div>

<span class="source">[1] 9.6.1–9.6.2 节，印刷页 537–541</span>

---

# BISR 是包含 BIST 与 BIRA 的自修复系统

<div class="grid-3">
  <div class="concept">
    <h3>BIST</h3>
    <p>测试备用资源与主阵列；发现失败时暂停当前 March 流程并输出失败信息。</p>
  </div>
  <div class="concept">
    <h3>BIRA</h3>
    <p>执行冗余分配、保存地址映射，并在正常模式下做地址比较与访问重映射。</p>
  </div>
  <div class="concept">
    <h3>CNT</h3>
    <p>分配完成后允许 BIST 继续当前测试，而不是等整颗主阵列测试结束才处理故障。</p>
  </div>
</div>

<div class="figure-explainer compact">
  <figure>
    <img src="assets/ch06/bisr-flow.svg" alt="BISR 从备用资源测试、主阵列测试、BIRA、地址重映射到再验证">
  </figure>
  <div class="readout">
    <h3>如何读图</h3>
    <ul>
      <li>先确认备用资源自身可用。</li>
      <li>主阵列测试中发现故障即交给 BIRA。</li>
      <li>BIRA 分配后用 CNT 恢复测试。</li>
      <li>正常模式继续由 BIRA 比较地址并重映射。</li>
    </ul>
  </div>
</div>

<span class="source">[1] 9.6.1–9.6.2 节，图 9.17–9.19，印刷页 537–541</span>

---

# BISR 上电流程与硬修复流程不同

<div class="grid-2">
  <div class="concept">
    <h3>Soft repair</h3>
    <p>每次上电执行测试、BIRA 与地址重映射，可适应老化或现场故障。</p>
  </div>
  <div class="concept">
    <h3>Hard / laser repair</h3>
    <p>在制造后一次性写入熔丝或永久配置，后续运行时只读取已有映射。</p>
  </div>
</div>

<div class="callout warning">软修复增加启动时间和片上测试逻辑，不能无条件视为比硬修复更好。</div>

---

# 修复率的分母是“坏存储块”

<div class="formula">
  <span class="formula-label">Repair rate</span>
  RR = 成功修复的坏存储块数 / 全部坏存储块数
</div>

<div class="grid-3">
  <div class="concept"><h3>RR = 1</h3><p>所有坏块都能修复，但不表示芯片总成品率为 1。</p></div>
  <div class="concept"><h3>RR = 0</h3><p>所有坏块都无法修复，成品率由基础良率决定。</p></div>
  <div class="concept"><h3>边界</h3><p>修复后仍须满足容量、速度、功耗和可靠性约束。</p></div>
</div>

<span class="source">[1] 9.6.6 节，印刷页 548–551</span>

---

# 基础存储良率与面积—缺陷模型

<div class="formula">
  <span class="formula-label">Poisson model</span>
  Y<sub>m</sub> = exp(−A<sub>m</sub>D<sub>m</sub>)
</div>

<div class="grid-3">
  <div class="metric"><h3>A<sub>m</sub></h3><strong>面积</strong><p>存储阵列面积。</p></div>
  <div class="metric"><h3>D<sub>m</sub></h3><strong>缺陷密度</strong><p>单位面积平均致命缺陷数。</p></div>
  <div class="metric"><h3>Y<sub>m</sub></h3><strong>良率</strong><p>无缺陷存储阵列比例。</p></div>
</div>

<div class="callout warning">Poisson 模型是简化；缺陷聚类和系统性缺陷会改变良率曲线。</div>

<span class="source">[1] 9.6.6 节，印刷页 548–551</span>

---

# 修复后存储良率

<div class="formula">
  <span class="formula-label">Repaired memory yield</span>
  Y′<sub>m</sub> = Y<sub>m</sub> + (1 − Y<sub>m</sub>) · RR
</div>

<div class="grid-2">
  <div class="concept"><h3>第一项</h3><p>原本无缺陷、直接通过的存储块。</p></div>
  <div class="concept"><h3>第二项</h3><p>原本有缺陷但被成功修复的存储块。</p></div>
</div>

<p>这个式子只描述“存储阵列部分”，还没有扣除 BISR 逻辑本身的面积极和缺陷。</p>

---

# 加入 BISR 后的总成品率

<div class="formula">
  <span class="formula-label">简化独立模块模型</span>
  Y<sub>mbisr</sub> = [Y<sub>m</sub> + (1−Y<sub>m</sub>)RR] · Y<sub>bisr</sub>
</div>

<div class="formula">
  <span class="formula-label">BISR 逻辑良率</span>
  Y<sub>bisr</sub> = exp(−A<sub>l</sub>D<sub>l</sub>)
</div>

<div class="callout warning">修复带来收益，但 BISR 逻辑也有面积和缺陷代价；最终必须比较乘积后的净成品率。</div>

<span class="source">[1] 9.6.6 节，印刷页 548–551</span>

---

# 手算 4：收益何时超过 BISR 面积代价？

<div class="worked-box">
  <div class="worked-step"><b>1</b><p><strong>假设</strong> Y<sub>m</sub>=0.70，RR=0.80，Y<sub>bisr</sub>=0.99。</p></div>
  <div class="worked-step"><b>2</b><p><strong>修复存储部分</strong> 0.70 + 0.30×0.80 = 0.94。</p></div>
  <div class="worked-step"><b>3</b><p><strong>乘以 BISR 良率</strong> 0.94×0.99 = 0.9306。</p></div>
  <div class="worked-step"><b>4</b><p><strong>比较</strong> 修复后约 93.1%，未修复约 70%×0.99 = 69.3%；在该假设下净收益明显为正。</p></div>
</div>

<div class="callout warning">0.70、0.80、0.99 是教学假设，不是教材或实际产品的固定参数。</div>

---

# 修复完成后仍要验证

<div class="grid-3">
  <div class="concept"><h3>地址映射验证</h3><p>访问被替换地址时，比较器是否真正选中备用资源？</p></div>
  <div class="concept"><h3>剩余故障验证</h3><p>未覆盖故障是否被屏蔽、降级或误判为通过？</p></div>
  <div class="concept"><h3>资源故障验证</h3><p>备用行/列和 BISR 逻辑自身是否通过测试？</p></div>
</div>

<div class="callout">“修复算法返回成功”不是最终证据；修复后重测与容量/性能约束必须形成闭环。</div>

<span class="source">[1] 第 9 章，印刷页 537–551</span>

---

# 冗余修复的工程结论

<div class="takeaways">
  <li>故障位图必须包含地址、操作与类型信息，才能支持修复。</li>
  <li>共享行/列故障与正交故障需要不同资源策略。</li>
  <li>BIRA 执行分配，BISR 在正常模式重映射地址，二者职责不同。</li>
  <li>修复率只统计坏块修复成功比例，不等于最终成品率。</li>
  <li>BISR 自身面积、逻辑良率与备用资源故障都必须计入收益分析。</li>
</div>

---

# 离堂题 3：两行一列是否足够？

<div class="exit-card">
  <h2>从位图到可解释的修复决策</h2>
  <ol>
    <li>三个故障共享一行、两个共享一列，应优先识别哪些 essential 关系？</li>
    <li>若剩余正交故障数量超过备用资源，最早可以停止搜索的条件是什么？</li>
    <li>说明一个 BIRA 成功但重测失败的场景。</li>
    <li>给定 Y<sub>m</sub>=0.6、RR=0.75、Y<sub>bisr</sub>=0.98，计算简化模型下的 Y<sub>mbisr</sub>。</li>
    <li>为什么不能把修复率 RR 直接写成芯片最终良率？</li>
  </ol>
</div>

---

# 全章综合：测试、诊断和修复必须共用同一套地址与故障语义

<div class="figure-wide compact">
  <img src="assets/ch06/ram-fault-map.svg" alt="RAM 故障模型、诊断和修复共用同一语义">
</div>

<div class="grid-3">
  <div class="concept"><h3>测试算法</h3><p>制造故障激活条件并观察错误值。</p></div>
  <div class="concept"><h3>诊断记录</h3><p>保存地址、操作和 syndrome，把检测结果变成位置证据。</p></div>
  <div class="concept"><h3>修复决策</h3><p>把故障关系映射为备用资源和最终良率。</p></div>
</div>

<span class="source">[1] 第 8、9 章，印刷页 461–556</span>

---

# 参考文献

[1] L.-T. Wang, C.-W. Wu, and X. Wen, Eds., *VLSI Test Principles and Architectures: Design for Testability*. San Francisco, CA, USA: Morgan Kaufmann, 2006.

<p class="small">本章的 RAM 模型、March 算法、RAMSES/TAGS、MBIST、FSI、诊断签名、ESP、BIRA/BISR 与成品率公式均依据 [1] 第 8、9 章；章节中的教学数值均明确标为推导或假设。</p>
