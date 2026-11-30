# PC Doctor · 电脑体检

PC Doctor 在 Windows、macOS 和 Linux 上提供五种电脑体检。报告可在浏览器打开，点开即可查看关键读数、需要关注的项目和下一步建议。

[English](README.md)

## 快速开始

克隆仓库或解压 Skill 包。安装到助手时，将 Skill 文件一起放在名为 pc-doctor 的目录中。也可以用 Python 3.6 或以上版本直接运行，再用浏览器打开报告：

~~~bash
python3 scripts/pc_doctor.py --html pc-doctor-report.html
~~~

在 Windows 上把 `python3` 换成 `py -3`。优先使用电脑已有的 Python。从项目或 Skill 目录运行，程序会自动识别系统。要检查哪台电脑，就在哪台电脑上运行。WSL2 的结果反映 WSL2 环境，检查 Windows 主机请从 Windows 运行。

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

## 阅读报告

从顶部优先事项开始，点卡片就能跳到相关读数和建议。可筛选「需关注」或「未完成」，也可打印整份报告或存为 PDF。[打开交互报告样例](examples/sample-report.html)。样例使用合成数据。

处理后换一个文件名重新体检，方便比较前后读数。

## 运行环境与报告分享

统一报告使用本机诊断工具。Linux 的 SMART 读数取决于设备支持、权限和可选工具。报告可能包含应用或磁盘名称，分享前可先检查。

缺少工具的检查会自动跳过。没有 Python 3.6 或以上版本时，可运行原生简版体检，让 AI 把文本读数整理成简短结论。[原生简版命令](references/commands.md#native-text-check--原生简版) · [可选工具](references/tools.md)

统一报告已覆盖 Linux 实机运行和 macOS、Windows 模拟采集。macOS、Windows 真机验证待完成。

[贡献指南](CONTRIBUTING.md) · [MIT 许可证](LICENSE)
