---
marp: true
title: 第 8 章　卷积神经网络
lang: zh-CN
paginate: true
header: 深度学习基础　/　昇腾 310B 版
footer: 第 8 章　卷积神经网络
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

**第 8 章**

# 卷积神经网络

怎样保留相邻像素的位置关系？

<div class="path"><b>局部窗口</b>→<b>共享权重</b>→<b>池化</b>→<b>分类</b></div>

---

# 展平之后，什么信息需要重新学习？

两张图只有一条竖边，第二张向右平移一格。全连接层给不同位置分配不同权重。

卷积层把同一组权重滑过多个位置。同一个边缘检测器可以响应不同位置的边缘。

> 今天先手算一个窗口，再用两层卷积替换第 6 章的隐藏层。

---

# 手算一个 2 × 2 窗口

|输入行|第 1 列|第 2 列|第 3 列|
|---|---:|---:|---:|
|上|1|1|0|
|中|1|1|0|
|下|1|1|0|

卷积核两行均为 [1, −1]。每次向右移动一格，把左列之和减去右列之和。

左上角为 1 − 1 + 1 − 1 = 0，右上角为 1 − 0 + 1 − 0 = 2。

---

<!-- _class: task -->

# 练习一　核对四个位置的响应

~~~python
import torch
from torch import nn
torch.manual_seed(42)
device = "cuda" if torch.cuda.is_available() else "cpu"
print(device)
~~~



~~~python
import torch.nn.functional as F
x = torch.tensor([[1.,1.,0.]] * 3, device=device)[None, None]
kernel = torch.tensor([[1.,-1.]] * 2, device=device)[None, None]
print(F.conv2d(x, kernel))
~~~

先写出完整输出。交换卷积核两列后，哪个位置响应最大？请区分数值最大和绝对值最大。

---

# 复盘　方向由权重符号决定

原核输出的两行均为 [0, 2]。交换两列后变为 [0, −2]，绝对值最大的位置保持在右列。

~~~python
out = F.conv2d(x, kernel)
torch.testing.assert_close(F.conv2d(x, kernel.flip(-1)), -out)
print(out.relu(), (-out).relu())
~~~

PyTorch 的卷积层按互相关方式计算。紧接 ReLU 会截掉负响应。

---

# 输出尺寸取决于能放下多少个窗口

普通卷积取膨胀率 1，单轴输出长度为 floor((输入 + 2 × 填充 − 核宽) / 步幅) + 1。

|输入|核宽|填充|步幅|输出|
|---:|---:|---:|---:|---:|
|28|3|1|1|28|
|28|3|0|1|26|
|28|3|1|2|14|

> 步幅取 2 时，最后不完整的窗口怎样处理？默认向下取整。

---

# 通道决定参数量

一个输出通道需要覆盖所有输入通道。输入有 8 个通道，输出有 16 个通道，每个核宽高为 3。

<div class="path"><b>8 张特征图</b>→<b>每组 8×3×3</b>→<b>16 组卷积核</b>→<b>16 张特征图</b></div>

每组有 72 个权重和 1 个偏置，共 16 × 73 = **1,168** 个参数。改变图片宽高会改变计算量，卷积核数量保持固定。

---

# 池化保留窗口里的哪个数？

~~~python
patch = torch.tensor([[1., 4.], [2., 5.]], device=device)[None, None]
print(F.max_pool2d(patch, 2).item())
print(F.avg_pool2d(patch, 2).item())
~~~

最大池化保留 5，平均池化返回 3。两者都会丢失部分空间细节。

> 交换 1 和 5 后，池化值仍然一样。能从这一个数恢复最大值的位置吗？

---

<!-- _class: task -->

# 练习二　补上线性层的输入维度

每个卷积使用 3 × 3 核、填充 1、步幅 1。池化窗口和步幅均为 2。

<div class="path"><b>1 × 28 × 28</b>→<b>卷积 8 通道</b>→<b>池化</b>→<b>卷积 16 通道</b>→<b>池化</b></div>

1. 写出每层输出的通道数、高和宽。
2. 计算展平后的长度，再算连接 10 个类别需要的参数量。
3. 如果换成 32 × 32 图像，哪一层的配置需要调整？

---

# 参考实现　两次池化后宽高为 7

~~~python
def make_cnn():
    return nn.Sequential(
        nn.Conv2d(1, 8, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
        nn.Conv2d(8, 16, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
        nn.Flatten(), nn.Linear(16 * 7 * 7, 10)
    ).to(device)

cnn = make_cnn()
print(sum(p.numel() for p in cnn.parameters()))
~~~

线性层有 7,850 个参数，模型共 9,098 个。若输入宽高改为 32，展平长度将变为 1,024。

---

# 用钩子逐层核对形状

~~~python
def report(layer, inputs, output):
    print(type(layer).__name__, tuple(output.shape))

hooks = [layer.register_forward_hook(report) for layer in cnn]
try:
    cnn(torch.zeros(1, 1, 28, 28, device=device))
finally:
    for hook in hooks:
        hook.remove()
~~~

两次池化后应依次看到 (1, 8, 14, 14) 和 (1, 16, 7, 7)。检查完成后移除钩子，避免每批都打印。

---

<!-- _class: task -->

# 练习三　与多层感知机做对照

回到第 5 章的数据环境，复用 train_epoch、predict 和同一份划分。使用第 6 章的 make_mlp。

两组都训练 5 轮，使用相同的 SGD 学习率和每轮采样顺序。先关闭 Dropout。

> 记录参数量和验证准确率。找一张两者预测不同的图，观察边缘或轮廓是否容易混淆。

---

# 参考实现　固定训练条件

~~~python
guesses = []
for build in (lambda: make_mlp(0.), make_cnn):
    torch.manual_seed(42)
    net = build()
    opt = torch.optim.SGD(net.parameters(), lr=0.1)
    for epoch in range(5):
        torch.manual_seed(100 + epoch)
        train_epoch(net, opt)
    guess = predict(net, val_ids)
    guesses.append(guess)
    print(sum(p.numel() for p in net.parameters()),
          (guess == labels[val_ids]).float().mean().item())
~~~

---

# 保存卷积模型与固定样本

~~~python
cnn = net.eval()
different = (guesses[0] != guesses[1]).nonzero().flatten()
if different.numel():
    pos = val_ids[different[0]]
    print(data.classes[labels[pos].item()])
    plt.imshow(images[pos, 0].cpu(), cmap="gray")
    plt.show()
torch.save(cnn.state_dict(), "cnn.pt")
torch.save(images[val_ids[:32]].cpu(), "samples.pt")
~~~

检查两种预测是否至少有一种正确。差异样本用于解释个案，整体验证准确率仍需覆盖完整验证集。

---

# 实验记录　比较相同训练轮数

|模型|参数量|第 5 轮验证准确率|
|---|---:|---:|
|多层感知机|101,770|82.04%|
|小型卷积网络|9,098|84.25%|

两组采用同一划分和采样顺序。表中使用最后一轮的结果，和第 6 章报告的最佳轮次口径不同。

**环境**　RTX 5090 D，PyTorch 2.10.0+cu128。本页为单次运行结果。

---

# 离堂题　参数少就一定运行快吗？

卷积权重在许多位置复用。参数量描述需要存储多少参数，运算次数还取决于特征图大小。

> 比较部署速度需要固定设备、输入、批大小和计时范围，并在预热后重复测量。

下一章冻结这份模型，先在主机上比较导出前后的分数。

[《动手学深度学习》对应章节](https://zh.d2l.ai/chapter_convolutional-neural-networks/index.html)　·　[课程首页](/courses/deep-learning-fundamentals/)
