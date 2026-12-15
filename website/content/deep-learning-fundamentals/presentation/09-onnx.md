---
marp: true
title: 第 9 章　ONNX 导出与主机验证
lang: zh-CN
paginate: true
header: 深度学习基础　/　昇腾 310B 版
footer: 第 9 章　ONNX 导出与主机验证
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

**第 9 章**

# ONNX 导出与主机验证

导出文件能打开，怎样证明它算对了？

<div class="path"><b>模型与样本</b>→<b>ONNX</b>→<b>主机对照</b>→<b>保存基准</b></div>

---

# 先写清楚输入输出约定

|项目|本章约定|
|---|---|
|输入名与形状|image，固定 [1, 1, 28, 28]|
|类型与布局|float32，NCHW|
|数值范围|原始像素除以 255，范围 [0, 1]|
|输出|logits，形状 [1, 10]，按数据集类别顺序|

第 8 章保留了 32 个样本。固定批大小为 1，意味着需要运行 32 次。

---

# 加载并核对权重

在第 8 章环境中运行。主机参考使用同一份权重和固定样本，ONNX Runtime 选用 CPU 后端。

~~~python
import numpy as np
import onnx
import onnxruntime as ort
model = make_cnn()
model.load_state_dict(torch.load("cnn.pt", map_location=device,
                                 weights_only=True))
model.eval()
samples = torch.load("samples.pt", weights_only=True)
assert samples.shape == (32, 1, 28, 28)
~~~

---

<!-- _class: task -->

# 练习一　检查导出样本

样本文件中有 32 张图。请取出第一张，保持批次维，检查数值范围、类型和形状。

1. samples[0] 和 samples[:1] 的形状分别是什么？
2. 保存的图像已经归一化，再除一次 255 会怎样？
3. 如果拿到的数据包含 NaN，应该在何时停止？

---

# 复盘　维度相同也可能输入错误

~~~python
example = samples[:1].to(device)
assert example.shape == (1, 1, 28, 28)
assert samples.dtype == torch.float32
assert torch.isfinite(samples).all()
assert 0 <= samples.min() and samples.max() <= 1
print(samples.min().item(), samples.max().item())
~~~

重复归一化后的数据仍在 [0, 1] 内。范围检查只能排除部分错误，最好与固定样本逐元素比较。

---

# 导出模型时明确指定名称和版本

~~~python
torch.onnx.export(
    model, (example,), "fashion.onnx",
    input_names=["image"], output_names=["logits"],
    opset_version=17, dynamo=False
)
~~~

本例采用 PyTorch 2.10 的传统导出路径，固定示例形状。opset 规定算子语义版本，转换前要核对目标工具对算子的支持。

> 导出包含模型的前向运算。除以 255 的预处理在本例中由调用方负责。

---

# 先查图结构，再查运行时接口

~~~python
onnx.checker.check_model("fashion.onnx")
session = ort.InferenceSession(
    "fashion.onnx", providers=["CPUExecutionProvider"])
for info in session.get_inputs() + session.get_outputs():
    print(info.name, info.shape, info.type)
~~~

结构检查用于发现不合法的模型描述。接口检查用于确认输入名和张量约定。下一步还需用同一输入核对数值。

---

<!-- _class: task -->

# 练习二　比较同一张图片的十个分数

对两个后端使用完全相同的像素。先比较形状，再逐元素相减。

|待记录的量|能回答什么问题|
|---|---|
|最大绝对差|最偏离的类别相差多少|
|Top-1 是否相同|最高分类别是否发生改变|
|前两名分差|类别排序是否容易翻转|

> 若两次输出依次为 [1.000, 0.999] 和 [0.999, 1.000]，最大绝对差是多少？

---

# 复盘　小误差也可能改变排序

~~~python
def compare_one(sample):
    x = sample.numpy()
    with torch.no_grad():
        ref = model(sample.to(device)).cpu().numpy()
    out = session.run(["logits"], {"image": x})[0]
    assert ref.shape == out.shape == (1, 10)
    assert np.isfinite(out).all() and np.isfinite(ref).all()
    return ref, out

ref, out = compare_one(samples[:1])
print(np.abs(ref - out).max(), ref.argmax(), out.argmax())
~~~

上一页的误差仅为 0.001，但第一名已经改变。接近并列时，需同时报告误差和类别。

---

# 扩展到固定的 32 个样本

~~~python
pairs = [compare_one(row) for row in samples.split(1)]
refs, outputs = [np.concatenate(items) for items in zip(*pairs)]
delta = np.abs(refs - outputs).max(axis=1)
same = refs.argmax(1) == outputs.argmax(1)
print("ONNX", delta.max(), same.sum(), len(same))
np.testing.assert_allclose(outputs, refs, rtol=1e-4, atol=1e-5)
~~~

这是主机导出对照采用的课堂容差。若断言失败，先定位最大误差样本，记录运行后端和数值精度。

---

<!-- _class: task -->

# 练习三　故意制造预处理差异

保持模型文件相同，只在 ONNX 一侧重复除以 255。

1. 比较第一个样本在错误输入和正确输入时的输出。
2. 即使最高分类别没有变化，还能用什么证据发现异常？
3. 写一条断言，在模型执行前就拒绝这份输入。

---

# 复盘　沿数据流定位第一个差异

~~~python
original = samples[:1].numpy()
wrong = original / 255
bad = session.run(None, {"image": wrong})[0]
print("input", np.max(np.abs(original - wrong)))
print("output", np.max(np.abs(outputs[:1] - bad)))
assert not np.array_equal(original, wrong)
~~~

部署检查可使用 np.testing.assert_array_equal(candidate, original)。先比较输入，能避免把预处理差异误判为算子误差。

---

# 给板端准备可重放的输入

~~~python
np.save("inputs.npy", samples.numpy())
np.save("host.npy", outputs)
np.save("ids.npy", val_ids[:32].cpu().numpy())
print(outputs.shape, samples[0].numel() * samples.element_size())
~~~

host.npy 保存 ONNX Runtime 的原始输出。每个 float32 输入占 784 × 4 = 3,136 字节，十个 float32 输出占 40 字节。

> 文件带有 NumPy 头部。读取时使用 np.load，再取连续数组的实际数据。

---

# 实验记录　固定样本的输出差异

PyTorch 使用 GPU，ONNX Runtime 使用 CPU。32 个固定样本的 Top-1 预测全部一致，原始分数的最大绝对差为 **2.86 × 10⁻⁶**。

第一个样本在 ONNX 一侧重复除以 255 后，最大输出差增至约 8.98。

> 在核对后端之前，先确认两边实际收到的输入相同。

**环境**　RTX 5090 D，PyTorch 2.10.0+cu128。本页为单次运行结果。

---

# 离堂题　32 次一致代表什么？

即使每次 Top-1 都一致，也只能说明两个后端在这批输入上选出了相同的类别。模型本身可能同时分错。

<div class="path"><b>PyTorch</b>→<b>ONNX Runtime</b>→<b>板端 OM</b></div>

第 10 章将以中间结果为参照。保存模型、输入、输出、样本索引以及版本信息，避免混用不同轮次的文件。

[ONNX Runtime](https://onnxruntime.ai/docs/api/python/api_summary.html)　·　[课程首页](/courses/deep-learning-fundamentals/)
