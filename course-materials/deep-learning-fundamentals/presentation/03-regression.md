---
marp: true
title: 第 3 章　线性回归与小批量训练
lang: zh-CN
paginate: true
header: 深度学习基础　/　昇腾 310B 版
footer: 第 3 章　线性回归与小批量训练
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

**第 3 章**

# 线性回归与小批量训练

同一份数据，为什么换个学习率就学不动了？

<div class="path"><b>合成数据</b>→<b>计算损失</b>→<b>更新参数</b>→<b>对照曲线</b></div>

---

# 从两点反推一条直线

输入 x 为 1 和 2，观测值分别为 3 和 5。假设预测值为 wx + b。

> 斜率是 (5 − 3) / (2 − 1) = 2，截距是 3 − 2 × 1 = 1。

真实观测有噪声时，直线很难穿过每个点。今天用平均平方误差衡量偏离程度，并用梯度下降寻找参数。

---

# 先算一次前向传播

令 w = 1，b = 0。残差定义为预测减目标。

|x|目标|预测|残差|平方误差|
|---|---|---|---|---|
|1|3|1|−2|4|
|2|5|2|−3|9|

均方误差 L = (4 + 9) / 2 = 6.5。每个样本对损失的贡献与残差平方成正比。

---

<!-- _class: task -->

# 练习一　手算一次参数更新

给定 L = [(w + b − 3)² + (2w + b − 5)²] / 2。

1. 写出两个残差分别对 w 和 b 的导数。
2. 在 w = 1、b = 0 处计算梯度。
3. 学习率取 0.1，同时更新 w 和 b，再算新的损失。

> 3 分钟。先预测两个参数会向哪个方向移动。

---

# 复盘　偏置和权重收到不同的梯度

对 w 求导时，每个残差都要乘自己的输入。对 b 求导时，对应的乘数为 1。

|参数|梯度|更新后|
|---|---|---|
|w|−2 × 1 − 3 × 2 = −8|1.8|
|b|−2 − 3 = −5|0.5|

新预测为 2.3 和 4.1，损失为 (0.49 + 0.81) / 2 = **0.65**。

---

# 用已知参数生成带噪声的数据

~~~python
import torch
from torch import nn
torch.manual_seed(42)
device = "cuda" if torch.cuda.is_available() else "cpu"
print(device)
~~~



~~~python
x = torch.randn(512, 1, device=device)
y = 2 * x + 1 + 0.1 * torch.randn_like(x)
assert x.shape == y.shape
~~~

固定随机种子可以在相同环境重做实验。训练结束后，用 2 和 1 核对估计值。

---

# 一个 epoch 包含多少次更新？

每轮把样本顺序打乱，然后分块取出索引。每个小批量计算一次梯度。

~~~python
torch.manual_seed(7)
batches = torch.randperm(len(x), device=device).split(32)
print(len(batches), batches[0].shape)
~~~

512 个样本每批 32 个，一轮更新 16 次。如果改成每批 50 个，最后一批有 12 个样本。

> 比较两种学习率时，应让两次实验使用相同的批次顺序。

---

<!-- _class: task -->

# 练习二　手写一轮训练

从全零参数出发。把每一批预测与目标相减，计算均方误差后反向传播。

~~~python
w = torch.zeros(1, 1, device=device, requires_grad=True)
b = torch.zeros(1, device=device, requires_grad=True)
~~~

请写出循环体。每批更新后清空梯度，打印这一轮结束时的参数。

> 为什么更新参数时需要暂时停止记录梯度？

---

# 参考实现　把更新留在计算图之外

~~~python
for idx in batches:
    loss = (x[idx] @ w + b - y[idx]).square().mean()
    loss.backward()
    with torch.no_grad():
        w -= 0.1 * w.grad
        b -= 0.1 * b.grad
    w.grad = b.grad = None
print(w.item(), b.item())
~~~

下一批会重新建立计算图。直接更新需要梯度的叶子张量会触发原地操作限制。

---

# 换成线性层，核对第一轮结果

~~~python
def fit(rate, epochs=8):
    model = nn.Linear(1, 1, device=device)
    nn.init.zeros_(model.weight)
    nn.init.zeros_(model.bias)
    opt = torch.optim.SGD(model.parameters(), lr=rate)
    history = []
    torch.manual_seed(7)
~~~

本页和下一页是同一个函数。零初始化和批次种子与手写版本一致。

---

# 每轮结束后在整份数据上计算损失

~~~python
    for epoch in range(epochs):
        order = torch.randperm(len(x), device=device)
        for idx in order.split(32):
            opt.zero_grad()
            loss = (model(x[idx]) - y[idx]).square().mean()
            loss.backward()
            opt.step()
        with torch.no_grad():
            history.append((model(x) - y).square().mean().item())
    return model, history
~~~

最后一个批次可能恰好很容易。统一评估数据，曲线才便于比较。

---

<!-- _class: task -->

# 练习三　比较学习率

先验证实现，再改动一个变量。将下面两行断言放到训练之后。

~~~python
first, _ = fit(0.1, 1)
torch.testing.assert_close(first.weight, w)
torch.testing.assert_close(first.bias, b)
~~~

分别运行 0.005 和 0.1 两种学习率，绘制每轮损失，标出第 1 轮和第 8 轮的值。哪条曲线下降更快？

---

# 复盘　读出损失曲线的变化

~~~python
import matplotlib.pyplot as plt
for rate in (0.005, 0.1):
    model, losses = fit(rate)
    print(rate, losses[0], losses[-1])
    plt.plot(range(1, 9), losses, marker="o", label=str(rate))
plt.xlabel("Epoch")
plt.ylabel("MSE")
plt.legend()
plt.show()
~~~

接近最优解时，训练数据中的随机噪声仍会造成残差。观察曲线是否还在明显下降。

---

# 实验记录　两条曲线的起点与终点

|学习率|第 1 轮 MSE|第 8 轮 MSE|
|---|---:|---:|
|0.005|3.55381|0.40435|
|0.1|0.01408|0.00918|

两组共用数据、初值与批次顺序。0.1 在这组数据上收敛更快。把输入放大十倍后，还能直接照搬这个学习率吗？

**环境**　RTX 5090 D，PyTorch 2.10.0+cu128。本页为单次运行结果。

---

# 离堂题　样本总量不变，批大小翻倍

每批由 32 改成 64，保持 8 轮训练。总更新次数由多少变到多少？

> 从 128 次变为 64 次。若想比较相同更新次数下的表现，应把第二组训练改为 16 轮。

下章把每个样本输出的一个连续值换成十个类别分数。

[《动手学深度学习》对应章节](https://zh.d2l.ai/chapter_linear-regression/index.html)　·　[课程首页](/courses/deep-learning-fundamentals/)
