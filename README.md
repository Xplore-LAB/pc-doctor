# PC Doctor · 电脑体检

**AI computer health check skill for Windows, macOS, and Linux.** PC slowing to a crawl, the C: drive almost full, memory or CPU unusually high, or a service acting up? Find out what to check first — PC Doctor runs a read-only check, puts the readings that need attention at the top, and gives you a concrete next step for every finding in an interactive, offline HTML report.

[简体中文](README.zh-CN.md) · [Quick start](#quick-start) · [Download ZIP](https://github.com/Xplore-LAB/pc-doctor/releases/latest) · [Skills directory](https://skills.sh/xplore-lab/pc-doctor/pc-doctor)

![Platforms: Windows, macOS, Linux](https://img.shields.io/badge/platforms-Windows%20%7C%20macOS%20%7C%20Linux-2f6feb)
![Python 3.6+](https://img.shields.io/badge/python-3.6%2B-3776ab?logo=python&logoColor=white)
![License: MIT](https://img.shields.io/badge/license-MIT-2ea44f)

## 体检报告预览 / Report preview

![PC Doctor report with findings for disk space and memory use, plus expandable check details](examples/report-preview.png)

The preview shows a Chinese report with synthetic Windows data. Download the [sample HTML file](examples/sample-report.html) using GitHub’s download button, then open it in your browser to try the filters, expand details, or save a PDF. Reports can be generated in English or Chinese and opened offline.

## What can it help you answer?

- **Why is my computer so slow?** See CPU and memory pressure, and the processes using the most memory. · 电脑很卡、电脑卡顿、内存占用高
- **Is the C: drive almost full?** See system volume capacity and free space before you decide what to clean up. · C 盘满了、C 盘爆满、磁盘空间不足、清理前的检查
- **Is my disk healthy?** Check physical drive health and, on Linux, available thermal sensor readings. · 磁盘健康检查
- **Is a network or system service acting up?** Review the local default route and service or background-job status.
- **What changed recently?** See OS version, uptime, and recent system errors or diagnostic records. · 近期系统报错
- **Need a Linux server inspection?** Run the same check-up on a server, plus a deeper terminal mode for disk I/O and package updates. · 服务器巡检

## Why PC Doctor

- **Starts from your symptom.** Run all five modules, or only the ones that match the question — a slow PC, a full system drive, a network or service problem, disk health, or recent system errors.
- **Read-only and local.** It reads system state and writes the report on your computer. It does not delete files, stop processes, change settings, or upload your data. It asks before any follow-up action that would change the system.
- **An answer, not just a data dump.** Each finding shows the measured value, a status, and one concrete next step. The report is a single offline HTML file you can filter, expand, or print to PDF.
- **Almost nothing to install.** The terminal entry point is one Python 3.6+ script that uses only the standard library. Native text collectors are included for Linux, macOS, and Windows when Python is unavailable. Reports work in English and Chinese.
- **Works with your AI assistant.** Install it as a Skill and ask in plain language: “Why is my computer so slow?” / “C 盘满了，先帮我看看哪里占空间。” PC Doctor works with Claude Code, Codex, Cursor, and other Skill-compatible assistants.

## Quick start

### With a Skill-compatible assistant

If you already have Node.js, run the command below and select your assistant. You can also download the ZIP from the release page, then add the extracted `pc-doctor` folder through your assistant's Skill settings.

~~~bash
npx skills add Xplore-LAB/pc-doctor --skill pc-doctor
~~~

Use an assistant that can run commands on the computer you want to check. Then just describe the problem:

- “Run a full health check and give me the report.”
- “My computer is slow — check what’s using the memory.”
- “My C: drive is almost full. What should I check first?”
- “Check my disk health and any recent system errors.”

See the [Skill instructions](SKILL.md) for the full workflow.

### From a terminal

Run this command from the project or Skill folder with Python 3.6+.

~~~bash
python3 scripts/pc_doctor.py --html pc-doctor-report.html --lang en
~~~

On Windows, use `py -3` or `python` in place of `python3`, depending on what is installed. PC Doctor detects the operating system automatically. Open `pc-doctor-report.html` in your browser. Run from Windows to check the Windows host and from WSL2 to check the WSL2 environment.

## Choose what to check

| Module | What the report shows on Windows, macOS, and Linux |
|---|---|
| `performance` | CPU, memory or memory pressure, and the processes using the most memory |
| `storage` | System volume capacity and free space. Use `--path` to check another volume. |
| `network` | Local default route and service or background job status |
| `hardware` | Physical drive health where available. Linux also reads available thermal sensors. |
| `system` | OS version, uptime, and recent system errors or diagnostic records |

For a focused check, pass `--modules` followed by the modules you want. For example, address slowdowns and low storage together:

~~~bash
python3 scripts/pc_doctor.py --modules performance storage --html pc-doctor-focused.html --lang en
~~~

## Tools and report sharing

The unified check runs locally and saves the report on the computer. Use a fresh filename to compare readings after taking action. Review app names or drive labels before sharing a copy.

PC Doctor skips checks whose tools are missing. If Python 3.6+ is unavailable, use the native text check and ask the assistant to summarize it. Linux also offers a deeper terminal check for disk I/O and system readings. [Platform commands](references/commands.md) · [Optional tools](references/tools.md)

## Frequently asked questions

### Is PC Doctor a disk cleaner?

No. It is a check-up that helps you decide what to inspect next — for example, which volume is nearly full, which processes use the most memory, or whether a disk reports a warning. Cleanup suggestions are advice only; PC Doctor never deletes files or changes settings on its own. Run it before and after cleanup to compare the readings.

### Does it upload my data or require internet?

It does not upload your report. Checks run on your computer and the HTML is written to the path you choose. A few optional Linux checks, such as connectivity probes or checking for available package updates, use the network; see the [Skill instructions](SKILL.md) for details.

### What if a reading is missing?

Missing tools or permissions are shown as skipped or unavailable rather than guessed. This matters on minimal Linux servers and on macOS or Windows machines without vendor-specific tools installed.

### How well is it tested?

The unified report has run on Linux and on Windows 11. The macOS collector has been exercised with simulated readings; native macOS testing is still pending.

## Contributing

Contributions, bug reports, and new check ideas are welcome — see [Contributing](CONTRIBUTING.md). If PC Doctor helped you find something useful, a star or a share with someone whose computer is acting up goes a long way.

[MIT license](LICENSE)
