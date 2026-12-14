---
marp: true
title: 第 6 章　模型组织与复现
lang: zh-CN
paginate: true
header: 深度学习基础　/　昇腾 310B 版
footer: 第 6 章　模型组织与复现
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

# 模型组织与复现

昨天保存的模型，今天还能给出相同的分数吗？

<div class="path"><b>保存配置</b>→<b>重建结构</b>→<b>载入权重</b>→<b>核对输出</b></div>

---

# 先定义怎样才算复现

拿同一张图片，两次都预测为鞋，是否足以说明输出相同？

|运行|类别 A|类别 B|预测|
|---|---:|---:|---|
|第一次|0.1|2.0|B|
|第二次|1.8|2.0|B|

类别相同仍可能掩盖分数变化。本章要求逐元素比较固定样本的原始输出。

---

# 拆开模型的四类信息

|信息|保存位置|遗漏的影响|
|---|---|---|
|层的类型与顺序|构造函数或配置|无法还原前向路径|
|权重、偏置和持久缓冲区|state_dict|预测依赖随机初值|
|像素缩放、类别顺序|预处理配置|输入或结果解释改变|
|优化器状态、训练轮次|训练检查点|继续训练时进度不一致|

本章先复现推理。精确续训还要考虑随机数状态、采样顺序与软件环境。

---

<!-- _class: task -->

# 练习一　找出状态字典里的参数

沿用第 5 章最后训练的 mlp。先预测哪些层会出现，再运行。

~~~python
for name, value in mlp.state_dict().items():
    print(name, tuple(value.shape))
~~~

为什么第一个权重的形状是 (128, 784)？ReLU 和 Dropout 的配置能否从这些权重恢复？

---

# 复盘　线性层按输出单元存权重

|键名|形状|含义|
|---|---|---|
|1.weight|(128, 784)|每个隐藏单元的一行权重|
|1.bias|(128,)|隐藏偏置|
|4.weight|(10, 128)|每个类别的一行权重|
|4.bias|(10,)|类别偏置|

PyTorch 线性层计算 XWᵀ + b。ReLU 和标准 Dropout 没有可训练参数，必须通过模型定义恢复。

---

# 固定一个可重放的输入

接着第 5 章运行。用验证集的前 8 张图做小型回归测试，保留原始索引。

~~~python
ids = val_ids[:8]
probe = images[ids]
mlp.eval()
with torch.no_grad():
    reference = mlp(probe)
print(probe.shape, reference.shape)
~~~

输入应为 (8, 1, 28, 28)，输出应为 (8, 10)。eval 控制层行为，no_grad 控制梯度记录。

---

# 把权重与实验配置一起保存

~~~python
torch.save({
    "weights": mlp.state_dict(), "dropout": 0.5,
    "classes": data.classes, "scale": 255,
    "ids": ids.cpu(), "input": probe.cpu(),
    "logits": reference.cpu(),
    "version": str(torch.__version__)
}, "mlp.pt")
~~~

归档时同时保留第 4 章的 split.pt。这里保存输入副本，便于独立检查模型计算。

---

<!-- _class: task -->

# 练习二　在新进程里重建模型

重新启动 Python，只读取自己的 mlp.pt。先打印键名，核对配置。

~~~python
import torch
from torch import nn
torch.manual_seed(42)
device = "cuda" if torch.cuda.is_available() else "cpu"
print(device)
~~~



~~~python
ckpt = torch.load("mlp.pt", map_location="cpu", weights_only=True)
print(ckpt.keys(), ckpt["version"])
~~~

按照第 5 章结构重建网络。严格加载权重，检查所有键是否匹配。

---

# 参考实现　先核对结构，再做推理

~~~python
restored = nn.Sequential(
    nn.Flatten(), nn.Linear(784, 128), nn.ReLU(),
    nn.Dropout(ckpt["dropout"]), nn.Linear(128, 10)
)
restored.load_state_dict(ckpt["weights"], strict=True)
restored.to(device).eval()
with torch.no_grad():
    actual = restored(ckpt["input"].to(device)).cpu()
~~~

strict 检查键名，形状也必须匹配。把 ReLU 改成 Sigmoid 仍可能加载成功，因为两者都没有参数。

---

# 误差要有量纲与容差

~~~python
expected = ckpt["logits"]
assert actual.shape == expected.shape
print("max error", (actual - expected).abs().max().item())
torch.testing.assert_close(actual, expected, rtol=1e-5, atol=1e-6)
~~~

逐项判据为 |实际值 − 参考值| ≤ atol + rtol × |参考值|。接近零时，绝对容差尤其重要。

> 这里的阈值用于同环境回读检查。换设备或精度后要重新评估。

---

<!-- _class: task -->

# 练习三　构造一次能加载却复现失败的实验

将模型的第 2 号模块替换为 Sigmoid，保持权重、输入与设备相同。

1. 再次严格加载权重，记录是否成功。
2. 计算新输出与参考输出的最大绝对差。
3. 恢复 ReLU，复跑断言。哪一项检查发现了结构差异？

---

# 复盘　比较前向路径

~~~python
import copy
changed = copy.deepcopy(restored)
changed[2] = nn.Sigmoid()
changed.load_state_dict(ckpt["weights"])
with torch.no_grad():
    other = changed(ckpt["input"].to(device)).cpu()
print("activation change", (other - expected).abs().max().item())
~~~

可以用相同方法检查重复除以 255 的错误。每轮只引入一个变化，便于定位原因。

---

# 实验记录　同一份权重的两次回读

|回读方式|8 张图上 logits 最大绝对差|
|---|---:|
|同一结构、同一组权重|0|
|将 ReLU 替换为 Sigmoid|10.4901|

两种结构都能载入权重，只有第一种通过固定样本检查。再换一批图片验证结果能否复现。

**环境**　RTX 5090 D，PyTorch 2.10.0+cu128。本页为单次运行结果。

---

# 离堂题　遇到不一致，先查哪一步？

<div class="path"><b>样本索引</b>→<b>像素与形状</b>→<b>层与权重</b>→<b>原始分数</b></div>

如果归档输入能复现，从原图重新预处理后却失败，优先检查像素缩放、通道顺序和数据类型。

**提交**　保存脚本、独立加载脚本、环境版本、最大误差及故障实验结果。

下一章把复现流程迁移到卷积模型。

[《动手学深度学习》对应章节](https://zh.d2l.ai/chapter_builders-guide/index.html)　·　[课程首页](/courses/deep-learning-fundamentals/)
