---
marp: true
title: 第 3 章　张量与自动微分
lang: zh-CN
paginate: true
header: 深度学习基础　/　昇腾 310B 版
footer: 第 3 章　张量与自动微分
style: |
  section { font: 28px/1.48 "Microsoft YaHei",sans-serif; color:#193933; background:#fafbf7; padding:68px 76px 76px; justify-content:center; }
  header,footer,section::after { font-size:17px; color:#54716a; }
  header,footer { left:76px; }
  h1 { color:#104b41; font-size:44px; line-height:1.25; margin:0 0 24px; }
  p,pre,ul,ol,table,blockquote { margin:10px 0; }
  strong,a { color:#00685d; }
  pre { padding:18px 26px; background:#edf1ee; font:24px/1.36 Consolas,monospace; border:0; }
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

# 张量与自动微分

两张图像进入同一个模型，误差怎样传回每个权重？

<div class="path"><b>输入 X</b>→<b>预测 ŷ</b>→<b>损失 L</b>→<b>梯度 ∇L</b></div>

---

# 先看一个会出错的预测

把一幅灰度图简化成两个特征，分别表示左右两半的平均亮度。用一组共享权重预测一个连续分数。

| 样本 | 左侧亮度 | 右侧亮度 | 目标分数 |
|---|---:|---:|---:|
| A | 1 | 2 | 4 |
| B | 3 | 4 | 8 |

假设两个权重都为 1，偏置为 0。模型把两列相加，得到 3 和 7。

> 两个预测都偏低 1 分。增加哪个权重，对损失的影响更大？

---

# 下课前，用三种证据回答这个问题

1. **形状**　画出输入、权重与预测的维度，解释为什么每个样本只得到一个分数。
2. **梯度**　手算两个权重的梯度，用 PyTorch 复核。
3. **误差**　用中心差分独立检查导数，解释步长如何影响结果。

在装有 PyTorch 的 Python 环境中按顺序运行示例。今天的计算都在主机 CPU 上完成。

~~~python
import torch
print(torch.__version__)
~~~

---

# 张量的每一条轴都要有含义

一张图的左侧亮度是一个数。记录左右两侧得到向量，再把两张图叠成一个批次。

| 表示 | Python 数据 | shape | 轴的含义 |
|---|---|---|---|
| 标量 | `1.` | `()` | 无轴 |
| 向量 | `[1., 2.]` | `(2,)` | 特征 |
| 矩阵 | `[[1., 2.], [3., 4.]]` | `(2, 2)` | 样本、特征 |
| 图像批次 | 32 张灰度图 | `(32, 1, 28, 28)` | 样本、通道、高、宽 |

> 形状为 (2,) 和 (2, 1) 的张量各有两个数。它们的轴数分别是多少？

---

# 先读形状、类型和设备

~~~python
X = torch.tensor([[1., 2.], [3., 4.]], dtype=torch.float32)
print(X.shape, X.ndim, X.numel())
print(X.dtype, X.device)
~~~

第一行打印 `torch.Size([2, 2]) 2 4`。这里有 2 条轴、4 个元素。

第二行打印 `torch.float32 cpu`。每个元素占 4 字节，4 个元素共占 16 字节的数据空间。

**为什么写小数点？** 省略显式类型时，PyTorch 会从数据推断类型。后面要求梯度的权重需要使用浮点类型。

---

# 索引取出一个样本，切片保留批次轴

~~~python
print(X[0])          # tensor([1., 2.])
print(X[0:1])        # tensor([[1., 2.]])
print(X[:, 1])       # tensor([2., 4.])
print(X[:, 1:2])     # tensor([[2.], [4.]])
~~~

<div class="path"><b>X<small>2 × 2</small></b>→<b>X[0]<small>长度 2 的向量</small></b><b>X[0:1]<small>1 × 2 的矩阵</small></b></div>

如果模型要求第一维始终是批大小，单独处理 A 时应选哪种写法？

---

# 从一张图到一个批次

NCHW 依次表示批大小、通道数、高度和宽度。灰度图只有一个通道。

~~~python
images = torch.arange(2 * 28 * 28).reshape(2, 1, 28, 28)
one = images[0:1]
flat = images.flatten(start_dim=1)
print(one.shape, flat.shape)
~~~

<div class="path"><b>2 × 1 × 28 × 28<small>两张图</small></b>→<b>2 × 784<small>每行一张图</small></b></div>

这里用连续整数模拟像素位置。`flatten(1)` 把每张图的后三维合并，保留样本之间的边界。

---

# 矩阵乘法把每一行变成一个分数

<div class="path"><b>X<small>2 个样本 × 2 个特征</small></b>@<b>w<small>2 个特征 × 1 个输出</small></b>→<b>ŷ<small>2 个样本 × 1 个输出</small></b></div>

~~~python
w = torch.tensor([[1.], [1.]])
pred = X @ w
print(pred.tolist())   # [[3.0], [7.0]]
~~~

A 的分数为 1 × 1 + 2 × 1 = 3。B 的分数为 3 × 1 + 4 × 1 = 7。

> 如果需要每张图输出 10 个类别分数，权重矩阵的第二维应该是多少？

---

# 逐元素乘法与矩阵乘法做了什么？

把权重换成 2 和 3，先观察每个特征分别贡献了多少。

~~~python
weights = torch.tensor([2., 3.])
terms = X * weights
scores = X @ weights
print(terms.tolist())     # [[2.0, 6.0], [6.0, 12.0]]
print(scores.tolist())    # [8.0, 18.0]
assert torch.equal(terms.sum(dim=1), scores)
~~~

`*` 将同一组权重逐行相乘。`@` 在这里还沿特征轴求和。

**想一想**　把 `weights` 改成形状 (2, 1) 的列向量，`X * weights` 会按行还是按列缩放？

---

# 广播从最右边的轴开始对齐

对应维度相等或至少一方为 1 时可以广播。缺少的左侧维度视作 1。

| 左侧 | 右侧 | 输出 | 含义 |
|---|---|---|---|
| (2, 3) | (3,) | (2, 3) | 每列加一个偏置 |
| (2, 3) | (2, 1) | (2, 3) | 每行加一个偏置 |
| (2, 3) | (2,) | 报错 | 最右侧的 3 与 2 冲突 |
| (2, 1) | (2,) | (2, 2) | 每行与两个元素分别运算 |

上一页的列向量会按行缩放。最后一行的运算可以执行，却可能改变任务含义。

---

<!-- _class: task -->

# 练习一　给批量分类器加偏置

**用时 4 分钟**　先写出预期形状，再运行代码。每行是一个样本，每列是一个类别。

~~~python
features = torch.tensor([[1., 2.], [3., 4.]])
W = torch.tensor([[1., 0., 1.], [0., 1., -1.]])
bias = torch.tensor([0., 1., 2.])
~~~

1. 用矩阵乘法和加法计算两个样本的三类分数。
2. 用 `assert` 检查输出形状，并手算第一行核对。
3. 如果只取第一个样本，怎么保留 (1, 3) 的输出形状？

---

# 练习一复盘　偏置沿批次轴共享

~~~python
logits = features @ W + bias
assert logits.shape == (2, 3)
assert logits[0].tolist() == [1., 3., 1.]
first = features[:1] @ W + bias
assert first.shape == (1, 3)
print(logits.tolist())    # [[1.0, 3.0, 1.0], [3.0, 5.0, 1.0]]
~~~

第一行乘权重后得到 [1, 2, −1]，再加 [0, 1, 2]，得到 [1, 3, 1]。

> 把 `features[:1]` 换成 `features[0]`，分数相同，形状会变成 (3,)。

---

# 预测全部偏低 1 分，为什么损失是 9？

~~~python
target = torch.tensor([4., 8.])
error = pred - target
print(error.tolist())          # [[-1.0, -5.0], [3.0, -1.0]]
print(error.square().mean())   # tensor(9.)
~~~

预测形状为 (2, 1)，目标形状为 (2,)。广播让 A 的预测同时减去了 A 和 B 的目标。

| 预测 | 减去 A 的目标 4 | 减去 B 的目标 8 |
|---|---:|---:|
| A 的 3 | **−1** | −5 |
| B 的 7 | 3 | **−1** |

---

# 修复样本配对，再计算均方误差

~~~python
y = target.reshape(-1, 1)
assert pred.shape == y.shape
residual = pred - y
loss = residual.square().mean()
print(residual.tolist(), loss.item())   # [[-1.0], [-1.0]] 1.0
~~~

<div class="path"><b>预测减目标<small>−1，−1</small></b>→<b>逐项平方<small>1，1</small></b>→<b>取平均<small>L = 1</small></b></div>

> 每个样本只和自己的目标比较。计算逐样本损失前，先检查两个张量的形状。

---

# 导数描述一次小调整的影响

先看只有一个权重的模型。输入为 2，预测为 2w，目标为 6。

<div class="path"><b>w = 1</b>→<b>2w = 2</b>→<b>2w − 6 = −4</b>→<b>L = 16</b></div>

损失函数为 L(w) = (2w − 6)²。根据链式法则，L′(w) = 2(2w − 6) × 2。

当 w = 1 时，导数是 **−16**。若把 w 增加 0.01，损失预计减少约 0.16。

实际损失为 (2.02 − 6)² = 15.8404。为什么估计值只在小范围内准确？

---

# 沿计算图从右向左求导

<div class="path"><b>w<small>1</small></b>→<b>z = 2w<small>2</small></b>→<b>r = z − 6<small>−4</small></b>→<b>L = r²<small>16</small></b></div>

| 反向经过的运算 | 局部导数 | 传回的梯度 |
|---|---|---|
| 平方 | 2r = −8 | ∂L/∂r = −8 |
| 减常数 | 1 | ∂L/∂z = −8 × 1 = −8 |
| 乘常数 | 2 | ∂L/∂w = −8 × 2 = −16 |

从标量损失出发，初始梯度 ∂L/∂L = 1。每经过一步，就乘上这一步的局部导数。

---

# 用 backward() 复核手算结果

~~~python
a = torch.tensor(1., requires_grad=True)
z = 2 * a
r = z - 6
L = r.square()
print(a.grad)           # None
L.backward()
print(a.grad.item())    # -16.0
print(a.item())         # 1.0
~~~

`requires_grad=True` 让 PyTorch 跟踪相关运算。调用 `backward()` 后，叶子张量 `a` 的梯度写入 `a.grad`。

> 此刻参数仍为 1。计算梯度和更新参数是两个独立步骤。

---

# 两个样本共用权重，梯度如何合并？

回到开场的两个样本。L = (r₁² + r₂²) / 2，所以每个残差收到的梯度都是 2rᵢ / 2 = −1。

| 来源 | 对左侧权重的梯度贡献 | 对右侧权重的梯度贡献 |
|---|---:|---:|
| A，特征 [1, 2] | −1 × 1 = −1 | −1 × 2 = −2 |
| B，特征 [3, 4] | −1 × 3 = −3 | −1 × 4 = −4 |
| 求和 | **−4** | **−6** |

相同的微小增量下，**增加右侧权重**能让当前损失下降得更快。

> 如果把损失的平均值换成总和，两个梯度会怎样变化？

---

<!-- _class: task -->

# 练习二　验证共享权重的梯度

**用时 5 分钟**　保留以下输入，用 PyTorch 求出两个权重的梯度。

~~~python
X = torch.tensor([[1., 2.], [3., 4.]])
y = torch.tensor([[4.], [8.]])
w = torch.ones(2, 1, requires_grad=True)
~~~

1. 计算 `X @ w`，检查预测与目标的形状。
2. 构造标量均方误差，反向传播并打印 `w.grad`。
3. 清空梯度，重新前向计算，把 `mean()` 换成 `sum()` 再求导。

**提交**　记录两组梯度，并解释两者之间的倍数来自哪里。

---

# 练习二复盘　平均值与总和

~~~python
pred = X @ w
assert pred.shape == y.shape
(pred - y).square().mean().backward()
print(w.grad.tolist())      # [[-4.0], [-6.0]]

w.grad = None
(X @ w - y).square().sum().backward()
print(w.grad.tolist())      # [[-8.0], [-12.0]]
~~~

本例共有两个平方误差。平均值带有 1/2 的系数，求导后这个系数仍然保留。

> 如果漏掉 `w.grad = None`，第二次打印会得到什么？

---

# 同一参数的梯度默认会累加

对同一叶子张量多次反向传播，新的贡献会加到已有的梯度上。

~~~python
a = torch.tensor(3., requires_grad=True)
for _ in range(2):
    (a ** 2).backward()
    print(a.grad.item())    # 6.0，随后 12.0
~~~

上一页若未清零，结果为 [−4, −6] + [−8, −12] = **[−12, −18]**。

每轮独立训练前，使用 `optimizer.zero_grad()` 或把参数的 `.grad` 设为 `None`。示例在每次循环中都重新计算了平方。

---

# 向量输出要先选定求导目标

两个输出分别为 x 和 x²。在 x = 3 处，它们的导数分别为 1 和 6。

~~~python
x = torch.tensor(3., requires_grad=True)
outputs = torch.stack([x, x ** 2])
outputs.backward(torch.tensor([1., 2.]))
print(x.grad.item())     # 13.0
~~~

指定上游梯度 [1, 2]，等价于对 x + 2x² 求导，结果为 1 + 2 × 6 = 13。

> 若只关心第二个输出，应该传入哪两个数？把第一个系数设为 0，第二个设为 1。

---

# 用中心差分独立检查导数

取 f(x) = x³ − 2x，在 x = 2 处，解析导数为 3x² − 2 = **10**。

<div class="path"><b>x − h<small>1.9</small></b><b>x<small>2.0</small></b><b>x + h<small>2.1</small></b></div>

当 h = 0.1 时，左右两点的函数值为 3.059 和 5.061。

两点间的割线斜率为 **(5.061 − 3.059) / 0.2 = 10.01**。

为什么还差 0.01？展开这个三次多项式，中心差分的结果恰好是 3x² − 2 + h²。

---

<!-- _class: task -->

# 练习三　步长越小，结果越准吗？

**用时 6 分钟**　先用双精度运行，再切换到单精度。

~~~python
def f(x):
    return x ** 3 - 2 * x

x = torch.tensor(2., dtype=torch.float64, requires_grad=True)
steps = [1e-1, 1e-3, 1e-5, 1e-7, 1e-9]
~~~

1. 用 `backward()` 计算自动微分梯度。
2. 对每个 h 计算 [f(x + h) − f(x − h)] / (2h)。
3. 列出步长、差分值及相对解析导数 10 的绝对误差。

> 找到单精度下误差开始增大的位置。检查此时 x + h 与 x 还能否区分。

---

# 练习三复盘　把误差打印出来

~~~python
for dtype in (torch.float64, torch.float32):
    x = torch.tensor(2., dtype=dtype, requires_grad=True)
    f(x).backward()
    print(dtype, "autograd", x.grad.item())
    with torch.no_grad():
        for h in steps:
            slope = (f(x + h) - f(x - h)) / (2 * h)
            print(h, slope.item(), abs(slope.item() - 10))
~~~

`torch.no_grad()` 让数值检查只计算函数值。它不影响已经得到的 `x.grad`。

**观察**　步长很小时，浮点数可能把相邻的采样点存成同一个数。

---

# 两种精度下的误差变化

下表给出 CPU 示例中中心差分与解析导数 10 的绝对误差，保留三位有效数字。

| 步长 h | float64 | float32 |
|---:|---:|---:|
| 10⁻¹ | 1.00 × 10⁻² | 1.00 × 10⁻² |
| 10⁻³ | 1.00 × 10⁻⁶ | 1.29 × 10⁻⁴ |
| 10⁻⁵ | 1.99 × 10⁻¹⁰ | 1.36 × 10⁻² |
| 10⁻⁷ | 5.26 × 10⁻⁹ | 4.04 |
| 10⁻⁹ | 8.27 × 10⁻⁷ | 10.0 |

当两个采样点都舍入到 2 时，分子变为 0，差分值也变成 0。此时误差为 10。

> 选择步长时，既要控制近似公式的误差，也要考虑浮点舍入。

---

# 从训练切换到昇腾 310B 推理

训练时需要损失和反向传播。部署时首先要约定模型接收什么数据、返回什么结果。

<div class="path"><b>主机输入<small>1 × 1 × 28 × 28</small></b>→<b>分类模型<small>前向计算</small></b>→<b>类别分数<small>1 × 10</small></b></div>

第 9 章将保存预处理后的输入和主机分数，第 10 章用同一份输入在板端复核。这里先检查约定的主机输入。

~~~python
sample = torch.zeros(1, 1, 28, 28, dtype=torch.float32)
assert sample.shape == (1, 1, 28, 28)
assert sample.dtype == torch.float32
~~~

转换后还要核对 OM 模型的实际输入描述、布局和类型。

---

# 离堂题　走一步，损失会下降吗？

开场模型的权重是 [1, 1]，均方误差为 1，梯度为 [−4, −6]。

1. 学习率取 0.01，按 **新权重 = 原权重 − 学习率 × 梯度** 计算两个新权重。
2. 对 A = [1, 2] 和 B = [3, 4] 重新预测。目标仍为 4 和 8。
3. 写出新的均方误差。能否只靠梯度的符号保证任意步长都让损失下降？

> 先手算，再用 Python 验证。保留两行一列的目标形状。

---

# 一步更新把均方误差降到 0.5576

~~~python
w0 = torch.ones(2, 1)
gradient = torch.tensor([[-4.], [-6.]])
for rate in (0.01, 0.1):
    updated = w0 - rate * gradient
    scores = X @ updated
    mse = (scores - y).square().mean()
    print(rate, scores.flatten().tolist(), round(mse.item(), 4))
~~~

| 学习率 | 新权重 | 新预测 | 均方误差 |
|---|---|---|---:|
| 0.01 | [1.04, 1.06] | [3.16, 7.36] | 0.5576 |
| 0.1 | [1.4, 1.6] | [4.6, 10.6] | 3.56 |

同一方向也可能走过头。下一章用损失曲线比较不同学习率。

---

# 课后自查与参考资料

- 能否说出批次轴和特征轴，并用断言拦住意外广播？
- 能否从两个样本的残差推回共享权重的梯度？
- 能否用解析导数解释自动微分与中心差分之间的差异？

**延伸阅读**

[《动手学深度学习》预备知识](https://zh.d2l.ai/chapter_preliminaries/index.html)　·　[PyTorch 自动微分入门](https://docs.pytorch.org/tutorials/beginner/basics/autogradqs_tutorial.html)　·　[广播规则](https://docs.pytorch.org/docs/stable/notes/broadcasting.html)

[返回课程首页](/courses/deep-learning-fundamentals/)
