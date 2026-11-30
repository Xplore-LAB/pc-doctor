# Missing tools / 缺失工具

Use the package list for your distribution when the report identifies a missing tool.

报告提示工具缺失时，按发行版查看对应软件包。

## Debian / Ubuntu
```bash
sudo apt update
sudo apt install -y procps iproute2 systemd lm-sensors smartmontools \
  sysstat dmidecode pciutils usbutils util-linux
```

Choose the NVIDIA driver package for your distribution to enable GPU readings.

## RHEL / Fedora / CentOS
```bash
sudo dnf install -y \
  procps-ng lm_sensors smartmontools sysstat dmidecode \
  pciutils usbutils util-linux iproute nvidia-settings
```

## Arch / Manjaro
```bash
sudo pacman -S lm_sensors smartmontools sysstat dmidecode \
  pciutils usbutils util-linux iproute2 nvidia-utils
```

## macOS / Windows

Both native light checks use tools included with the operating system. Find the command for your machine in [the Skill instructions](../SKILL.md).

macOS 与 Windows 原生轻量检查使用系统自带工具。运行命令见 [Skill 说明](../SKILL.md)。

## WSL2

Run the Linux checks to inspect the WSL environment. For Windows host readings, run the native PowerShell script. WSL storage, temperature, and service data depend on device passthrough and the distribution's systemd configuration.

Linux 脚本检查 WSL 环境。Windows 主机读数由原生 PowerShell 脚本采集。WSL 内的存储、温度和服务信息取决于设备透传及发行版的 systemd 配置。

## Linux hardware readings / Linux 硬件读数

For SMART and DMI readings, the deep check uses available device access and existing non-interactive `sudo` permissions. If a device reading is unavailable, review the access message and the device's documentation.

深度检查使用现有设备访问权限及非交互式 `sudo` 权限读取 SMART 和 DMI。遇到读数不可用时，查看权限提示和设备说明。
