---
marp: true
title: 第 4 章　线性分类与评估
lang: zh-CN
paginate: true
header: 深度学习基础　/　昇腾 310B 版
footer: 第 4 章　线性分类与评估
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

**第 4 章**

# 线性分类与评估

分数最高的类别，为什么还需要计算损失？

<div class="path"><b>图像</b>→<b>类别分数</b>→<b>交叉熵</b>→<b>错分分析</b></div>

---

# 一张衣服照片对应十个分数

Fashion-MNIST 的灰度图有 28 × 28 个像素。标签是 0 到 9 的整数，每个整数代表一类衣物。

<div class="path"><b>图像 N×1×28×28</b>→<b>展平 N×784</b>→<b>线性层</b>→<b>分数 N×10</b></div>

每一行的最大分数位置给出预测类别。训练还需要知道，模型给真实类别分配了多少概率。

---

# 三个类别的手算例子

设分数为 [0, ln 2, ln 3]。Softmax 先取指数，再除以指数之和。

|类别|指数|概率|
|---|---|---|
|0|1|1/6|
|1|2|2/6|
|2|3|3/6|

如果真实标签是 1，模型预测错了。该样本的交叉熵为 −ln(2/6) ≈ 1.099。

---

<!-- _class: task -->

# 练习一　给所有分数加 100

~~~python
import torch
from torch import nn
torch.manual_seed(42)
device = "cuda" if torch.cuda.is_available() else "cpu"
print(device)
~~~



~~~python
z = torch.tensor([[0., 0.693147, 1.098612]], device=device)
label = torch.tensor([1], device=device)
~~~

预测加常数前后的 argmax、Softmax 和交叉熵。直接计算 exp(z + 100) 可能遇到什么问题？

---

# 复盘　先减去最大值

~~~python
stable = z - z.max(dim=1, keepdim=True).values
p = stable.exp() / stable.exp().sum(dim=1, keepdim=True)
print(p, p.argmax(1))
criterion = nn.CrossEntropyLoss()
print(criterion(z, label), criterion(z + 100, label))
~~~

平移产生的共同因子会约掉。直接求大数的指数可能溢出。

> CrossEntropyLoss 接收原始分数与类别索引。先做 Softmax 会改变损失。

---

# 给后续章节固定一份数据划分

首次运行需要下载数据。第 3–7 章使用同一个工作目录。

~~~python
from torchvision.datasets import FashionMNIST
data = FashionMNIST("data", train=True, download=True)
order = torch.randperm(len(data), generator=torch.Generator().manual_seed(42))
train_ids, val_ids = order[:50000], order[50000:]
torch.save((train_ids, val_ids), "split.pt")
print(data.classes)
~~~

用训练集中的 5 万张更新权重，另 1 万张用于模型选择。官方测试集留到最终评估。

---

# 先核对样本与标签

~~~python
images = data.data.unsqueeze(1).float().div(255).to(device)
labels = data.targets.to(device)
train_ids, val_ids = train_ids.to(device), val_ids.to(device)
print(images.shape, images.dtype, labels.dtype)
print(data.classes[labels[0].item()])
~~~

输入保持 NCHW 布局，像素由 0–255 缩放到 0–1。目标是一维整数类别索引。

> 课堂示例将数据整体放到同一设备。显存有限时，可以按批传入。

---

# 线性分类器有多少个参数？

~~~python
linear = nn.Sequential(nn.Flatten(), nn.Linear(784, 10)).to(device)
print(sum(p.numel() for p in linear.parameters()))
print(linear(images[:4]).shape)
~~~

每类有 784 个像素权重和一个偏置。10 类合计 7,850 个参数。

<div class="path"><b>四张图像</b>→<b>四行特征</b>→<b>四行分数</b>→<b>四个类别</b></div>

---

# 训练一轮后再评估

后续章节复用这个函数，每次调用只跑一轮。优化器由调用方创建。

~~~python
def train_epoch(net, opt):
    net.train()
    order = torch.randperm(len(train_ids), device=device)
    for idx in train_ids[order].split(256):
        opt.zero_grad()
        loss = criterion(net(images[idx]), labels[idx])
        loss.backward()
        opt.step()
~~~

每次对样本索引重排，图像与标签使用同一组索引。

---

<!-- _class: task -->

# 练习二　验证集准确率

~~~python
opt = torch.optim.SGD(linear.parameters(), lr=0.1)
for _ in range(3):
    train_epoch(linear, opt)
~~~

切换到评估模式，按批处理验证集。保存每个样本的预测类别，并计算正确数除以总数。

> 如果最后一批只有 16 个样本，各批准确率直接平均会怎样？

---

# 复盘　每张图计一次

~~~python
@torch.no_grad()
def predict(net, ids):
    net.eval()
    return torch.cat([net(images[i]).argmax(1)
                      for i in ids.split(256)])

pred = predict(linear, val_ids)
truth = labels[val_ids]
print("linear", (pred == truth).float().mean().item())
~~~

拼接后再求平均，最后一批的每个样本和其他样本权重相同。

---

# 混淆矩阵的行和列分别表示什么？

|真实类别 ↓ ／ 预测类别 →|上衣|裤子|鞋|
|---|---:|---:|---:|
|上衣|8|1|1|
|裤子|2|8|0|
|鞋|0|1|9|

教学例中，正确数为 25，总数为 30。上衣召回率为 8/10，上衣精确率为 8/(8+2)。

> 哪个方向的错误最多？有 2 条裤子被分为上衣。

---

<!-- _class: task -->

# 练习三　找出最常见的错分方向

类别编号从 0 到 9。将一对真实值和预测值编码成 10 × 真实值 + 预测值。

1. 用 bincount 统计 100 种组合，再恢复为 10 × 10 的表。
2. 排除对角线，找出最大项的行号和列号。
3. 取回一个对应的验证样本，观察它与预测类别有何共同特征。

---

# 复盘　从计数回到原图

~~~python
cm = torch.bincount(10 * truth + pred, minlength=100).view(10, 10)
assert cm.sum() == len(truth)
off = cm.clone()
off.fill_diagonal_(0)
i, j = divmod(off.argmax().item(), 10)
print(data.classes[i], data.classes[j], off[i, j].item())
k = val_ids[(truth == i) & (pred == j)][0]
import matplotlib.pyplot as plt
plt.imshow(images[k, 0].cpu(), cmap="gray")
plt.show()
~~~

这段代码假设至少存在一次误分类。交换 i 和 j 后，错分次数可能不同。

---

# 实验记录　最常见的错分方向

线性分类器训练 3 轮后，在 10,000 个验证样本上得到 **82.11%** 的准确率。

最大非对角项出现在 Pullover → Coat。共有 154 张套头衫被分成外套。

> 154 是错分数量。要计算这类错误占所有真实套头衫的比例，应除以混淆矩阵中哪一行的总数？

**环境**　RTX 5090 D，PyTorch 2.10.0+cu128。本页为单次运行结果。

---

# 离堂题　怎样判断模型改进了？

同学甲换了网络，也重新随机划分了验证集。准确率提高 1 个百分点。能把变化归因于网络吗？

> 两组验证样本不同。复用 split.pt 和相同预处理，记录训练设置，再比较模型。

下一章在相同输入和输出之间加入隐藏层。

[《动手学深度学习》对应章节](https://zh.d2l.ai/chapter_linear-classification/index.html)　·　[课程首页](/courses/deep-learning-fundamentals/)
