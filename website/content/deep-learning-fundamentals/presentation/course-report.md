---
marp: true
title: 课程报告 · 深度学习基础
lang: zh-CN
paginate: true
header: 深度学习基础　/　昇腾 310B 版
footer: 课程报告
style: |
  section { font: 28px/1.55 "Microsoft YaHei",sans-serif; color:#193933; background:#fafbf7; padding:68px 76px 76px; justify-content:center; }
  header,footer,section::after { font-size:17px; color:#54716a; }
  header,footer { left:76px; }
  h1 { color:#104b41; font-size:46px; margin:0 0 22px; }
  p,ol,ul { margin:10px 0; }
  strong,a { color:#00685d; }
  a { text-decoration:underline; text-underline-offset:5px; }
  section.cover { background:#103e36; color:white; }
  .cover h1 { color:white; font-size:68px; }
  .cover header,.cover footer,.cover::after,.cover strong { color:#bde5b8; }
  .cover a {color:#bde5b8;font-size:23px;}
  .cover strong { font-size:38px; }
  .cases { display:grid; grid-template-columns:repeat(3,1fr); gap:16px; margin:12px 0; }
  .cases a { background:#e0eee6; padding:18px 22px; font-weight:600; text-decoration:none; }
  .cases a:hover,.cases a:focus-visible { background:#bde5d3; }
  .cases span { display:block; font-size:19px; color:#45645c; }
  .examples {gap:14px;}
  .examples article {background:#e0eee6; padding:15px 20px; border-radius:8px;}
  .examples a {display:block;background:transparent;padding:0;font-size:26px;}
  .examples .blog {font-size:20px; text-decoration:underline; margin-top:6px;}
  .examples a:hover,.examples a:focus-visible {color:#103e36;background:#bde5d3;}
  section.sample h1 {font-size:40px;margin:6px 0 10px;}
  section.sample p {font-size:25px;margin:6px 0;line-height:1.48;}
  section.sample .label {font-size:21px;color:#00685d;font-weight:700;}
  section.sample table {display:table;width:100%;font-size:23px;line-height:1.35;margin:12px 0;}
  section.sample th,section.sample td {padding:6px 16px;text-align:left;border:1px solid #cbdcd5;}
  section.sample th {background:#145548;color:white;}
  section.sample tr:nth-child(even) td {background:#e0eee6;}
  section.sample blockquote {margin:10px 0;}
  section.sample .nav {font-size:21px;margin-top:10px;}
  section.sample .nav a {margin-right:38px;}
  blockquote { margin:16px 0; border-left:6px solid #da8f35; background:#fbefd9; color:#533914; padding:8px 22px; }
---

<!-- _class: cover -->

# 课程报告

从《昇腾310B实战——从入门到精通边缘计算与人工智能》的 9 个实践案例中任选 1 个，阅读后撰写一份理论分析报告。

**报告不少于 3000 字。**

[提交要求](#4)　·　[9 个分析示例](#5)

---

# 选读一个案例

点击案例名称打开教材原文。

<div class="cases">
  <a href="/courses/ascend310b/experiment/case1.html" target="_blank" rel="noopener"><span>案例 1</span>智能考勤机</a>
  <a href="/courses/ascend310b/experiment/case2.html" target="_blank" rel="noopener"><span>案例 2</span>目标跟踪检测</a>
  <a href="/courses/ascend310b/experiment/case3.html" target="_blank" rel="noopener"><span>案例 3</span>智能电子琴</a>
  <a href="/courses/ascend310b/experiment/case4.html" target="_blank" rel="noopener"><span>案例 4</span>掌纹识别</a>
  <a href="/courses/ascend310b/experiment/case5.html" target="_blank" rel="noopener"><span>案例 5</span>智能数据采集分析仪</a>
  <a href="/courses/ascend310b/experiment/case6.html" target="_blank" rel="noopener"><span>案例 6</span>智能小车</a>
  <a href="/courses/ascend310b/experiment/case7.html" target="_blank" rel="noopener"><span>案例 7</span>智能相册</a>
  <a href="/courses/ascend310b/experiment/case8.html" target="_blank" rel="noopener"><span>案例 8</span>实时手势识别</a>
  <a href="/courses/ascend310b/experiment/case9.html" target="_blank" rel="noopener"><span>案例 9</span>智能聊天机器人</a>
</div>

---

# 理论分析可以从哪些问题展开？

**应用场景**　案例要解决什么问题？在这个场景中，速度、准确性和资源消耗哪一项更重要？为什么？

**技术原理**　结合课程知识，解释模型如何完成任务，以及昇腾 310B 在系统中承担的工作。

**方案取舍**　选一个可能影响效果的因素，比较两种处理方案，说明各自的优势、代价和适用条件。

> 结合教材和公开资料，说明你的判断依据，以及结论在什么条件下成立。

---

# 课程报告提交

可直接将 **不少于 3000 字** 的理论分析报告全文发布到 **昇腾社区博客**，以博客文章的形式提交。

**标题示例**　《手势方向如何影响昇腾 310B 上的识别效果》

**引用与推断**　标明教材和其他资料的出处。区分资料中的事实、分析所用的假设和自己的推论。

**公开发布前**　请勿在文章中公开学号、手机号等个人信息。

<a href="https://www.hiascend.com/developer/blog" target="_blank" rel="noopener">前往昇腾社区博客</a>　·　[查看 9 个示例](#5)　·　[返回案例选择](#2)

---

# 报告写作参考　9 个案例

点击案例名称查看分析示例，或打开昇腾社区博客阅读全文。

<div class="cases examples">
  <article><a href="#6">01　智能考勤机</a><a class="blog" href="https://www.hiascend.com/developer/blog/details/02233232618249601290" target="_blank" rel="noopener">昇腾社区原文 ↗</a></article>
  <article><a href="#7">02　目标跟踪检测</a><a class="blog" href="https://www.hiascend.com/developer/blog/details/02233232703114906339" target="_blank" rel="noopener">昇腾社区原文 ↗</a></article>
  <article><a href="#8">03　智能电子琴</a><a class="blog" href="https://www.hiascend.com/developer/blog/details/02232232637578230102" target="_blank" rel="noopener">昇腾社区原文 ↗</a></article>
  <article><a href="#9">04　掌纹识别</a><a class="blog" href="https://www.hiascend.com/developer/blog/details/02234232637619272331" target="_blank" rel="noopener">昇腾社区原文 ↗</a></article>
  <article><a href="#10">05　智能数据采集分析仪</a><a class="blog" href="https://www.hiascend.com/developer/blog/details/02232232637665334103" target="_blank" rel="noopener">昇腾社区原文 ↗</a></article>
  <article><a href="#11">06　智能小车</a><a class="blog" href="https://www.hiascend.com/developer/blog/details/02232232638141589104" target="_blank" rel="noopener">昇腾社区原文 ↗</a></article>
  <article><a href="#12">07　智能相册</a><a class="blog" href="https://www.hiascend.com/developer/blog/details/02233232638194175303" target="_blank" rel="noopener">昇腾社区原文 ↗</a></article>
  <article><a href="#13">08　实时手势识别</a><a class="blog" href="https://www.hiascend.com/developer/blog/details/02235232647875364308" target="_blank" rel="noopener">昇腾社区原文 ↗</a></article>
  <article><a href="#14">09　智能聊天机器人</a><a class="blog" href="https://www.hiascend.com/developer/blog/details/02232232647920919110" target="_blank" rel="noopener">昇腾社区原文 ↗</a></article>
</div>

[返回提交要求](#4)　·　[选读教材案例](#2)

---

<!-- _class: sample -->

<div class="label">案例 01　/　智能考勤机</div>

# 最高分是他，为什么还要拒绝打卡？

假设名单里只有甲和乙。手动打卡时，最高相似度必须严格大于 0.50 才会写入记录。

| 照片来自谁|与甲相似度|与乙相似度|系统决定 |
|---|---|---|---|
| 甲|0.50|0.31|拒绝，漏记了甲 |
| 未登记的丙|0.49|0.48|拒绝，避免误记 |
| 未登记的丁|0.53|0.27|给甲打卡，记错了人 |

**分析**　三次都是甲排第一，但只有第三次超过门槛。排名回答谁最相似，阈值决定是否接受这次匹配。

> **延伸问题**　把阈值降到 0.48，能挽回哪一次打卡？又会增加哪一次误记？

<div class="nav"><a href="#5">示例目录</a><a href="/courses/ascend310b/experiment/case1.html" target="_blank" rel="noopener">教材案例 ↗</a><a href="https://www.hiascend.com/developer/blog/details/02233232618249601290" target="_blank" rel="noopener">昇腾社区原文 ↗</a><a href="#4">提交要求</a></div>

---

<!-- _class: sample -->

<div class="label">案例 02　/　目标跟踪检测</div>

# 人一直在画面里，跟踪编号为什么会变？

假设相邻两帧的检测框都宽 40 像素，高度和纵坐标相同。只改变横向距离，观察交并比（IoU）如何变化。

| 比较方式|横向距离|重合宽度|交并比 |
|---|---|---|---|
| 直接比较两帧|10 像素|30 像素|30 ÷ 50 = 60.0% |
| 直接比较两帧|30 像素|10 像素|10 ÷ 70 ≈ 14.3% |
| 先预测右移 25 像素|剩余 5 像素|35 像素|35 ÷ 45 ≈ 77.8% |

**分析**　同一个人移动较远时，旧框与新框可能很少重叠。若主匹配和中心距离补匹配都失败，新框可能获得新编号。

> **延伸问题**　两个人交叉后突然转身，运动预测还可靠吗？可以补充哪些身份线索？

<div class="nav"><a href="#5">示例目录</a><a href="/courses/ascend310b/experiment/case2.html" target="_blank" rel="noopener">教材案例 ↗</a><a href="https://www.hiascend.com/developer/blog/details/02233232703114906339" target="_blank" rel="noopener">昇腾社区原文 ↗</a><a href="#4">提交要求</a></div>

---

<!-- _class: sample -->

<div class="label">案例 03　/　智能电子琴</div>

# 模型只用约一毫秒，按键后为什么还要等？

教材记录了钢琴模型单帧耗时的第 95 百分位（P95）。演奏者关心的是从按键到听到第一个音的总时间。

| 时间段|条件|耗时 |
|---|---|---|
| 单帧控制网络|8T 板，教材记录|P95 为 1.060 ms |
| 单帧控制网络|20T 板，教材记录|P95 为 0.882 ms |
| 一块音频的播放时间|假设每秒 48000 点，每块 240 点|240 ÷ 48000 = 5 ms |

**分析**　两块板的模型耗时相差 0.178 ms。若按键刚好错过一次音频回调，仅等待下一块就可能接近 5 ms。

> **延伸问题**　把音频块缩短一半，等待时间和每秒回调次数会怎样变化？

<div class="nav"><a href="#5">示例目录</a><a href="/courses/ascend310b/experiment/case3.html" target="_blank" rel="noopener">教材案例 ↗</a><a href="https://www.hiascend.com/developer/blog/details/02232232637578230102" target="_blank" rel="noopener">昇腾社区原文 ↗</a><a href="#4">提交要求</a></div>

---

<!-- _class: sample -->

<div class="label">案例 04　/　掌纹识别</div>

# 正确模板排第一，为什么仍然被拒绝？

8T 工作台用 CCNet 查询一张左掌照片。身份阈值设为 0.60，下面两行来自同一次查询。

| 候选模板|相似度|排名|是否达到阈值 |
|---|---|---|---|
| 左掌模板|0.57685|第一|否 |
| 右掌模板|0.53736|第二|否 |

**分析**　左掌领先 0.03949，但距阈值还差 0.02315。博客中的 99.50% 来自另一组 20T 检索实验，统计的是首位命中率。

> **延伸问题**　若把门槛调到 0.57，哪些已登记和未登记的手掌需要重新评估？

<div class="nav"><a href="#5">示例目录</a><a href="/courses/ascend310b/experiment/case4.html" target="_blank" rel="noopener">教材案例 ↗</a><a href="https://www.hiascend.com/developer/blog/details/02234232637619272331" target="_blank" rel="noopener">昇腾社区原文 ↗</a><a href="#4">提交要求</a></div>

---

<!-- _class: sample -->

<div class="label">案例 05　/　智能数据采集分析仪</div>

# 每 512 毫秒来一批数据，处理得完吗？

教材记录了一次约 10 分钟的连续采集。处理时间从主机收到完整批次开始计算，采集与处理可以重叠。

| 观察量|记录值|含义 |
|---|---|---|
| 新批次的到达间隔|512 ms|处理下一批之前的时间预算 |
| 采集后处理的最长耗时|282.768 ms|比一个采集周期短 229.232 ms |
| 计划与完成批数|1170 / 1170|队列丢批为 0 |

**分析**　本轮处理跟上了输入。窗口里的第一个采样点还要等待整批采满，因此不能把处理耗时当成从采样到显示的总延迟。

> **延伸问题**　如果连续五批各用 600 ms，单个处理线程会积压多长时间？

<div class="nav"><a href="#5">示例目录</a><a href="/courses/ascend310b/experiment/case5.html" target="_blank" rel="noopener">教材案例 ↗</a><a href="https://www.hiascend.com/developer/blog/details/02232232637665334103" target="_blank" rel="noopener">昇腾社区原文 ↗</a><a href="#4">提交要求</a></div>

---

<!-- _class: sample -->

<div class="label">案例 06　/　智能小车</div>

# 画出了绿色区域，车道线就找对了吗？

假设图像高 720 像素，只有第 600 至 660 行能看到一段标线。固定第 660 行的端点，将第 600 行的端点向右移 6 像素。

| 观察位置|离固定端点的距离|拟合线横向偏移 |
|---|---|---|
| 第 660 行|0 行|0 像素 |
| 第 600 行|60 行|6 像素 |
| 第 432 行|228 行|228 × 6 ÷ 60 = 22.8 像素 |

**分析**　短线段上的小误差会被外推放大。程序用左右直线的端点填出绿色区域，区域内的像素没有逐个参与边界判断。

> **延伸问题**　怎样区分实际观测到的标线和推算出的延长线，让读者看出哪里最不确定？

<div class="nav"><a href="#5">示例目录</a><a href="/courses/ascend310b/experiment/case6.html" target="_blank" rel="noopener">教材案例 ↗</a><a href="https://www.hiascend.com/developer/blog/details/02232232638141589104" target="_blank" rel="noopener">昇腾社区原文 ↗</a><a href="#4">提交要求</a></div>

---

<!-- _class: sample -->

<div class="label">案例 07　/　智能相册</div>

# 首屏多放两张照片，能多找回几次？

在 500 张照片中进行 20 次中文查询。只要前 K 张里至少有一张相关照片，这次查询就算命中一次。

| 显示范围|命中次数|命中率|新增命中 |
|---|---|---|---|
| 首张|16 / 20|80%|— |
| 前三张|19 / 20|95%|3 次 |
| 前五张|20 / 20|100%|1 次 |

**分析**　排序保持不变，多展示两张就能挽回三次查询。最后一个命中的词是“桌子”。这些结果只代表这组查询。

> **延伸问题**　首屏只放两张能找回几次？目前的汇总数据还缺哪一项信息？

<div class="nav"><a href="#5">示例目录</a><a href="/courses/ascend310b/experiment/case7.html" target="_blank" rel="noopener">教材案例 ↗</a><a href="https://www.hiascend.com/developer/blog/details/02233232638194175303" target="_blank" rel="noopener">昇腾社区原文 ↗</a><a href="#4">提交要求</a></div>

---

<!-- _class: sample -->

<div class="label">案例 08　/　实时手势识别</div>

# 换个数据集，为什么只找回 7.50%？

六张图的最高分标签一致，只说明模型转换前后首选类别相同。下面用 100 张游戏图中的 160 个标注，比较 8T 轻量模型的召回率。

| 处理条件|正确匹配|召回率 |
|---|---|---|
| 默认处理|12 / 160|7.50% |
| 只改为按类别抑制|13 / 160|约 8.13% |
| 只旋转输入 90°，再还原坐标|33 / 160|约 20.63% |

**分析**　旋转后净增 21 个匹配，比改变抑制规则多找回的 1 个更值得追查。仍有 127 个标注未命中，朝向只能解释部分差异。

> **延伸问题**　如何判断旋转后新找回了哪些手势，又丢失了哪些原来能识别的手势？

<div class="nav"><a href="#5">示例目录</a><a href="/courses/ascend310b/experiment/case8.html" target="_blank" rel="noopener">教材案例 ↗</a><a href="https://www.hiascend.com/developer/blog/details/02235232647875364308" target="_blank" rel="noopener">昇腾社区原文 ↗</a><a href="#4">提交要求</a></div>

---

<!-- _class: sample -->

<div class="label">案例 09　/　智能聊天机器人</div>

# 已经开始回答，为什么还不能算请求成功？

20T 板上的 Qwen2-1.5B-Instruct 修正对话模板后，按不同预算强制生成长回答。网页能持续收到文字，仍要查看最后一条事件。

| 生成预算|完成耗时|最终状态 |
|---|---|---|
| 64 和 128 个词元|80.029 s 和 158.946 s|均达到预算上限 |
| 192 个词元|238.133 s|达到预算上限 |
| 256 个词元|无法确认|进程退出，未收到正常终态 |

**分析**　前三档都返回了长度上限标志。最后一档只能记录中断，不能把前几档的增长趋势外推成一次实际完成时间。

> **延伸问题**　怎样在网页上区分自然结束、达到长度上限和连接中断？

<div class="nav"><a href="#5">示例目录</a><a href="/courses/ascend310b/experiment/case9.html" target="_blank" rel="noopener">教材案例 ↗</a><a href="https://www.hiascend.com/developer/blog/details/02232232647920919110" target="_blank" rel="noopener">昇腾社区原文 ↗</a><a href="#4">提交要求</a></div>
