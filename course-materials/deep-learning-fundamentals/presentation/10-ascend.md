---
marp: true
title: 第 10 章　昇腾 310B 推理与结果对照
lang: zh-CN
paginate: true
header: 深度学习基础　/　昇腾 310B 版
footer: 第 10 章　昇腾 310B 推理与结果对照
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

**第 10 章**

# 昇腾 310B 推理与结果对照

同一张图片换到板端，怎样定位预测差异？

<div class="path"><b>输入约定</b>→<b>ATC 转换</b>→<b>OM 推理</b>→<b>误差分析</b></div>

---

# 先确定比较的两端

第 9 章在主机保存了 32 个输入和 ONNX Runtime 的输出。今天在昇腾 310B 运行 OM，逐行比较相同样本。

|位置|任务|产物|
|---|---|---|
|主机|保存原始输入和参考输出|inputs.npy、host.npy、ids.npy|
|CANN 编译环境|从 fashion.onnx 转换模型|fashion.om、转换日志|
|昇腾板端|按原顺序推理|board.npy|

> 本章提供板端操作与验证练习。板端误差和速度需要在实际设备上采集。

---

# 为什么转换前要核对芯片？

ATC 根据目标 SoC 选择编译策略。记录板卡型号、驱动、CANN、ATC 版本及模型来源。

~~~bash
npu-smi info
atc --version
python -c "from ais_bench.infer.interface import InferSession"
~~~

在板端查询设备，在安装 CANN Toolkit 的机器检查 ATC。推理示例使用匹配环境的 ais_bench 和 aclruntime。

> 按实际芯片名称与工具支持范围填写目标。8T 或 20T 的算力标识不能直接用作 soc_version。

---

<!-- _class: task -->

# 练习一　转换前的输入检查

~~~python
import numpy as np
inputs = np.load("inputs.npy")
host = np.load("host.npy")
ids = np.load("ids.npy")
print(inputs.shape, inputs.dtype, host.shape)
~~~

1. 模型每次只接收一张图，怎样切片才能保留批次维？
2. 计算输入和输出为 float32 时的单次数据字节数。
3. 设计一条检查，防止参考输出与输入的样本数不同。

---

# 复盘　检查样本数、字节数和数值范围

~~~python
assert inputs.shape == (32, 1, 28, 28)
assert inputs.dtype == np.float32
assert host.shape == (len(inputs), 10)
assert ids.shape == (len(inputs),)
assert np.isfinite(inputs).all() and np.isfinite(host).all()
one = np.ascontiguousarray(inputs[:1])
assert one.nbytes == 3136 and host[:1].nbytes == 40
print(one.min(), one.max())
~~~

字节数相同仍可能顺序错误。传输前后用 sha256sum 核对相同的模型与样本文件。

---

# 把 ONNX 转成固定形状的 OM

在已加载 CANN 环境的 Bash 中，把核实过的完整 SoC 名称输入下方命令。

~~~bash
read -r -p "Target SoC: " SOC
set -o pipefail
atc --model=fashion.onnx --framework=5 --output=fashion \
    --input_format=NCHW --input_shape="image:1,1,28,28" \
    --soc_version="${SOC:?}" 2>&1 | tee atc.log
~~~

framework=5 指定 ONNX。image 必须与图输入名称相同。确认本次命令成功并生成新的 fashion.om 后再传到目标板。

---

# 转换失败时如何缩小范围？

|现象|先核对|下一步|
|---|---|---|
|找不到输入|图的输入名|对照第 9 章打印结果|
|形状不匹配|布局与批大小|用固定形状重新导出|
|算子转换失败|算子类型和版本|检查本机 CANN 支持范围|
|加载失败|目标 SoC、运行环境|比对编译和运行环境记录|

每次只改一个条件，保留原日志。更改模型结构或导出设置后，要重新做主机对照。

---

# 从 AscendCL 到 Python 推理接口

<div class="path"><b>选择设备</b>→<b>加载 OM</b>→<b>准备缓冲区</b>→<b>执行与读回</b>→<b>释放资源</b></div>

直接使用 AscendCL 时，需要管理设备、模型、数据集和内存。本次练习通过 InferSession 管理推理会话。

