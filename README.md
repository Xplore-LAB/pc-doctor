# PC Doctor

When your computer slows down, storage runs low, or a Linux server needs a checkup, PC Doctor shows you CPU, memory, disk, and process readings. In Claude Code, it turns those readings into a short report with the findings to review first and a next step for each.

[简体中文](README.zh-CN.md)

## Quick start

Clone the repository or extract the Skill package. Place the folder containing SKILL.md in your Claude Code user skills directory as pc-doctor. To clone directly into that directory, run:

~~~bash
git clone https://github.com/xplore-lab/pc-doctor.git ~/.claude/skills/pc-doctor
~~~

Enter **/pc-doctor** in Claude Code to start a light check. On Linux, use **/pc-doctor --deep** or **/pc-doctor deep** for disk SMART readings, temperatures, I/O, system logs, and more. You can also ask “My computer feels slow. Can you check CPU and memory?”

## Choose a check

Run the command from the project or Skill directory. The native macOS and Windows checks use built-in system tools.

| Platform and mode | What it checks | Command |
|---|---|---|
| Linux light | CPU load, memory and swap, disk space and inodes, top processes, connectivity, listening port count, and failed systemd units | `bash scripts/light.sh` |
| Linux deep | CPU and memory, disk I/O, temperatures, SMART, boot logs, crash records, ports and permissions, available updates, and hardware inventory | `bash scripts/deep.sh` |
| macOS light | CPU load, memory pressure, swap, local disks, and top processes by CPU use | `bash scripts/light-macos.sh` |
| Windows light | CPU load, memory, fixed disks, and top processes by memory use | `powershell.exe -NoProfile -File .\scripts\light-windows.ps1` |

Pass `zh` or `en` to select the headings in a Linux report, for example `bash scripts/light.sh en`. Running the Linux scripts in WSL2 checks the WSL environment. Use the PowerShell script to check the Windows host.

## Read the report

Start with the summary and look at the readings behind each finding. Linux lists findings and checks it identified as unavailable. The macOS summary covers local disk usage. The Windows summary covers memory and fixed disks.

- **Storage is low.** Find the volume or drive named in the report, then review large files and folders on it.
- **Slowdowns come and go.** Capture a second report during a slowdown and compare the readings.
- **A drive reports a SMART warning.** Back up important files first, then review the drive health information and vendor guidance.

[Light report example](examples/sample-output-light.txt) · [Deep report example](examples/sample-output-deep.txt) · [Threshold reference](references/thresholds.md). The examples use synthetic data.

## Tools and report sharing

Linux deep checks use tools for SMART, temperatures, and disk I/O. If the report lists a missing tool, see the [installation guide](references/tools.md) for your distribution. SMART and DMI readings depend on device support and available permissions. Linux light mode sends ICMP probes. Deep mode may contact package repositories and refresh local metadata when it checks for updates.

The scripts print reports to the terminal. Before sharing, review details such as hostnames, usernames, network addresses, paths, and hardware identifiers. You decide whether to remove files, stop processes, or update software.

Compatibility checks cover Linux runs, simulated macOS disk output, and simulated Windows readings in PowerShell 7. Native macOS and Windows checks still need on-device verification.

[Contributing](CONTRIBUTING.md) · [MIT license](LICENSE)
