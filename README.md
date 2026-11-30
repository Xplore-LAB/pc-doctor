# PC Doctor

PC Doctor runs the same five types of computer health checks on Windows, macOS, and Linux. Open the HTML report in your browser to see what needs attention, expand each finding, and read the suggested next step.

[简体中文](README.zh-CN.md)

## Quick start

Clone the repository or extract the Skill ZIP. To add it to an assistant, keep the Skill files together in a folder named pc-doctor. To run it directly, use Python 3.6+ and open the resulting HTML file in your browser:

~~~bash
python3 scripts/pc_doctor.py --html pc-doctor-report.html --lang en
~~~

On Windows, use `py -3` in place of `python3`. Use the Python already available on the computer. Start in the project or Skill directory. The command detects the operating system automatically. Run it on the computer you want to check. In WSL2, the report describes WSL2. Run from Windows to check the Windows host.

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

## Read the report

Start with the findings at the top. Select a finding to open the relevant readings and next step. Switch between all modules, findings to review, and incomplete checks. You can also print the full report or save it as a PDF. [Open the interactive demo](examples/sample-report.html). The demo uses synthetic data.

Record a second report after taking action to see whether the readings changed. Use a new filename for each check.

## Tools and report sharing

The unified report uses local diagnostics. Linux SMART details depend on device support, permissions, and optional tools. Report details may include app names or drive labels. Review them before sharing.

PC Doctor skips checks whose tools are missing. If Python 3.6+ is unavailable, use the native text check and ask the AI to summarize it. See [native commands](references/commands.md#native-text-check--原生简版) and [optional tools](references/tools.md).

Linux runs and simulated macOS/Windows collectors cover the unified report flow. Native macOS and Windows validation is pending.

[Contributing](CONTRIBUTING.md) · [MIT license](LICENSE)
