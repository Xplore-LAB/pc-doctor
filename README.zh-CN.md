# PC Doctor · 电脑体检

电脑卡顿、磁盘快满，或者想给服务器做一次巡检时，用 PC Doctor 查看 CPU、内存、磁盘和进程。Claude Code 会从报告中提取关键读数、标出优先处理的发现，并给出下一步排查建议。

[English](README.md)

## 快速开始

在克隆仓库或解压 Skill 包后，把含有 SKILL.md 的目录放到 Claude Code 的用户技能目录，命名为 pc-doctor。也可以直接克隆：

~~~bash
git clone https://github.com/xplore-lab/pc-doctor.git ~/.claude/skills/pc-doctor
~~~

在 Claude Code 输入 **/pc-doctor** 开始轻量体检。Linux 上可用 **/pc-doctor --deep** 或 **/pc-doctor deep** 查看硬盘 SMART、温度、磁盘 I/O 和系统日志等信息。也可以直接说“电脑有点卡，帮我检查 CPU 和内存”。

## 按平台选择检查

从项目或 Skill 目录运行对应命令。macOS 和 Windows 的原生轻量检查使用系统自带工具。

| 系统与模式 | 适合检查 | 命令 |
|---|---|---|
| Linux 轻量 | CPU 负载、内存与交换空间、磁盘与 inode、高占用进程、连通性、监听端口数和 systemd 服务状态 | `bash scripts/light.sh` |
| Linux 深度 | CPU 与内存、磁盘 I/O、温度、SMART、启动日志、崩溃记录、端口与权限、待更新软件和硬件清单 | `bash scripts/deep.sh` |
| macOS 轻量 | CPU 负载、内存压力、交换空间、本地磁盘和 CPU 占用较高的进程 | `bash scripts/light-macos.sh` |
| Windows 轻量 | CPU 负载、内存、固定磁盘和内存占用较高的进程 | `powershell.exe -NoProfile -File .\scripts\light-windows.ps1` |

Linux 脚本可传入 `zh` 或 `en` 选择报告标题的语言，例如 `bash scripts/light.sh zh`。WSL2 中的 Linux 脚本检查 WSL 环境。要看 Windows 主机，请运行 PowerShell 脚本。

## 读报告

先看体检汇总，再按提示查看对应读数。Linux 会列出异常和已识别的不可用检查项。macOS 汇总本地磁盘，Windows 汇总内存和固定磁盘。

- **系统盘快满**。先找出报告标出的盘符或挂载点，再检查大文件和目录。
- **电脑间歇卡顿**。在卡顿发生时再采一次，结合两次报告判断异常是否持续。
- **SMART 报警**。优先备份重要数据，再核查磁盘健康和厂商建议。

[轻量报告样例](examples/sample-output-light.txt) · [深度报告样例](examples/sample-output-deep.txt) · [各平台阈值](references/thresholds.md)。样例使用合成数据。

## 运行环境与报告分享

Linux 的深度检查会用到 SMART、温度和 I/O 等工具。报告提示工具缺失时，按发行版查[安装说明](references/tools.md)。SMART 和 DMI 读取取决于设备支持和现有权限。Linux 轻量模式会发送 ICMP 探测，深度模式查询更新时可能访问软件仓库并刷新本地缓存。

体检将报告输出到终端。对外分享前，先检查主机名、用户名、网络地址、路径和硬件标识等信息。删除文件、终止进程和更新软件由你决定。

已验证 Linux 实际运行、macOS 模拟磁盘输出和 PowerShell 7 下的 Windows 模拟读数。macOS 和 Windows 的原生设备验证待完成。

[贡献指南](CONTRIBUTING.md) · [MIT 许可证](LICENSE)
