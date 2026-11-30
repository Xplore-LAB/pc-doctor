# Command Reference / 命令参考

Linux health-check sections use one or more shell tools. This file explains what they do. Native macOS and Windows light checks are documented separately below.

Linux 体检脚本每一节会用到一个或多个 shell 工具。本文件解释它们的作用；macOS 与 Windows 原生轻量检查另列于下方。

## System info / 系统信息

| Command | Purpose |
|---|---|
| `uname -r`, `uname -m` | Kernel and architecture |
| `/etc/os-release` | Linux distribution name and version |
| `uptime -p` | Pretty uptime ("3 days, 4 hours") |
| `who -b` | Last boot time |
| `hostname` | Machine name in the report |

## CPU / CPU

| Command | Purpose |
|---|---|
| `lscpu` | CPU model, cores, threads, cache |
| `nproc` | Number of logical CPUs |
| `cat /proc/loadavg` | 1/5/15-min load average + running/total procs |
| `mpstat -P ALL 1 1` | Per-CPU utilization snapshot |

## Memory / 内存

| Command | Purpose |
|---|---|
| `free -h` | Total/used/free RAM and swap, human-readable |
| `cat /sys/kernel/mm/hugepages/*/nr_hugepages` | Hugepage configuration |

## Disk / 磁盘

| Command | Purpose |
|---|---|
| `df -h` | Filesystem usage |
| `df -i` | Inode usage |
| `lsblk` | Block device tree (incl. rotation, model) |
| `iostat -dx 2 2` | Per-device I/O statistics (2 × 2s sample) |
| `vmstat 1 2` | System-wide I/O, CPU, memory snapshot |
| `smartctl -H -A -i /dev/sdX` | SMART health, attributes, device info |

## Processes / 进程

| Command | Purpose |
|---|---|
| `ps -eo pid,user,pcpu,pmem,comm --sort=-pcpu` | Top processes by CPU |
| `ps -eo pid,user,pcpu,pmem,comm --sort=-pmem` | Top processes by MEM |

## Network / 网络

| Command | Purpose |
|---|---|
| `ip -brief addr show` | IP addresses (brief) |
| `ip route show default` | Default gateway |
| `ping -c 2 -W 2 1.1.1.1` | Internet reachability (Cloudflare DNS) |
| `ss -tln` | TCP ports in LISTEN |
| `ss -tlnp` | Same, with process names |
| `ss -tnp state established` | Established TCP connections |

## Services & logs / 服务与日志

| Command | Purpose |
|---|---|
| `systemctl --failed` | Failed systemd units |
| `systemd-analyze` | Boot time breakdown |
| `systemd-analyze blame` | Slowest-starting services |
| `journalctl -p 3 -b` | Error+ priority messages since boot |
| `dmesg` | Kernel ring buffer (OOM, segfaults, panics) |
| `find /var/crash -maxdepth 1 -name '*.crash'` | Crash dump files |

## Security / 安全

| Command | Purpose |
|---|---|
| `find /etc -xdev -type f -perm -o=w` | World-writable files in /etc |
| `find /usr -xdev -type f -perm -4000` | SUID binaries |
| `ss -tlnp` | Listening ports with owning process |

## Updates / 更新

| Command | Purpose |
|---|---|
| `apt list --upgradable` | Debian/Ubuntu pending updates |
| `dnf check-update`, `yum check-update` | Fedora/RHEL pending updates, with possible repository access and metadata refresh |

## Hardware / 硬件

| Command | Purpose |
|---|---|
| `lspci` | PCI devices (network, GPU, etc.) |
| `lsusb` | USB devices |
| `dmidecode -t system` | System info (manufacturer, serial, BIOS) |
| `dmidecode -t memory` | RAM slots & speeds |

## Thermal / 温度

| Command | Purpose |
|---|---|
| `sensors` | CPU/motherboard temps (lm-sensors) |
| `nvidia-smi --query-gpu=...` | NVIDIA GPU temp, util, power |

## Native macOS light check / macOS 原生轻量检查

| Command | Purpose |
|---|---|
| `sw_vers`, `sysctl`, `uptime` | OS, CPU count, memory size, load/uptime |
| `memory_pressure -Q`, `sysctl vm.swapusage` | Memory pressure and swap snapshot |
| `df -Pk` | Disk capacity and usage |
| `ps -A -r` | Top CPU processes |

The summary flags disk usage. Use CPU and memory pressure readings to guide troubleshooting.

汇总标出磁盘使用率异常。排查卡顿时可结合 CPU 负载和内存压力读数。

## Native Windows light check / Windows 原生轻量检查

| Command | Purpose |
|---|---|
| `Get-CimInstance Win32_OperatingSystem` | Windows version and memory usage |
| `Get-CimInstance Win32_Processor` | CPU model, core count, load reading |
| `Get-CimInstance Win32_LogicalDisk` | Fixed-disk capacity and usage |
| `Get-Process` | Top processes by working set |

The summary flags memory and fixed disk usage. Run the check from a standard Windows PowerShell session.

汇总标出内存和固定磁盘使用率异常。在普通 Windows PowerShell 会话中运行即可。
