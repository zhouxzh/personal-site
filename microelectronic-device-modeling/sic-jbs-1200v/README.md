# 1200 V 4H-SiC JBS 保护环

[课程专题](https://zhouxianzhong.cn/courses/microelectronic-device-modeling/presentation/09-sic-jbs-1200v) · [仿真记录](results/2026-12-15/README.md) · [结果分析](results/2026-12-15/run/v1200/README.md) · [20 点漏电表](results/2026-12-15/run/v1200/leakage.csv)

| 目录 | 用法 |
|---|---|
| [inputs](inputs/) | ATLAS 独立输入。对照用 no-rings.in 和 four-rings.in，局部细化定压扫描用 leakage.in，带启动项的击穿追踪用 curvetrace.in |
| [figures](figures/) | 终端结构、1200 V 电场与电势、漏电曲线、网格和击穿判据 |
| [scripts](scripts/) | 运行 python scripts/check.py 核对导出文件和漏电表。加 --export 从归档重新导出，覆盖上述输入和图片 |
| [results](results/) | 按日期保存原实验目录。保留组间相对路径、重启结构、日志、后处理及失败记录 |

每个输入在独立空目录中运行，避免同名输出覆盖。也可以在 [原工作目录](results/2026-12-15/run/v1200/) 中使用 Windows PowerShell 执行 `./rerun.ps1 -Case local` 复跑定压组，或指定 `-Case s` 复跑曲线追踪组。脚本使用本机安装的 ATLAS。

在 300 K、0.85 eV 势垒假设下，局部细化组的 1200 V 阳极反向电流约 7.94 fA/μm。带启动项曲线仅用于击穿分析。电离积分与电流阈值给出的电压仍有差异，额定耐压待验证。
