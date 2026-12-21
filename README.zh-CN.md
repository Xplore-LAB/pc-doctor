# PC Doctor · 电脑体检

**给 AI 助手用的电脑体检 Skill（Windows / macOS / Linux）。** 电脑很卡、C 盘爆满、内存或 CPU 占用异常、某项服务出错，不知道先查哪里？PC Doctor 做一次只读体检，把需要关注的读数排在前面，每条发现都给出具体的下一步排查建议，并生成一份可离线打开的交互式 HTML 报告。

[English](README.md) · [快速开始](#快速开始) · [下载 ZIP](https://github.com/Xplore-LAB/pc-doctor/releases/latest) · [Skills 目录](https://skills.sh/xplore-lab/pc-doctor/pc-doctor)

![支持平台：Windows、macOS、Linux](https://img.shields.io/badge/platforms-Windows%20%7C%20macOS%20%7C%20Linux-2f6feb)
![Python 3.6+](https://img.shields.io/badge/python-3.6%2B-3776ab?logo=python&logoColor=white)
![MIT 许可证](https://img.shields.io/badge/license-MIT-2ea44f)

## 体检报告预览

![PC Doctor 电脑体检报告，展示磁盘和内存问题、优先级和可展开的检查详情](examples/report-preview.png)

上图是使用合成数据的 Windows 演示报告。在 GitHub 文件页下载 [HTML 样例](examples/sample-report.html)，用浏览器打开即可体验筛选、展开详情和保存 PDF。报告支持中英文，下载后可离线打开。

## 它能帮你回答什么问题？

- **电脑为什么这么卡？** 看 CPU、内存占用或压力，以及内存占用最高的进程。 · 电脑卡顿、电脑很卡、内存占用高
- **C 盘快满了怎么办？** 先看系统盘的容量和可用空间，再决定清理什么。 · C 盘满了、C 盘爆满、C 盘清理前的检查、磁盘空间不足
- **磁盘还健康吗？** 检查物理磁盘健康；Linux 还会读取可用的温度传感器。 · 磁盘健康检查
- **是网络还是某个服务出问题了？** 查看本机默认路由、服务或后台任务状态。
- **最近系统出过什么错？** 看系统版本、开机时长，以及近期系统错误或诊断记录。 · 系统报错排查
- **要巡检 Linux 服务器？** 用同一套体检，另有终端深度模式检查磁盘 I/O 和待更新软件。 · 服务器巡检

## 为什么用 PC Doctor

- **从症状出发。** 可以五个模块全查，也可以只查和问题相关的——电脑变慢、系统盘快满、网络或服务异常、磁盘健康、近期系统错误。
- **只读、本地运行。** 只读取系统状态并把报告保存在本机，不删文件、不结束进程、不改设置、不上传数据。后续若要改动系统，会先征求你的确认。
- **不只是丢给你一堆数据。** 每条发现都有实测读数、状态和一条具体的下一步建议。报告是单个 HTML 文件，可筛选、展开详情，也可以打印成 PDF。
- **几乎不用装环境。** 终端入口是一个 Python 3.6+ 脚本，只用标准库；没有 Python 时，Linux、macOS 和 Windows 都有原生文本体检脚本。报告支持中英文。
- **和你的 AI 助手配合。** 装成 Skill 后直接用大白话提问：「电脑为什么这么卡？」「C 盘满了，先帮我看看哪里占空间。」适用于 Claude Code、Codex、Cursor 等支持 Skill 的助手。

## 快速开始

### 用支持 Skill 的助手

如果电脑已有 Node.js，运行下面的命令并选择你使用的助手。也可以从[发布页](https://github.com/Xplore-LAB/pc-doctor/releases/latest)下载 ZIP，解压后在助手的 Skill 设置里添加 `pc-doctor` 文件夹。

~~~bash
npx skills add Xplore-LAB/pc-doctor --skill pc-doctor
~~~

用能在目标电脑上执行命令的助手，装好后直接描述问题：

- 「给这台电脑做一次全面体检，把报告发给我。」
- 「电脑很卡，帮我看看哪个程序占内存最多。」
- 「C 盘快满了，应该先检查什么？」
- 「看看磁盘健康和最近的开机报错。」

完整流程见 [Skill 使用说明](SKILL.md)。

### 用终端运行

在项目或 Skill 文件夹中，用电脑已有的 Python 3.6 或以上版本运行这条命令。

~~~bash
python3 scripts/pc_doctor.py --html pc-doctor-report.html
~~~

在 Windows 上，根据已安装的 Python，把 `python3` 换成 `py -3` 或 `python`。程序会自动识别系统，再用浏览器打开生成的 `pc-doctor-report.html`。要加英文报告可带 `--lang en`。检查 Windows 主机就在 Windows 中运行，检查 WSL2 环境就在 WSL2 中运行。

## 选择检查项目

| 模块 | Windows、macOS 和 Linux 上的检查内容 |
|---|---|
| `performance` · 性能体检 | CPU、内存占用或压力、内存占用排名 |
| `storage` · 磁盘空间 | 系统盘的容量和可用空间。用 `--path` 可以检查其他盘。 |
| `network` · 网络与服务 | 本机默认路由、服务或后台任务状态 |
| `hardware` · 硬件健康 | 系统能读取的物理磁盘健康状态，Linux 同时读取可用的温度传感器 |
| `system` · 系统状态 | 系统版本、开机时长、近期系统错误或诊断记录 |

只想查指定项目时，用 `--modules` 选择。例如同时排查卡顿和磁盘空间：

~~~bash
python3 scripts/pc_doctor.py --modules performance storage --html pc-doctor-focused.html
~~~

## 运行环境与报告分享

体检在本机运行，报告也保存在本机。处理问题后可以换一个文件名重新体检，比较前后读数。分享前可检查报告中的应用名或磁盘名称。

系统缺少相应工具时，程序会跳过对应检查。没有 Python 3.6 或以上版本时，可以运行原生简版体检，让助手整理文本读数。Linux 另有终端深度体检，可查看磁盘 I/O 和系统读数。[平台命令](references/commands.md) · [可选工具](references/tools.md)

## 常见问题

### 它是清理软件吗？会帮我删文件吗？

不是。PC Doctor 是体检工具，只帮你判断下一步该查什么——例如哪个盘快满了、哪些进程最占内存、磁盘有没有报警。清理建议仅供参考，它不会自动删除文件或改动系统设置。可以在清理前后各跑一次，对比读数。

### 会联网或上传我的数据吗？

不会上传报告。检查在本机完成，HTML 只写到你指定的路径。少数可选的 Linux 检查（例如连通性探测、查询可更新的软件）会用到网络，详见 [Skill 使用说明](SKILL.md)。

### 读不到某项怎么办？

缺少对应工具或权限时，报告会标为「跳过」或「未取得」，而不是编造读数。精简的 Linux 服务器，以及没有装厂商工具的 macOS、Windows 电脑上，都可能出现这种情况。

### 测试到什么程度？

统一报告已在 Linux 和 Windows 11 上实际运行通过；macOS 采集器使用模拟读数验证过，原生 macOS 真机测试仍待完成。

## 参与贡献

欢迎提交贡献、问题和新的检查想法，见 [贡献指南](CONTRIBUTING.md)。如果 PC Doctor 帮你发现了什么，点个 star，或转给那个电脑正出问题的朋友，就是很大的支持。

[MIT 许可证](LICENSE)
