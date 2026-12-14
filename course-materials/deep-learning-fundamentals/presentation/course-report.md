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
  .cover strong { font-size:38px; }
  .cases { display:grid; grid-template-columns:repeat(3,1fr); gap:16px; margin:12px 0; }
  .cases a { background:#e0eee6; padding:18px 22px; font-weight:600; text-decoration:none; }
  .cases a:hover,.cases a:focus-visible { background:#bde5d3; }
  .cases span { display:block; font-size:19px; color:#45645c; }
  blockquote { margin:16px 0; border-left:6px solid #da8f35; background:#fbefd9; color:#533914; padding:8px 22px; }
---

<!-- _class: cover -->

# 课程报告

从《昇腾 310B 实战》的 9 个实践案例中任选 1 个，阅读后围绕该案例撰写一份课程报告。

**报告不少于 3000 字。**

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

# 阅读建议　追踪一次完整的输入和输出

以案例 8《实时手势识别》为例，选取摄像头拍到的一帧画面，沿着它在系统中的处理过程阅读。

1. **输入**　摄像头采集的画面如何变成模型需要的数据？
2. **推理**　昇腾 310B 执行了哪些计算？模型给出了什么结果？
3. **输出**　程序怎样把模型输出变成用户看到的手势类别？

> 如果相邻两帧的识别结果不同，你会先检查什么？教材中的哪些信息能支持你的判断？

---

# 写作建议　围绕一个具体问题展开

**交代背景**　说清所选案例的应用场景、用户需求和你最想弄明白的问题。

**分析方案**　结合一个具体输入，解释模型的作用、关键处理步骤和昇腾 310B 在系统中的分工。

**讨论结果**　引用教材中的图表、数据或代码片段时标明出处，区分教材记录和自己的推断。

**提出改进**　选择一个可能出错的场景，说明改动思路，以及怎样判断改动是否有效。

---

# 完成报告前，核对两点

1. 是否已阅读《昇腾 310B 实战》中的一个案例，并围绕该案例完成一份课程报告？
2. 报告是否达到 **3000 字**？

建议再读一遍自己的分析。读者能否从中看出你提出了什么问题、引用了哪些证据，以及你得出了什么结论？

[返回案例选择](#2)　·　[返回课程首页](/courses/deep-learning-fundamentals/)