~~~python
from ais_bench.infer.interface import InferSession
session = InferSession(0, "fashion.om")
~~~

示例使用设备 0。先确认该设备可用。下一页在同一进程中查看模型描述并释放会话。

---

<!-- _class: task -->

# 练习二　查看模型实际需要的输入

~~~python
try:
    for item in session.get_inputs() + session.get_outputs():
        print(item.name, item.shape, item.datatype, item.size)
finally:
    session.free_resource()
~~~

把实际输入输出与第 9 章的约定逐项核对。若发现输入需要 float16，直接传入 3,136 字节的 float32 数组是否合适？

> 下页示例仅用于已确认单输入、单输出、固定 NCHW 和 float32 接口的模型。

---

# 参考实现　逐样本推理并保持顺序

在板端读取与练习一相同的 inputs.npy。每次提交一个连续的四维张量。

~~~python
session = InferSession(0, "fashion.om")
rows = []
try:
    for i in range(len(inputs)):
        x = np.ascontiguousarray(inputs[i:i+1])
        scores, = session.infer([x])
        assert scores.shape == (1, 10)
        rows.append(scores.copy())
finally:
    session.free_resource()
np.save("board.npy", np.concatenate(rows))
~~~

若实际接口类型不同，应按模型描述调整转换与检查，并记录引入的精度变化。

---

<!-- _class: task -->

# 练习三　建立逐样本对照表

把 board.npy 放回含 host.npy 和 ids.npy 的目录，使用同一份样本编号。

1. 拒绝形状不一致、含非有限数的输出。
2. 按样本计算最大绝对误差和 Top-1 是否一致。
3. 找到误差最大的样本，并列出所有排序发生变化的样本。

> 如果实际板端输出尚未取得，先运行下一页的独立算例验证统计逻辑。

---

# 用两行模拟分数检查统计逻辑

~~~python
import numpy as np
def measure(a, b):
    assert a.shape == b.shape and a.ndim == 2
    assert np.isfinite(a).all() and np.isfinite(b).all()
    err = np.abs(a.astype(np.float64) - b).max(axis=1)
    return err, a.argmax(1) == b.argmax(1)

a = np.array([[1., 0.], [0.51, 0.49]])
b = np.array([[0.9, 0.], [0.49, 0.51]])
print(measure(a, b))
~~~

第一行相差 0.1，排序相同。第二行只差 0.02，排序却翻转。这是构造的例子。

---

# 复盘　用样本编号追回原图

~~~python
board = np.load("board.npy")
err, same = measure(host, board)
print("Top-1", same.sum(), len(same))
print("max", ids[err.argmax()], err.max())
for i in np.flatnonzero(~same):
    print(ids[i], host[i].argmax(), board[i].argmax(), err[i])
report = np.column_stack([ids, err, same])
np.savetxt("compare.csv", report, delimiter=",",
           header="id,max_abs_error,top1_equal", comments="")
~~~

若结果差异很大，先核对文件、样本顺序与输入字节，再追查模型转换和计算精度。

---

# 测速度时，把计时范围说清楚

<div class="path"><b>读文件</b>→<b>预处理</b>→<b>推理调用</b>→<b>读回输出</b>→<b>后处理</b></div>

准备好输入后先预热，再对同一批大小重复计时。用 time.perf_counter 记录同步调用起止时刻，报告样本数、中位数和第 95 百分位。

> Python 会话调用可能包括内存复制和结果转换。把这个时间标为接口调用耗时。端到端耗时还应覆盖数据准备和后处理。

---

# 离堂题　哪些结论需要更多证据？

类别一致率只能描述两个后端在同一批输入上的一致程度。判断分类准确率还需要真实标签。判断实时性还要有应用的时间预算。

**提交**　记录芯片与环境、转换日志、输入输出描述、逐样本误差表和差异分析。缺少设备时提交模拟统计与待验证项。

[Ascend 推理接口指南](https://gitee.com/ascend/tools/blob/ec952b56d45be60becf2f5f2717db8cf09569502/ais-bench_workload/tool/ais_bench/API_GUIDE.md)

[昇腾 310B 开发教程](/courses/ascend310b/book/chapter2.html)　·　[课程首页](/courses/deep-learning-fundamentals/)
