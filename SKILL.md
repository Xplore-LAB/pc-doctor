---
name: pc-doctor
description: >-
  Run a read-only computer health check on Windows, macOS, or Linux.
  Inspect CPU, memory, disk space, disk health, processes, network and
  services, and recent system errors, then turn the readings into an
  interactive offline HTML report with findings and next steps.
  Use for a full PC checkup, a slow or laggy computer, high CPU or memory
  use, low disk space, a full or red C: drive, disk-health checks, network
  or service problems, startup or system errors, Linux server inspection,
  or deciding what to review before cleanup.
  适用于电脑体检、电脑卡顿、电脑很卡、内存占用高、C 盘满了或爆满、
  C 盘清理前的检查、磁盘清理或释放空间前的排查、磁盘健康检查、
  近期系统报错、服务器巡检。
  Checks only: do not delete files or change settings without the user's approval.
license: MIT
metadata:
  language: "en | zh"
  platforms: "linux | macos | windows"
  modes: "all | custom | light | deep"
---

# PC Doctor / 电脑体检

Run a computer check, show the readings that matter for the user's symptom, and suggest what to inspect next.

检查电脑状态，按用户遇到的问题提取关键读数，并给出下一步排查建议。

Common requests / 常见需求:

- "Why is my computer slow?" / 「电脑很卡，帮我看看内存和 CPU 被谁占了」
- "My C: drive is almost full." / 「C 盘快满了，先帮我查查哪里占空间」
- "Run a full health check." / 「给电脑做一次全面体检」
- "Is my disk healthy? Any recent system errors?" / 「检查磁盘健康和近期系统报错」
- "Check this Linux server." / 「给这台 Linux 服务器做次巡检」

## Choose and run a check / 选择并运行检查

Run the check on the computer the user names. The unified command detects Windows, macOS or Linux automatically. If the available shell belongs to a different machine, a sandbox or WSL and the user means the host, provide a command for the target machine or offer to interpret its report.

Check the Python version available on the target computer. Reuse Python 3.6 or newer for HTML. Use `python3` on macOS/Linux, or `py -3` or `python` on Windows. Save the HTML in a writable user or task directory using a fresh filename. A full check selects all five modules and runs each supported check. The report marks missing tools as skipped and failed readings as unavailable.

~~~bash
python3 scripts/pc_doctor.py --html pc-doctor-report.html --lang zh
python3 scripts/pc_doctor.py --modules performance storage --html pc-doctor-focused.html --lang zh
~~~

| Module / 模块 | Use when / 适用场景 |
|---|---|
| `performance` / 性能体检 | Slowdowns, memory pressure, or high resource use / 电脑卡顿、内存压力或进程占用高 |
| `storage` / 磁盘空间 | Low disk space / 磁盘快满 |
| `network` / 网络与服务 | Local routes and service status / 本机路由和服务状态 |
| `hardware` / 硬件健康 | Physical disk health and available sensor readings / 物理磁盘健康与传感器读数 |
| `system` / 系统状态 | OS version, uptime, and recent system evidence / 系统版本、开机时长和近期系统记录 |

Run only the selected modules for a focused request. Use `--path` with `storage` for a specific drive or mount. For a cleanup request, run the performance or storage module first and suggest what to review. Ask before carrying out a change.

If Python 3.6+ is unavailable, use the native light check and present a short summary in the conversation. Run `bash scripts/light.sh` on Linux, `bash scripts/light-macos.sh` on macOS, or `powershell.exe -NoProfile -File .\scripts\light-windows.ps1` on Windows. State which checks ran and focus the summary on the user's request. The Linux `scripts/deep.sh` is also available for terminal readings such as I/O and package updates. See [commands and platform coverage](references/commands.md).

## Deliver the report / 给出体检结果

If the check generates HTML, link it in the conversation. The report opens locally in a browser. The summary highlights findings first. Users can open details from a finding, filter the results, or print the full report.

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

The unified modules use local commands and save the HTML to the requested path. Include identifiers such as hostnames, usernames, IP addresses, local paths, and serial numbers only when needed to explain the finding. Share a redacted report only when the user asks to share it.

## References / 参考

- [Thresholds and interpretation / 阈值和解读](references/thresholds.md)
- [Commands by platform / 平台命令](references/commands.md)
- [Missing tools and permissions / 缺失工具和权限](references/tools.md)
- [Interactive HTML demo / 可交互 HTML 演示](examples/sample-report.html)
- Synthetic terminal examples / 合成终端样例 · [Light / 轻量](examples/sample-output-light.txt) · [Deep / 深度](examples/sample-output-deep.txt)
