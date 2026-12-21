#!/usr/bin/env python3
"""Run the same five health check modules on Windows, macOS and Linux."""
import argparse
import ctypes
import html
import json
import os
import platform
import plistlib
import re
import shutil
import subprocess
import time
from collections import OrderedDict
from datetime import datetime
from pathlib import Path
from string import Template
from xml.parsers.expat import ExpatError


class Reading:
    def __init__(self, label, value, status="info"):
        self.label = label
        self.value = value
        self.status = status


MODULES = {
    "performance": (("性能体检", "Performance"), (
        "展开进程列表，看看卡顿时哪些应用占用内存最多。保存工作后，可退出暂时不用的应用，再复查。",
        "Look at the applications using the most memory during a slowdown. Save your work, close unused apps and recheck.")),
    "storage": (("磁盘空间", "Disk space"), (
        "先确认哪个盘空间紧张，再查看该盘的大文件。移动文件或腾出空间后复查剩余容量。",
        "Identify the volume running low, then review large files on it. Recheck free space after moving or removing files.")),
    "network": (("网络与服务", "Network and services"), (
        "如果某个网站或服务打不开，先检查当前连接，再核对报告里的路由和服务读数。",
        "If a site or service is unreachable, check the connection and then review the route and service readings.")),
    "hardware": (("硬件健康", "Hardware health"), (
        "磁盘健康出现警告时，先备份重要文件，再查看设备健康详情。",
        "If a disk reports a health warning, back up important files and review that device's health details.")),
    "system": (("系统状态", "System status"), (
        "如果电脑最近有重启或应用崩溃，可以结合问题发生的时间查看原系统日志。",
        "If the computer recently restarted or an app crashed, review the system logs around the time of the issue.")),
}
STATUSES = {
    "ok": ("读数正常", "Within range"),
    "info": ("供参考", "For reference"),
    "warn": ("需要关注", "Needs attention"),
    "critical": ("优先处理", "Priority finding"),
    "unavailable": ("未取得读数", "Unavailable"),
    "skipped": ("已跳过", "Skipped"),
}
PLATFORMS = {"Linux": "Linux", "Darwin": "macOS", "Windows": "Windows"}
GIB = 1024 ** 3
MIB = 1024 ** 2
MODULE_ORDER = ("performance", "storage", "network", "hardware", "system")
REPORT_TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "report-template.html"
WINDOWS_COMMANDS = ("Get-CimInstance", "Get-Process", "Get-NetRoute", "Get-PhysicalDisk", "Get-WinEvent")


