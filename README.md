# PC Doctor

[简体中文](README.zh-CN.md) · [Quick start](#quick-start) · [Download ZIP](https://github.com/Xplore-LAB/pc-doctor/releases/latest) · [Skills directory](https://skills.sh/xplore-lab/pc-doctor/pc-doctor)

**Computer running slowly, startup drive nearly full, or a service acting up? Find out what to check first.**

PC Doctor checks Windows, macOS, and Linux and turns system readings into an interactive HTML report. Run a full health check or focus on the issue you’re seeing. The report brings the readings that need attention to the top and gives you a next step for each finding.

## Report preview

![PC Doctor report with findings for disk space and memory use, plus expandable check details](examples/report-preview.png)

The preview shows a Chinese report with synthetic Windows data. Download the [sample HTML file](examples/sample-report.html) using GitHub’s download button, then open it in your browser to try the filters, expand details, or save a PDF. Reports can be generated in English or Chinese and opened offline.

## Quick start

### With a Skill-compatible assistant

If you already have Node.js, run the command below and select your assistant. You can also download the ZIP from the release page, then add the extracted `pc-doctor` folder through your assistant's Skill settings.

~~~bash
npx skills add Xplore-LAB/pc-doctor --skill pc-doctor
~~~

Use an assistant that can run commands on the computer you want to check. Try asking “My computer gets slow during video calls. Check what’s using the memory” or “Run a full health check and give me the report.” See the [Skill instructions](SKILL.md) for the full workflow.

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

The unified report has run on Linux. The macOS and Windows collectors have been exercised with simulated readings. Native testing on those two platforms is pending.

[Contributing](CONTRIBUTING.md) · [MIT license](LICENSE)
