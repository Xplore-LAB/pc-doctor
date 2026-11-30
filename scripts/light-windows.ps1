# Native Windows PowerShell health snapshot. No administrator access needed.
$ErrorActionPreference = 'Stop'
$warnings = @()
$criticals = @()
$unavailable = @()
$checksEvaluated = 0

# The snapshot also works in older PowerShell environments that expose WMI.
function Get-LocalHealthInfo {
    param([string]$ClassName, [string]$Filter)
    $query = @{}
    if ($Filter) { $query.Filter = $Filter }
    if (Get-Command Get-CimInstance -ErrorAction SilentlyContinue) {
        Get-CimInstance -ClassName $ClassName @query
    } else {
        Get-WmiObject -Class $ClassName @query
    }
}

Write-Output '=== PC Doctor / Windows ==='
try {
    $os = Get-LocalHealthInfo -ClassName Win32_OperatingSystem
    Write-Output ('OS: {0} ({1})' -f $os.Caption, $os.Version)
    if ($null -ne $os.TotalVisibleMemorySize -and $os.TotalVisibleMemorySize -gt 0 -and $null -ne $os.FreePhysicalMemory) {
        $used = 100 * (1 - $os.FreePhysicalMemory / $os.TotalVisibleMemorySize)
        $checksEvaluated++
        Write-Output ('Memory used: {0:N1}%' -f $used)
        if ($used -ge 95) {
            Write-Output '[CRIT] High memory usage'
            $criticals += ('Memory usage {0:N1}% (>=95%)' -f $used)
        } elseif ($used -ge 80) {
            Write-Output '[WARN] High memory usage'
            $warnings += ('Memory usage {0:N1}% (>=80%)' -f $used)
        } else { Write-Output '[OK] Memory usage below warning threshold' }
    } else {
        Write-Output 'Memory usage unavailable.'
        $unavailable += 'Memory usage'
    }
} catch {
    Write-Output 'Operating system or memory information unavailable.'
    $unavailable += 'Operating system or memory information'
}

Write-Output '=== CPU ==='
try {
    $processors = @(Get-LocalHealthInfo -ClassName Win32_Processor)
    if ($processors.Count -eq 0) {
        Write-Output 'CPU information unavailable.'
        $unavailable += 'CPU information'
    } else {
        foreach ($processor in $processors) {
            $load = if ($null -eq $processor.LoadPercentage) { 'unavailable' } else { "$($processor.LoadPercentage)%" }
            Write-Output ('{0} | logical processors: {1} | load: {2}' -f
                $processor.Name, $processor.NumberOfLogicalProcessors, $load)
        }
    }
} catch {
    Write-Output 'CPU information unavailable.'
    $unavailable += 'CPU information'
}

Write-Output '=== Fixed disks ==='
try {
    $disks = @(Get-LocalHealthInfo -ClassName Win32_LogicalDisk -Filter 'DriveType = 3')
    if ($disks.Count -eq 0) {
        Write-Output 'No fixed disks found or disk information unavailable.'
        $unavailable += 'Fixed-disk information'
    } else {
        foreach ($disk in $disks) {
            if ($disk.Size -gt 0 -and $null -ne $disk.FreeSpace) {
                $used = 100 * (1 - $disk.FreeSpace / $disk.Size)
                $checksEvaluated++
                Write-Output ('{0} | used: {1:N1}% | free: {2:N1} GiB' -f $disk.DeviceID, $used, ($disk.FreeSpace / 1GB))
                if ($used -ge 90) {
                    Write-Output ('[CRIT] {0} is nearly full' -f $disk.DeviceID)
                    $criticals += ('{0} disk usage {1:N1}% (>=90%)' -f $disk.DeviceID, $used)
                } elseif ($used -ge 80) {
                    Write-Output ('[WARN] {0} is getting full' -f $disk.DeviceID)
                    $warnings += ('{0} disk usage {1:N1}% (>=80%)' -f $disk.DeviceID, $used)
                } else { Write-Output ('[OK] {0} disk usage below warning threshold' -f $disk.DeviceID) }
            } else {
                Write-Output ('{0} | capacity unavailable' -f $disk.DeviceID)
                $unavailable += ('{0} disk capacity' -f $disk.DeviceID)
            }
        }
    }
} catch {
    Write-Output 'Disk information unavailable.'
    $unavailable += 'Fixed-disk information'
}

Write-Output '=== Processes / working set ==='
try {
    $processes = @(Get-Process -ErrorAction Stop | Sort-Object WorkingSet64 -Descending | Select-Object -First 5)
    if ($processes.Count -eq 0) {
        Write-Output 'Process information unavailable.'
        $unavailable += 'Process information'
    } else {
        $processes | ForEach-Object {
            Write-Output ('{0} | PID {1} | {2:N1} MiB' -f $_.ProcessName, $_.Id, ($_.WorkingSet64 / 1MB))
        }
    }
} catch {
    Write-Output 'Process information unavailable.'
    $unavailable += 'Process information'
}

Write-Output '=== Summary ==='
if ($criticals.Count -gt 0) {
    Write-Output ('[CRIT] Overall: CRITICAL ({0} critical, {1} warning(s))' -f $criticals.Count, $warnings.Count)
    $criticals | ForEach-Object { Write-Output ('  - {0}' -f $_) }
} elseif ($warnings.Count -gt 0) {
    Write-Output ('[WARN] Overall: NEEDS ATTENTION ({0} warning(s))' -f $warnings.Count)
    $warnings | ForEach-Object { Write-Output ('  - {0}' -f $_) }
} elseif ($checksEvaluated -gt 0) {
    Write-Output '[OK] No memory/disk threshold breaches detected in available readings.'
} else {
    Write-Output '[WARN] Status could not be classified from available readings.'
}
if ($unavailable.Count -gt 0) {
    Write-Output ('Unavailable checks: {0}' -f ($unavailable -join ', '))
}
Write-Output 'CPU load is reported without a health threshold; this is a point-in-time snapshot.'