def run(*args, keep_output_on_error=False):
    """Read a local command with a bounded wait and a predictable locale."""
    try:
        result = subprocess.run(
            args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=8, stdin=subprocess.DEVNULL,
            env={**os.environ, "LC_ALL": "C", "LANG": "C"},
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode == 0 or keep_output_on_error:
        return result.stdout
    return None


def decode(data):
    return data.decode("utf-8", errors="replace") if data is not None else None


def parse_json(data):
    if data is not None:
        try:
            return json.loads(data.decode("utf-8-sig"))
        except (UnicodeError, ValueError):
            pass
    return None


def parse_plist(data):
    if data is not None:
        try:
            return plistlib.loads(data)
        except (ValueError, plistlib.InvalidFileException, ExpatError):
            pass
    return None


def ps(code):
    # All snippets are fixed strings. Values from the user never enter PowerShell source.
    program = (
        "$ErrorActionPreference='Stop'; $ProgressPreference='SilentlyContinue'; "
        "[Console]::OutputEncoding=[System.Text.Encoding]::UTF8; "
        "ConvertTo-Json -InputObject @(& {" + code + "}) -Compress -Depth 4"
    )
    value = parse_json(run("powershell.exe", "-NoLogo", "-NoProfile", "-NonInteractive", "-Command", program))
    return value if isinstance(value, list) else None


def read(path):
    try:
        return Path(path).read_text(encoding="utf-8").strip()
    except (OSError, UnicodeError):
        return None


def integer(value):
    try:
        return int(value)
    except (ValueError, TypeError, OverflowError):
        return None


def capacity_status(pct, critical):
    return "critical" if pct >= critical else "warn" if pct >= 80 else "ok"


def windows_memory():
    """Return total and available KiB using the system API on older Windows too."""
    class MemoryStatus(ctypes.Structure):
        _fields_ = [
            ("length", ctypes.c_uint32), ("load", ctypes.c_uint32),
            ("total", ctypes.c_uint64), ("available", ctypes.c_uint64),
            ("page_total", ctypes.c_uint64), ("page_available", ctypes.c_uint64),
            ("virtual_total", ctypes.c_uint64), ("virtual_available", ctypes.c_uint64),
            ("extended_available", ctypes.c_uint64),
        ]

    try:
        get_memory = ctypes.WinDLL("kernel32").GlobalMemoryStatusEx
        get_memory.argtypes = [ctypes.POINTER(MemoryStatus)]
        get_memory.restype = ctypes.c_int
        value = MemoryStatus()
        value.length = ctypes.sizeof(value)
        if get_memory(ctypes.byref(value)):
            return value.total // 1024, value.available // 1024
    except (AttributeError, OSError):
        pass
    return None, None


def windows_uptime():
    try:
        get_ticks = ctypes.WinDLL("kernel32").GetTickCount64
        get_ticks.argtypes = []
        get_ticks.restype = ctypes.c_uint64
        return get_ticks() // 1000
    except (AttributeError, OSError):
        return None


def linux_smart_health(disk):
    command = ("smartctl", "-n", "standby", "-H")
    blob = run(*command, "--json", disk, keep_output_on_error=True)
    data = parse_json(blob)
    if isinstance(data, dict):
        passed = (data.get("smart_status") or {}).get("passed")
        return "passed" if passed is True else "failed" if passed is False else None
    if blob is None:
        return None
    # Older smartctl releases expose the same health result without JSON.
    plain = decode(run(*command, disk, keep_output_on_error=True)) or ""
    m = re.search(r"^SMART (?:overall-health self-assessment test result|Health Status):\s*([^\r\n]+)",
                  plain, re.M | re.I)
    if m:
        status = m[1].strip().upper()
        if status in {"PASSED", "OK"}:
            return "passed"
        if status.startswith(("FAIL", "BAD")):
            return "failed"
    return None


class Check:
    def __init__(self, system, lang, path=None):
        self.system = system
        self.lang = lang
        self.path = path
        self._windows_commands = None

    def has_windows(self, command):
        if self._windows_commands is None:
            commands = None
            if shutil.which("powershell.exe"):
                names = ",".join("'{}'".format(name) for name in WINDOWS_COMMANDS)
                commands = ps("Get-Command -Name @(" + names + ") -ErrorAction SilentlyContinue | "
                              "Select-Object -ExpandProperty Name -Unique")
            self._windows_commands = {name.lower() for name in (commands or []) if isinstance(name, str)}
        return command.lower() in self._windows_commands

    @property
    def platform_name(self):
        if self.system == "Linux" and "microsoft" in platform.release().lower():
            return "Linux · WSL"
        return PLATFORMS[self.system]

    def tr(self, zh, en):
        return zh if self.lang == "zh" else en

    def row(self, zh, en, value, status="info"):
        return Reading(self.tr(zh, en), str(value) if value is not None else "—",
                       status if value is not None else "unavailable")

    def skipped(self, zh, en, detail=None):
        why = detail or ("当前系统缺少所需工具", "The required system tool is missing")
        return self.row(zh, en, self.tr(*why), "skipped")

    def performance(self):
        rows = []
        cpu = os.cpu_count()
        if self.system == "Windows":
            if self.has_windows("Get-CimInstance"):
                processors = ps("Get-CimInstance Win32_Processor | Select-Object LoadPercentage")
                loads = [integer(p.get("LoadPercentage")) for p in (processors or [])]
                loads = [v for v in loads if v is not None and 0 <= v <= 100]
                load = f"{sum(loads) / len(loads):.0f}%" if loads else None
                rows.append(self.row("CPU 占用快照", "CPU utilization snapshot", load))
            else:
                rows.append(self.skipped("CPU 占用快照", "CPU utilization snapshot"))
        else:
            try:
                load = " / ".join(f"{value:.2f}" for value in os.getloadavg())
            except OSError:
                load = None
            rows.append(self.row("CPU 负载（1 / 5 / 15 分钟）", "CPU load (1 / 5 / 15 min)", load))
        rows.append(self.row("逻辑处理器数", "Logical processors", cpu))
        if self.system == "Darwin":
            if shutil.which("/usr/bin/memory_pressure"):
                out = decode(run("/usr/bin/memory_pressure", "-Q")) or ""
                m = re.search(r"System-wide memory free percentage:\s*(\d+)%", out)
                rows.append(self.row("系统内存空闲指标", "System memory free indicator",
                                     f"{m[1]}%" if m else None))
            else:
                rows.append(self.skipped("系统内存空闲指标", "System memory free indicator"))
            if shutil.which("/usr/sbin/sysctl"):
                installed = integer(decode(run("/usr/sbin/sysctl", "-n", "hw.memsize")))
                rows.append(self.row("物理内存容量", "Physical memory capacity",
                                     f"{installed / GIB:.1f} GiB" if installed else None))
        else:
            if self.system == "Windows":
                total, available = windows_memory()
                if not total and self.has_windows("Get-CimInstance"):
                    info = ps("Get-CimInstance Win32_OperatingSystem | Select-Object TotalVisibleMemorySize,FreePhysicalMemory")
                    values = info[0] if info else {}
                    total = integer(values.get("TotalVisibleMemorySize"))
                    available = integer(values.get("FreePhysicalMemory"))
            else:
                fields = dict(re.findall(r"^(MemTotal|MemAvailable):\s*(\d+)\s*kB", read("/proc/meminfo") or "", re.M))
                total, available = integer(fields.get("MemTotal")), integer(fields.get("MemAvailable"))
            if total and available is not None and 0 <= available <= total:
                pct = (total - available) * 100 / total
                rows.append(self.row("内存占用", "Memory used", f"{pct:.1f}%", capacity_status(pct, 95)))
                rows.append(self.row("可用内存", "Available memory", f"{available / MIB:.1f} GiB"))
            else:
                rows.append(self.row("内存占用", "Memory used", None))

        process_supported = (self.has_windows("Get-Process") if self.system == "Windows" else bool(shutil.which("ps")))
        if not process_supported:
            rows.append(self.skipped("进程内存排行", "Processes by memory"))
            return rows
        if self.system == "Windows":
            out = ps("Get-Process | Sort-Object WorkingSet64 -Descending | Select-Object -First 5 ProcessName,WorkingSet64")
            processes = [(p.get("ProcessName") or "", integer(p.get("WorkingSet64"))) for p in (out or [])]
        else:
            out = decode(run("ps", "-A", "-o", "rss=", "-o", "comm=")) or ""
            processes = []
            for line in out.splitlines():
                parts = line.strip().split(None, 1)
                if len(parts) == 2 and parts[0].isdigit():
                    processes.append((parts[1].rsplit("/", 1)[-1], int(parts[0]) * 1024))
        processes = sorted(
            ((name, size) for name, size in processes if name and size is not None and size > 0),
            key=lambda item: item[1], reverse=True,
        )[:5]
        if processes:
            rows.extend(self.row("进程内存排行", "Processes by memory", f"{name} · {size / MIB:.0f} MiB")
                        for name, size in processes)
        else:
            rows.append(self.row("进程内存排行", "Processes by memory", None))
        return rows

    def storage(self):
        if self.path:
            path = self.path
        elif self.system == "Windows":
            path = os.environ.get("SystemDrive", "C:") + chr(92)
        elif self.system == "Darwin" and Path("/System/Volumes/Data").is_dir():
            path = "/System/Volumes/Data"
        else:
            path = "/"
        label = self.tr("所选磁盘", "Selected volume") if self.path else self.tr("系统磁盘", "System volume")
        try:
            disk = shutil.disk_usage(path)
            resolved = Path(path).resolve()
            if self.system == "Windows":
                volume = resolved.anchor
            else:
                volume = next((str(item) for item in (resolved, *resolved.parents) if os.path.ismount(str(item))), "")
        except (OSError, RuntimeError):
            return [self.row("磁盘空间", "Disk space", None)]
        if volume:
            label = f"{label} · {volume}"
        available_capacity = disk.used + disk.free
        pct = 100 * disk.used / available_capacity if available_capacity > 0 else None
        rows = [
            Reading(self.tr("检查位置", "Volume scope"), label),
            self.row("磁盘占用", "Disk used", f"{pct:.1f}%" if pct is not None else None,
                     capacity_status(pct, 90) if pct is not None else "info"),
            self.row("可用空间", "Free space", f"{disk.free / GIB:.1f} GiB"),
            self.row("总容量", "Total capacity", f"{disk.total / GIB:.1f} GiB"),
        ]
        return rows

    def network(self):
        route_supported = True
        if self.system == "Windows":
            route_supported = self.has_windows("Get-NetRoute")
            routes = ps("Get-NetRoute | Where-Object { $_.DestinationPrefix -in @('0.0.0.0/0','::/0') } | "
                        "Select-Object -ExpandProperty DestinationPrefix -Unique") if route_supported else None
            route = bool(routes) if routes is not None else None
            labels = ("已停止的自动启动服务（供复核）", "Stopped services set to auto-start (review)")
            if self.has_windows("Get-CimInstance"):
                out = ps("Get-CimInstance Win32_Service -Filter \"StartMode = 'Auto'\" | "
                         "Where-Object { $_.State -eq 'Stopped' } | Select-Object -ExpandProperty Name")
                services = self.row(*labels, len(out) if out is not None else None)
            else:
                services = self.skipped(*labels)
        elif self.system == "Darwin":
            route_supported = bool(shutil.which("/usr/sbin/netstat"))
            out = decode(run("/usr/sbin/netstat", "-rn")) if route_supported else None
            route = any(line.split()[0] in {"default", "0.0.0.0/0", "::/0"}
                        for line in out.splitlines() if line.split()) if out is not None else None
            labels = ("当前 launchd 会话中上次退出非零的任务", "Jobs with nonzero last exit in current launchd session")
            if shutil.which("/bin/launchctl"):
                out = decode(run("/bin/launchctl", "list"))
                entries = [line.split(None, 2) for line in out.splitlines()[1:]] if out is not None else None
                services = self.row(*labels, sum(1 for fields in entries if len(fields) == 3 and
                                    integer(fields[1]) not in (None, 0)) if entries is not None else None)
            else:
                services = self.skipped(*labels)
        else:
            route_supported = bool(shutil.which("ip"))
            results = [decode(run("ip", family, "route", "show", "default"))
                       for family in ("-4", "-6")] if route_supported else [None, None]
            route = True if any(results) else False if all(r is not None for r in results) else None
            labels = ("失败的 systemd 服务与其他单元", "Failed systemd services and other units")
            if shutil.which("systemctl"):
                out = decode(run("systemctl", "--failed", "--plain", "--no-legend", "--no-pager"))
                count = sum(bool(line.strip()) for line in out.splitlines()) if out is not None else None
                services = self.row(*labels, count, "warn" if count else "ok")
            else:
                services = self.skipped(*labels)
        if not route_supported:
            return [self.skipped("本机默认网络路由", "Local default network route"), services]
        route_reading = self.row("本机默认网络路由", "Local default network route",
                                 None if route is None else self.tr("已找到", "Found") if route else self.tr("未找到", "Not found"),
                                 "ok" if route is True else "warn")
        return [route_reading, services]

    def hardware(self):
        if self.system == "Windows":
            if not self.has_windows("Get-PhysicalDisk"):
                return [self.skipped("磁盘健康", "Disk health")]
            disks = ps("Get-PhysicalDisk | Select-Object -First 4 @{n='Health';e={[string]$_.HealthStatus}},FriendlyName")
            return self.disk_health((d.get("FriendlyName"), d.get("Health")) for d in (disks or []))
        if self.system == "Darwin":
            if not shutil.which("/usr/sbin/diskutil"):
                return [self.skipped("磁盘健康", "Disk health")]
            value = parse_plist(run("/usr/sbin/diskutil", "list", "-plist", "physical"))
            disks = value.get("WholeDisks", []) if isinstance(value, dict) else []
            records = []
            for disk in disks[:4]:
                if not isinstance(disk, str) or not re.fullmatch(r"disk\d+", disk):
                    continue
                info = parse_plist(run("/usr/sbin/diskutil", "info", "-plist", disk))
                records.append((disk, info.get("SMARTStatus") if isinstance(info, dict) else None))
            return self.disk_health(records)
        if shutil.which("smartctl") and shutil.which("lsblk"):
            disks = decode(run("lsblk", "-dno", "NAME,TYPE")) or ""
            physical = re.findall(r"^([\w.+-]+)[ \t]+disk[ \t]*$", disks, re.M | re.A)
            records = [(name, linux_smart_health("/dev/" + name)) for name in physical[:4]]
            rows = self.disk_health(records)
        else:
            rows = [self.skipped("磁盘健康", "Disk health")]
        sensors = list(Path("/sys/class/hwmon").glob("hwmon*/temp*_input"))
        labels = ("传感器最高读数", "Highest available sensor reading")
        if not sensors:
            rows.append(self.skipped(*labels, detail=(
                "系统没有提供温度传感器读数", "The system did not expose any temperature sensors")))
            return rows
        temps = [integer(read(path)) for path in sensors]
        temps = [temp / 1000 for temp in temps if temp is not None and -40_000 <= temp <= 150_000]
        rows.append(self.row(*labels, f"{max(temps):.1f} °C" if temps else None))
        return rows

    def disk_health(self, records):
        rows = []
        for position, (name, health) in enumerate(records, 1):
            state = str(health or "").strip().lower()
            known = {
                "healthy": ("正常", "Healthy", "ok"), "verified": ("SMART 已验证", "SMART verified", "ok"),
                "passed": ("SMART 通过", "SMART passed", "ok"), "warning": ("设备报告警告", "Device warning", "warn"),
                "unhealthy": ("设备报告不健康", "Device reports unhealthy", "critical"),
                "failing": ("SMART 报告故障", "SMART reports failure", "critical"),
                "failed": ("SMART 未通过", "SMART failed", "critical"),
            }.get(state)
            label = f"{self.tr('磁盘健康', 'Disk health')} · {name or position}"
            rows.append(Reading(label, self.tr(*known[:2]) if known else "—",
                                known[2] if known else "unavailable"))
        return rows or [self.row("磁盘健康", "Disk health", None)]

    def system_status(self):
        if self.system == "Windows":
            info = None
            if self.has_windows("Get-CimInstance"):
                info = ps("Get-CimInstance Win32_OperatingSystem | Select-Object Caption")
            record = info[0] if info else {}
            version = record.get("Caption") or platform.version() or None
            uptime = windows_uptime()
            labels = ("过去 24 小时可见系统错误（最多 30 条）", "Visible system errors in last 24 hours (up to 30)")
            if self.has_windows("Get-WinEvent"):
                errors = ps("try { @(Get-WinEvent -FilterHashtable @{LogName='System';Level=1,2;"
                            "StartTime=(Get-Date).AddHours(-24)} -MaxEvents 30).Count } "
                            "catch { if ($_.FullyQualifiedErrorId -like 'NoMatchingEventsFound*') { 0 } else { throw } }")
                log = self.row(*labels, errors[0] if errors else None)
            else:
                log = self.skipped(*labels)
        elif self.system == "Darwin":
            version = platform.mac_ver()[0] or None
            boot = decode(run("/usr/sbin/sysctl", "-n", "kern.boottime")) if shutil.which("/usr/sbin/sysctl") else None
            m = re.search(r"\bsec\s*=\s*(\d+)", boot or "")
            uptime = int(time.time()) - int(m[1]) if m else None
            count = 0
            accessible = 0
            for directory in (Path("/Library/Logs/DiagnosticReports"),
                              Path.home() / "Library/Logs/DiagnosticReports"):
                try:
                    for entry in directory.iterdir():
                        if entry.suffix.lower() in {".ips", ".crash", ".panic"}:
                            try:
                                if entry.stat().st_mtime >= time.time() - 86400:
                                    count += 1
                            except OSError:
                                continue
                    accessible += 1
                except OSError:
                    continue
            log = self.row("过去 24 小时可读诊断报告文件", "Accessible diagnostic report files in last 24 hours",
                           count if accessible else None)
        else:
            version = next((line.split("=", 1)[1].strip('"')
                            for line in (read("/etc/os-release") or "").splitlines()
                            if line.startswith("PRETTY_NAME=")), None)
            elapsed = (read("/proc/uptime") or "").split()
            uptime = integer(elapsed[0].split(".")[0]) if elapsed else None
            labels = ("过去 24 小时可见系统日志错误（最多 30 条）",
                      "Visible system log errors in last 24 hours (up to 30)")
            if shutil.which("journalctl"):
                out = decode(run("journalctl", "--system", "--priority=err", "--since=24 hours ago",
                                 "--lines=30", "--no-pager", "--output=json"))
                log = self.row(*labels, sum(line.startswith("{") for line in out.splitlines())
                               if out is not None else None)
            else:
                log = self.skipped(*labels)
        duration = None
        if uptime is not None and uptime >= 0:
            days, remaining = divmod(uptime, 86400)
            hours, remaining = divmod(remaining, 3600)
            minutes = remaining // 60
            duration = self.tr(f"{days} 天 {hours} 小时 {minutes} 分钟", f"{days} d {hours} h {minutes} min")
        return [self.row("系统版本", "OS version", version), self.row("开机时长", "Uptime", duration), log]

    def collect(self, modules):
        checks = {
            "performance": self.performance, "storage": self.storage, "network": self.network,
            "hardware": self.hardware, "system": self.system_status,
        }
        return OrderedDict((module, checks[module]()) for module in modules)


def report_status(rows):
    states = {row.status for row in rows}
    for status in ("critical", "warn", "unavailable", "skipped", "ok"):
        if status in states:
            return status
    return "info"


def render_report(check, result, sample=False):
    t = check.tr
    esc = html.escape
    attention = ("critical", "warn")
    incomplete = ("unavailable", "skipped")
    title = t("电脑体检报告", "Computer health report")
    generated = None if sample else datetime.now().astimezone()
    timestamp = t("示例时间", "Example time") if sample else generated.strftime("%Y-%m-%d %H:%M %Z")
    report_id = "DEMO-0001" if sample else f"PC-{generated:%Y%m%d-%H%M%S}"
    findings = [(key, row) for key, rows in result.items() for row in rows if row.status in attention]
    findings.sort(key=lambda item: attention.index(item[1].status))
    unavailable = sum(row.status == "unavailable" for rows in result.values() for row in rows)
    skipped = sum(row.status == "skipped" for rows in result.values() for row in rows)
    has_graded_reading = any(row.status == "ok" for rows in result.values() for row in rows)
    first_open = findings[0][0] if findings else next(iter(result), None) if len(result) == 1 else None

    def tag(status, label=None):
        return f'<span class="tag {status}">{esc(label or t(*STATUSES[status]))}</span>'

    def reading(row, reference):
        meter = ""
        match = re.fullmatch(r"(\d{1,3}(?:\.\d{1,2})?)%", row.value)
        if match and 0 <= float(match[1]) <= 100:
            amount = match[1]
            meter = (f'<span class="meter {row.status}" aria-hidden="true" '
                     f'style="--amount:{amount}%"><span></span></span>')
        return (
            f'<div class="reading"><dt><span class="reading-index">{reference}</span>'
            f'<span class="reading-label">{esc(row.label)}</span></dt><dd><div class="value-line">'
            f'<span class="value">{esc(row.value)}</span>{tag(row.status)}</div>{meter}</dd></div>'
        )

    stats = []
    for number, label, note, extra_class in (
        (len(result), t("检查模块", "Check modules"), "", ""),
        (len(findings), t("需要关注", "Findings to review"), "",
         " stat-attention" if findings else ""),
        (skipped + unavailable, t("缺少读数", "Missing readings"),
         t(f"跳过 {skipped} · 未取得 {unavailable}",
           f"{skipped} skipped · {unavailable} unavailable"), ""),
    ):
        detail = f'<small>{esc(note)}</small>' if note else ""
        stats.append(
            f'<div class="stat{extra_class}"><strong>{number}</strong>'
            f'<span class="stat-label">{esc(label)}</span>{detail}</div>'
        )

    priorities = []
    for index, (key, row) in enumerate(findings[:3], 1):
        name = t(*MODULES[key][0])
        priorities.append(
            f'<li class="finding {row.status}"><a data-jump href="#{key}">'
            f'<span class="finding-head">{tag(row.status)} {esc(name)}'
            f'<span class="finding-index">{esc(t(f"发现 {index:02d}", f"Finding {index:02d}"))}</span></span>'
            f'<span class="finding-label">{esc(row.label)}</span>'
            f'<span class="finding-value">{esc(row.value)}</span>'
            f'<span class="finding-action">{t("查看详情 →", "See details →")}</span></a></li>'
        )
    if priorities:
        copy = t("先看下面的发现，点开对应模块查看读数和下一步建议。",
                 "Start with these findings. Open a module to see its readings and suggested next step.")
        if len(findings) > len(priorities):
            copy = t("这里优先显示前三项发现。用下方筛选查看全部需要关注的模块。",
                     "The first three findings are shown here. Use the filter below to see all modules to review.")
    elif has_graded_reading:
        copy = t("本次取得的可判定读数都在阈值范围内。展开模块查看检查范围和详细结果。",
                 "Readings with an available threshold stayed within range. Open a module to see what was checked.")
    else:
        copy = t("展开模块查看本次取得的读数，以及跳过或未取得的项目。",
                 "Open a module to see the readings taken and any checks that were skipped or unavailable.")

    nav = []
    sections = []
    for module_index, (key, rows) in enumerate(result.items(), 1):
        labels, steps = MODULES[key]
        status = report_status(rows)
        name = esc(t(*labels))
        nav.append(f'<a data-jump href="#{key}"><span class="nav-index">{module_index:02d}</span>{name}</a>')
        opened = " open" if key == first_open else ""
        summary_label = None
        if status == "unavailable" and any(row.status not in incomplete for row in rows):
            summary_label = t("部分读数不可用", "Some readings unavailable")
        if status == "skipped" and any(row.status != "skipped" for row in rows):
            summary_label = t("部分检查已跳过", "Some checks skipped")
        review = "yes" if any(row.status in attention for row in rows) else "no"
        gap = "yes" if any(row.status in incomplete for row in rows) else "no"
        details = "".join(reading(row, f"{module_index}.{row_index}") for row_index, row in enumerate(rows, 1))
        sections.append(
            f'<details class="module" id="{key}" data-review="{review}" data-incomplete="{gap}"{opened}>'
            f'<summary><span class="summary-main"><span class="module-index">{module_index:02d}</span><strong>{name}</strong>'
            f'{tag(status, summary_label)}</span></summary><div class="module-body">'
            f'<dl class="readings">{details}</dl>'
            f'<p class="step"><strong>{t("下一步", "Next step")}</strong> {esc(t(*steps))}</p></div></details>'
        )
    sample_banner = (f'<p class="note-sample">{t("演示报告 · 合成数据", "Demo report · Synthetic data")}</p>'
                     if sample else "")
    template = Template(REPORT_TEMPLATE.read_text(encoding="utf-8"))
    return template.substitute(
        lang=t("zh-CN", "en"), title=esc(title), platform=esc(check.platform_name), timestamp=esc(timestamp),
        report_id=esc(t("报告编号", "Report ID") + " " + report_id),
        sample_banner=sample_banner, overview_label=t("体检总览", "Summary"), stats="".join(stats),
        overview_heading=t("从这里开始", "Start here"), overview_copy=esc(copy),
        findings='<ul class="findings">' + "".join(priorities) + '</ul>' if priorities else "",
        module_heading=t("检查详情", "Check details"), filter_label=t("按结果筛选", "Filter by result"),
        all_label=t("全部", "All"), review_label=t("需关注", "Review"),
        incomplete_label=t("未完成", "Incomplete"), nav="".join(nav), sections="".join(sections),
        empty_label=t("当前筛选下没有模块。", "No modules match this filter."),
        print_label=t("打印 / 保存 PDF", "Print / Save PDF"),
        footer=t("读数反映本次体检时的状态。处理后可重新体检，比较前后的结果。",
                 "Readings reflect the time of this check. Run another check after changes to compare the results."),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--modules", nargs="+", choices=MODULE_ORDER, default=MODULE_ORDER,
                        help="check selected modules (default: all five)")
    parser.add_argument("--path", type=Path, help="check the volume containing this existing path")
    parser.add_argument("--lang", default="zh", choices=("zh", "en"))
    parser.add_argument("--html", type=Path, help="write a standalone HTML report to this new file")
    args = parser.parse_args()
    system = platform.system()
    if system not in PLATFORMS:
        parser.exit(2, "PC Doctor requires Windows, macOS or Linux.\n")
    if args.path is not None and "storage" not in args.modules:
        parser.error("--path requires the storage module")
    if args.html is not None:
        if not args.html.parent.is_dir():
            parser.error("--html parent directory must already exist")
        if args.html.exists():
            parser.error("choose a new filename for --html")
    check = Check(system, args.lang, args.path)
    result = check.collect(OrderedDict.fromkeys(args.modules))
    if args.html is not None:
        try:
            content = render_report(check, result)
            descriptor = os.open(args.html, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(descriptor, "w", encoding="utf-8") as report:
                report.write(content)
        except OSError as error:
            parser.exit(1, f"Could not save HTML report: {error}\n")
        print(str(args.html))
        return
    print(f"PC Doctor · {check.platform_name}")
    for module, rows in result.items():
        print(f"\n{check.tr(*MODULES[module][0])}")
        for row in rows:
            print(f"  [{check.tr(*STATUSES[row.status])}] {row.label}: {row.value}")
        print(f"  {check.tr(*MODULES[module][1])}")


if __name__ == "__main__":
    main()
