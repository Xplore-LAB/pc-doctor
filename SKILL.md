---
name: pc-doctor
description: >-
  Check a Linux, macOS, or Windows computer and turn CPU, memory, disk,
  and process readings into a prioritized report with next steps.
  Use for computer health checks, slowdowns, low disk space,
  Linux server checks, 电脑体检、电脑卡顿、磁盘快满或服务器巡检.
metadata:
  language: en | zh
  platforms: linux | macos | windows
  modes:
    - light
    - deep
---

# PC Doctor / 电脑体检

Run a computer check, show the readings that matter for the user's symptom, and suggest what to inspect next.

检查电脑状态，按用户遇到的问题提取关键读数，并给出下一步排查建议。

## Choose and run a check / 选择并运行检查

Start with light mode unless the user requests Linux deep mode. In Claude Code, `/pc-doctor` starts a light check and `/pc-doctor --deep` or `/pc-doctor deep` selects Linux deep mode.

Run the script on the machine the user wants checked. If the shell is remote, sandboxed, or in WSL and the user means their desktop or Windows host, give them the command for that machine and offer to interpret its output. When a user requests a deep check on macOS or Windows, explain what the native light check covers and offer it.

Run from the Skill directory. Linux scripts also accept `zh` or `en` for report headings.

| Platform and mode / 平台与模式 | Command / 命令 | Coverage / 检查范围 |
|---|---|---|
| Linux light / 轻量 | `bash scripts/light.sh` | CPU load, memory and swap, disk space and inodes, top processes, connectivity, listening port count, and failed systemd units / CPU 负载、内存与交换空间、磁盘与 inode、高占用进程、连通性、监听端口数和失败服务 |
| Linux deep / 深度 | `bash scripts/deep.sh` | CPU and memory, disk space and I/O, temperatures, SMART, boot and crash records, ports and permissions, package updates, and hardware / CPU 和内存、磁盘容量与 I/O、温度、SMART、启动与崩溃记录、端口与权限、软件更新和硬件清单 |
| macOS light / 轻量 | `bash scripts/light-macos.sh` | CPU load, memory pressure and swap, local disks, and top CPU processes. The summary grades disk usage. / CPU 负载、内存压力与交换空间、本地磁盘和高 CPU 占用进程。汇总判定磁盘使用率。 |
| Windows light / 轻量 | `powershell.exe -NoProfile -File .\scripts\light-windows.ps1` | CPU load, memory, fixed disks, and top processes by memory. The summary grades memory and disk usage. / CPU 负载、内存、固定磁盘和高内存占用进程。汇总判定内存与磁盘使用率。 |

## Deliver the report / 给出体检结果

1. **Scope / 检查范围.** Name the platform and mode. State whether the check ran or you are interpreting output the user supplied.
2. **Findings / 关键发现.** Lead with the finding most relevant to the symptom, followed by other critical findings and warnings. Give the measured value and the affected resource when shown. Use the script's statuses or present the reading as context if it has no status threshold.
3. **Next step / 下一步.** Give one concrete action per finding. If the checks that ran found no threshold breaches, say so and mention unavailable checks that matter to the user's question.

Use the user's language. Interpret results as a snapshot. For an intermittent problem, recommend sampling during the symptom and comparing readings.

| Finding / 发现 | What to suggest / 排查建议 |
|---|---|
| High CPU or memory / CPU 或内存占用高 | Identify a process only if it appears in the report. Check its purpose and whether its usage remains high during the slowdown. / 引用报告中的进程，核对用途并观察卡顿时占用是否持续。 |
| Low space or few free inodes / 磁盘空间或 inode 紧张 | Point to the affected volume and its reading. Offer to locate large directories or directories with many small files. / 指出具体盘符或挂载点及读数，再定位大目录或小文件集中的目录。 |
| High temperature or a SMART alert / 温度或 SMART 报警 | Report the sensor or disk and its reading. For a SMART alert, prioritize backing up important files, then review the drive or vendor guidance. / 给出传感器或磁盘读数。遇到 SMART 报警时先备份重要文件，再核查设备或厂商建议。 |
| A failed service or an unexpected listening port / 服务失败或发现意外端口 | Check the service's role or the process that owns the port against the user's expected configuration. / 核对服务用途或端口所属进程是否符合预期配置。 |
| Ping failed / ping 探测失败 | Report the ICMP result. Ask which site or service the user is trying to reach if they want to investigate connectivity. / 说明 ICMP 探测结果，再按用户实际打不开的网站或服务排查。 |
| Updates available / 发现待更新软件 | Report the count and package names shown by the script. Suggest reviewing which updates matter for the user's machine. / 给出报告中的数量和包名，建议按机器用途核对更新。 |

## System access and sharing / 系统权限与分享

Use diagnostics to guide the user's decision. Get the user's approval before deleting files, stopping processes or services, starting disk self-tests or repairs, changing settings, or installing or updating packages.

Linux deep mode uses existing non-interactive `sudo` access where available for SMART and DMI readings. Linux light mode sends ICMP probes. Linux deep mode may contact package repositories and refresh local metadata when checking updates.

Scripts print reports to the terminal. Include identifiers such as hostnames, usernames, IP addresses, local paths, and serial numbers only when needed to explain the finding. Share a redacted report only when the user asks to share it.

## References / 参考

- [Thresholds and interpretation / 阈值和解读](references/thresholds.md)
- [Commands by platform / 平台命令](references/commands.md)
- [Missing tools and permissions / 缺失工具和权限](references/tools.md)
- Synthetic examples / 合成报告样例 · [Light / 轻量](examples/sample-output-light.txt) · [Deep / 深度](examples/sample-output-deep.txt)
