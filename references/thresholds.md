# Threshold Reference / 阈值参考

Use these thresholds to prioritize findings in the report. The tables start with Linux readings and end with the macOS and Windows thresholds.

按本页阈值决定先看哪些发现。前几张表适用于 Linux，文末列出 macOS 和 Windows 的阈值。

## Resource thresholds / 资源阈值

| Metric / 指标 | Warn / 警告 | Critical / 严重 | Interpretation / 解释 |
|---|---:|---:|---|
| CPU load (1-min average) / CPU 负载（1 分钟） | ≥ logical cores / 逻辑核心数 | ≥ 2× logical cores / 逻辑核心数的 2 倍 | Load includes runnable and uninterruptible tasks. Compare readings during the symptom with per-CPU utilization. / 负载包含可运行和不可中断任务。结合卡顿时的负载和每核利用率排查。 |
| Memory used / 内存使用率 | ≥ 80% | ≥ 95% | Review available memory and the processes using the most memory. / 结合可用内存和内存占用较高的进程来判断。 |
| Swap used / 交换空间使用率 | ≥ 50% | — | Compare the snapshot with swap activity during the slowdown. / 在卡顿发生时查看换入和换出活动。 |
| Disk used / 磁盘使用率 | ≥ 80% | ≥ 90% | Check the affected mount and available space. / 查看对应挂载点与剩余空间。 |
| Inode used / inode 使用率 | ≥ 70% | ≥ 90% | Inodes can run out while byte capacity remains. / 即使还有剩余容量，inode 也可能耗尽。 |
| Disk I/O utilization / 磁盘 I/O 利用率 | — | — | The deep report lists device samples at ≥ 80% as an observation. / 深度报告会提示利用率达到 80% 的设备采样。 |

## Thermal thresholds / 温度阈值

| Reading / 读数 | Warn / 警告 | Critical / 严重 | Scope / 范围 |
|---|---:|---:|---|
| `sensors` temperature / `sensors` 温度 | ≥ 70°C | ≥ 85°C | Use the sensor label to identify the component. / 按传感器标签确认对应的硬件。 |
| NVIDIA GPU temperature / NVIDIA 显卡温度 | ≥ 80°C | ≥ 90°C | Only when `nvidia-smi` is available. / 仅在可用 `nvidia-smi` 时检查。 |

## SMART / 硬盘健康

| Reading / 读数 | Severity / 级别 | Guidance / 建议 |
|---|---|---|
| SMART overall-health not passed / SMART 总体健康未通过 | Warning / 警告 | Back up important files and inspect the device/vendor guidance. / 先备份重要数据，再查看设备或厂商建议。 |
| Reallocated or pending sectors > 0 / 重映射或待处理扇区 > 0 | Critical / 严重 | Back up important data promptly, then review the drive health details. / 尽快备份重要数据，再核查磁盘健康详情。 |

SMART coverage depends on the device, permissions, and controller. Mark missing readings as unavailable.

SMART 读取取决于设备、权限和控制器。缺失的读数标为不可用。

## Other findings / 其他发现

- **Failed systemd units / 失败的 systemd 单元.** The light check flags them for review. Check the unit's role and its latest error against the symptom. / 轻量检查会给出复核提示。结合当前症状核对单元用途和最近一次报错。
- **Ports and permissions / 端口与权限.** Review the process that owns a port and whether its configuration matches the intended use. / 核对端口所属进程及权限配置是否符合机器用途。
- **ICMP / 网络探测.** Failed ping probes produce a warning. If connectivity is the concern, check the specific site or service the user needs. / ping 探测失败会报为警告。排查连通性时，检查用户实际使用的网站或服务。

## macOS and Windows / macOS 与 Windows

| Platform and reading / 平台和读数 | Warn / 警告 | Critical / 严重 |
|---|---:|---:|
| macOS disk usage / 磁盘使用率 | ≥ 80% | ≥ 90% |
| Windows fixed disk usage / 固定磁盘使用率 | ≥ 80% | ≥ 90% |
| Windows memory usage / 内存使用率 | ≥ 80% | ≥ 95% |

The native checks display CPU readings and macOS memory pressure for context. / 原生检查会显示 CPU 读数和 macOS 内存压力，供排查时参考。
