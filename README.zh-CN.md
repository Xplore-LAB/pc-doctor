# PC Doctor · 电脑体检

[English](README.md) · [快速开始](#快速开始) · [下载 ZIP](https://github.com/Xplore-LAB/pc-doctor/releases/latest) · [Skills 目录](https://skills.sh/xplore-lab/pc-doctor/pc-doctor)

**电脑卡顿、系统盘快满，或者某项服务异常，不知道先查哪里？**

PC Doctor 可以在 Windows、macOS 和 Linux 上做一次完整体检，也可以只检查你遇到的问题。体检结果整理成一份可点击的 HTML 报告。电脑哪里需要关注、当时的读数是多少、接下来该怎么查，打开报告就能看到。

## 体检报告预览

![PC Doctor 电脑体检报告，展示磁盘和内存问题、优先级和可展开的检查详情](examples/report-preview.png)

上图是使用合成数据的 Windows 演示报告。在 GitHub 文件页下载 [HTML 样例](examples/sample-report.html)，用浏览器打开即可体验筛选、展开详情和保存 PDF。报告支持中英文，下载后可离线打开。

## 快速开始

### 用支持 Skill 的助手

如果电脑已有 Node.js，运行下面的命令并选择你使用的助手。也可以从发布页下载 ZIP，解压后在助手的 Skill 设置里添加 `pc-doctor` 文件夹。

~~~bash
npx skills add Xplore-LAB/pc-doctor --skill pc-doctor
~~~

用能在目标电脑上执行命令的助手，可以直接说「视频会议时电脑很卡，帮我看看哪些程序占内存」或「给这台电脑做一次全面体检，把报告发给我」。[Skill 使用说明](SKILL.md)

### 用终端运行

在项目或 Skill 文件夹中，用电脑已有的 Python 3.6 或以上版本运行这条命令。

~~~bash
python3 scripts/pc_doctor.py --html pc-doctor-report.html
~~~

在 Windows 上，根据已安装的 Python，把 `python3` 换成 `py -3` 或 `python`。程序会自动识别系统，再用浏览器打开生成的 `pc-doctor-report.html`。检查 Windows 主机就在 Windows 中运行，检查 WSL2 环境就在 WSL2 中运行。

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

系统缺少相应工具时，程序会跳过对应检查。没有 Python 3.6 或以上版本时，可以运行系统原生简版体检，让助手整理文本读数。Linux 另有终端深度体检，可查看磁盘 I/O 和系统读数。[平台命令](references/commands.md) · [可选工具](references/tools.md)

统一报告已在 Linux 上运行验证，macOS 和 Windows 已完成采集模拟验证，真机验证待完成。

[贡献指南](CONTRIBUTING.md) · [MIT 许可证](LICENSE)
