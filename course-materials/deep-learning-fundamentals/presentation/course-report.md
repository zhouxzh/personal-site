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
  .examples { grid-template-columns:repeat(2,1fr); gap:10px 16px; }
  .examples a { padding:9px 18px; font-size:23px; line-height:1.35; text-wrap:balance; }
  .examples span { margin-bottom:3px; }
  blockquote { margin:16px 0; border-left:6px solid #da8f35; background:#fbefd9; color:#533914; padding:8px 22px; }
---

<!-- _class: cover -->

# 课程报告

从《昇腾310B实战——从入门到精通边缘计算与人工智能》的 9 个实践案例中任选 1 个，阅读后撰写一份理论分析报告。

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

# 理论分析可以从哪些问题展开？

**应用场景**　案例要解决什么问题？在这个场景中，速度、准确性和资源消耗哪一项更重要？为什么？

**技术原理**　结合课程知识，解释模型如何完成任务，以及昇腾 310B 在系统中承担的工作。

**方案取舍**　选一个可能影响效果的因素，比较两种处理方案，说明各自的优势、代价和适用条件。

> 结合教材和公开资料，说明你的判断依据，以及结论在什么条件下成立。

---

# 示例　手势识别为什么会有延迟？

假设要为案例 8《实时手势识别》设计显示策略。用户保持同一个手势时，画面中的识别标签偶尔跳变，怎样让显示更稳定？

**方案一　逐帧显示**　每一帧都显示当前识别结果。手势切换时响应快，但一次误判就会让标签跳变。

**方案二　最近五帧投票**　取最近五帧中出现次数最多的类别。偶发误判的影响可能减小，但切换手势后，旧类别仍可能占多数。

> 假设最近五帧依次为 A、A、A、B、B。逐帧显示已切换到 B，投票仍显示 A。这个例子说明了稳定性与响应速度之间的取舍。

---

# 报告写作参考　昇腾社区博客

点击标题阅读原文。留意作者怎样提出问题、引用数据并解释结论的适用范围。

<div class="cases examples">
  <a href="https://www.hiascend.com/developer/blog/details/02233232618249601290" target="_blank" rel="noopener"><span>案例 1　智能考勤机</span>最高分是他，考勤机为什么还要拒绝打卡？</a>
  <a href="https://www.hiascend.com/developer/blog/details/02232232637578230102" target="_blank" rel="noopener"><span>案例 3　智能电子琴</span>钢琴模型只用一毫秒，为什么按键到出声还要等？</a>
  <a href="https://www.hiascend.com/developer/blog/details/02234232637619272331" target="_blank" rel="noopener"><span>案例 4　掌纹识别</span>掌纹检索首位命中率达到 99.50%，为什么还会误拒？</a>
  <a href="https://www.hiascend.com/developer/blog/details/02232232637665334103" target="_blank" rel="noopener"><span>案例 5　智能数据采集分析仪</span>每半秒来一批数据，昇腾 310B 能一直跟上吗？</a>
  <a href="https://www.hiascend.com/developer/blog/details/02232232638141589104" target="_blank" rel="noopener"><span>案例 6　智能小车</span>绿色区域画得很漂亮，车道线就找对了吗？</a>
  <a href="https://www.hiascend.com/developer/blog/details/02233232638194175303" target="_blank" rel="noopener"><span>案例 7　智能相册</span>从一张到三张，智能相册为什么能找回更多照片？</a>
  <a href="https://www.hiascend.com/developer/blog/details/02235232647875364308" target="_blank" rel="noopener"><span>案例 8　实时手势识别</span>六张图的标签都对齐了，换个数据集为什么只召回 7.50%？</a>
  <a href="https://www.hiascend.com/developer/blog/details/02232232647920919110" target="_blank" rel="noopener"><span>案例 9　智能聊天机器人</span>聊天机器人已经开始回答，为什么还不能算请求成功？</a>
</div>

---

# 课程报告提交

可直接将 **不少于 3000 字** 的理论分析报告全文发布到 **昇腾社区博客**，以博客文章的形式提交。

**标题示例**　《昇腾 310B 实时手势识别中的稳定性与响应速度分析》

**引用与推断**　标明教材和其他资料的出处。区分资料中的事实、分析所用的假设和自己的推论。

**公开发布前**　请勿在文章中公开学号、手机号等个人信息。

<a href="https://www.hiascend.com/developer/blog" target="_blank" rel="noopener">前往昇腾社区博客</a>　·　[查看参考文章](#5)　·　[返回案例选择](#2)
