---
marp: true
title: 第 6 章　多层感知机与反向传播
lang: zh-CN
paginate: true
header: 深度学习基础　/　昇腾 310B 版
footer: 第 6 章　多层感知机与反向传播
style: |
  section { font: 27px/1.42 "Microsoft YaHei",sans-serif; color:#193933; background:#fafbf7; padding:56px 76px 76px; justify-content:center; }
  header,footer,section::after { font-size:17px; color:#54716a; }
  header,footer { left:76px; }
  h1 { color:#104b41; font-size:44px; line-height:1.25; margin:0 0 24px; }
  p,pre,ul,ol,table,blockquote { margin:10px 0; }
  strong,a { color:#00685d; }
  pre { padding:18px 26px; background:#edf1ee; font:22px/1.33 Consolas,monospace; border:0; }
  pre code { font-size:inherit; }
  blockquote { border-left:6px solid #da8f35; background:#fbefd9; color:#533914; padding:6px 22px; }
  table { font-size:25px; }
  th { background:#175447; color:white; }
  section.cover { background:#103e36; color:#fff; }
  .cover h1 { color:white; font-size:68px; }
  .cover header,.cover footer,.cover::after,.cover strong { color:#bde5b8; }
  .path {display:flex;align-items:center;gap:14px;margin:24px 0;font-size:31px;color:#cc7626;}
  .path b {flex:1;text-align:center;background:#daeee4;color:#104b41;padding:20px 8px;font-weight:600;}
  .path small {display:block;font-size:21px;font-weight:400;}
  section.task {background:#eef6f0;}
  .task h1 {color:#165f4a;}
---

<!-- _class: cover -->

**第 6 章**

# 多层感知机与反向传播

多加一层，能解决线性分类器分不开的问题吗？

<div class="path"><b>线性边界</b>→<b>ReLU</b>→<b>反向传播</b>→<b>泛化</b></div>

---

# 先试着给四个点画一条分界线

|输入 a|输入 b|异或标签|
|---:|---:|---:|
|0|0|0|
|1|0|1|
|0|1|1|
|1|1|0|

把四个点画在方格纸上。每一类都占据一条对角线，连接同类点的两条线段在中心相交。

> 一条直线无法把这两组点严格分开。

---

# 连续两次线性变换能否绕开限制？

第一层得到 h = Ax + b，第二层得到 z = Ch + d。

<div class="path"><b>输入 x</b>→<b>变换 A</b>→<b>变换 C</b>→<b>输出 z</b></div>

代入得到 z = (CA)x + (Cb + d)。两层仍可合并为一次仿射变换。

**引入 ReLU**　把每个负数截为 0，其余值原样通过。不同输入由此可以走过不同的线性区间。

---

<!-- _class: task -->

# 练习一　构造异或函数

使用 s = a + b，构造两个隐藏单元 h₁ = ReLU(s)，h₂ = ReLU(s − 1)。

令输出为 h₁ − 2h₂。先算 s 为 0、1、2 时的输出，再用 Python 验证。

> 4 分钟。如果删掉两个 ReLU，哪一组输入会首先出错？

---

# 复盘　第二个单元让折线转向

~~~python
import torch
from torch import nn
torch.manual_seed(42)
device = "cuda" if torch.cuda.is_available() else "cpu"
print(device)
~~~



~~~python
points = torch.tensor([[0.,0.],[1.,0.],[0.,1.],[1.,1.]], device=device)
s = points.sum(1)
out = s.relu() - 2 * (s - 1).relu()
assert out.tolist() == [0., 1., 1., 0.]
~~~

当 s 超过 1 时，第二项开始以两倍斜率扣减。删掉激活后输出变为 2 − s，原点的预测变成 2。

---

# 一个隐藏单元怎样传回梯度？

设 h = ReLU(wx)，预测 z = vh，损失 L = (z − y)² / 2。

<div class="path"><b>输入 x = 2</b>→<b>w = 3，h = 6</b>→<b>v = 1，z = 6</b>→<b>y = 4，L = 2</b></div>

输出梯度 z − y = 2。对 v 的梯度是 2 × 6 = 12。

由于 wx 为正，ReLU 的局部导数是 1。对 w 的梯度为 2 × 1 × 1 × 2 = 4。

---

<!-- _class: task -->

# 练习二　改变隐藏单元的符号

~~~python
for start in (3., -3.):
    w = torch.tensor(start, device=device, requires_grad=True)
    v = torch.tensor(1., device=device, requires_grad=True)
    z = v * (2 * w).relu()
    loss = (z - 4).square() / 2
    loss.backward()
    print(start, loss.item(), w.grad.item(), v.grad.item())
~~~

先遮住输出，预测第二轮的损失和两个梯度。为什么损失更大，梯度却更小？

---

# 复盘　零梯度也可能伴随大误差

|w|隐藏输出|损失|对 w 的梯度|对 v 的梯度|
|---|---:|---:|---:|---:|
|3|6|2|4|12|
|−3|0|8|0|0|

第二轮中，负输入落在 ReLU 的平坦区域。隐藏输出也为零，两个参数都收不到这条样本的更新信号。

> 单个样本的结果不足以判断一个神经元是否长期失活。还要检查多个批次。

---

# 从 784 个像素到 128 个隐藏单元

接着第 5 章的训练环境运行。保留 images、labels、数据索引和两个训练评估函数。

~~~python
def make_mlp(p):
    return nn.Sequential(
        nn.Flatten(), nn.Linear(784, 128), nn.ReLU(),
        nn.Dropout(p), nn.Linear(128, 10)
    ).to(device)
~~~

第一层有 785 × 128 个参数，第二层有 129 × 10 个，合计 **101,770**。随机初始化让不同单元从不同方向开始学习。

---

# 训练模式下，Dropout 改变了什么？

以概率 0.5 丢弃每个输入元素，保留的元素放大到 2 倍，使输出期望与输入相同。

~~~python
drop = nn.Dropout(0.5)
a = torch.ones(8, device=device)
print(drop(a))
drop.eval()
assert torch.equal(drop(a), a)
~~~

评估时关闭随机丢弃。比较训练集与验证集准确率时，两边都使用评估模式。

---

# 怎样读两条准确率曲线？

|轮次|训练准确率|验证准确率|
|---|---:|---:|
|1|75%|74%|
|4|87%|83%|
|8|94%|81%|

这组数字用于读图练习。第 4 到 8 轮训练准确率继续上升，验证准确率回落，说明可能出现过拟合。

> 可尝试早停、权重衰减或 Dropout。每次实验只改一项。

---

<!-- _class: task -->

# 练习三　设计公平的 Dropout 对照

固定第 5 章的数据划分、初始化、优化器和轮数，比较 p = 0 与 p = 0.5。

1. 每轮训练前重设该轮的随机种子，保证两组打乱顺序一致。
2. 每轮结束，在评估模式下记录训练和验证准确率。
3. 绘制两组曲线。比较最佳验证准确率及出现的轮次。

---

# 参考实现　为每一轮保存两项指标

~~~python
def compare(p):
    torch.manual_seed(42)
    net = make_mlp(p)
    opt = torch.optim.SGD(net.parameters(), lr=0.1)
    rows = []
    for epoch in range(5):
        torch.manual_seed(100 + epoch)
        train_epoch(net, opt)
        rows.append([(predict(net, ids) == labels[ids]).float().mean().item()
                     for ids in (train_ids, val_ids)])
    return net, rows
~~~

两组使用相同随机种子初始化。评估结束后，下一轮 train_epoch 会切回训练模式。

---

# 把两组曲线画在相同坐标上

~~~python
import matplotlib.pyplot as plt
for p in (0., 0.5):
    mlp, rows = compare(p)
    train, valid = zip(*rows)
    print(p, max(valid), valid.index(max(valid)) + 1)
    plt.plot(train, "--", label=f"train p={p}")
    plt.plot(valid, label=f"valid p={p}")
plt.legend()
plt.show()
~~~

横轴从 0 开始计数。短训练下正则化也可能让收敛变慢，结论应注明训练轮数。

---

# 实验记录　比较最佳轮次

|丢弃概率|最佳验证准确率|出现轮次|
|---|---:|---:|
|0|83.31%|第 3 轮|
|0.5|82.71%|第 4 轮|

本次只训练 5 轮。要判断正则化能否缓解长期过拟合，还需延长训练并更换种子重复比较。

**环境**　RTX 5090 D，PyTorch 2.10.0+cu128。本页为单次运行结果。

---

# 离堂题　只保存权重够吗？

最后一个 mlp 的 Dropout 概率为 0.5。将它的权重加载到 p = 0 的同结构模型，评估时结果会怎样？

> 标准 Dropout 在评估模式下直接返回输入，两个模型的预测应一致。继续训练时，两者会采用不同的随机丢弃策略。

下一章保存模型结构配置、数据划分和固定样本，在新进程里验证。

[《动手学深度学习》对应章节](https://zh.d2l.ai/chapter_multilayer-perceptrons/index.html)　·　[课程首页](/courses/deep-learning-fundamentals/)
