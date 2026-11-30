#!/bin/bash
# Native macOS health snapshot. Reports thresholds for disk usage only.
set -u
export LC_ALL=C
if [[ "$(uname -s)" != Darwin ]]; then
  echo "This script requires macOS." >&2
  exit 2
fi

printf '=== PC Doctor / macOS ===\n'
sw_vers
printf '\n=== CPU / Load ===\n'
printf 'Logical CPUs: %s\n' "$(sysctl -n hw.logicalcpu 2>/dev/null || printf 'unavailable')"
uptime
printf '\n=== Memory / Swap ===\n'
printf 'Installed bytes: %s\n' "$(sysctl -n hw.memsize 2>/dev/null || printf 'unavailable')"
if ! memory_pressure -Q 2>/dev/null; then
  printf 'Memory pressure unavailable.\n'
fi
sysctl vm.swapusage 2>/dev/null || printf 'Swap information unavailable.\n'

printf '\n=== Disk ===\n'
disk_available=0
if disks=$(df -Pk); then
  disk_available=1
  printf '%s\n' "$disks"
  disk_findings=$(printf '%s\n' "$disks" | awk '
    NR == 1 { fields_before_mount = ($0 ~ /[[:space:]]%iused[[:space:]]/) ? 8 : 5 }
    NR > 1 && $1 ~ /^\/dev\// && $5 ~ /^[0-9]+%$/ && NF > fields_before_mount {
      checked++
      pct = $5 + 0
      mount = $0
      # Use the header to detect optional inode columns and preserve spaces in the mount path.
      for (i = 1; i <= fields_before_mount; i++) sub(/^[^[:space:]]+[[:space:]]+/, "", mount)
      if (pct >= 90) { printf "CRIT: %s at %d%%\n", mount, pct; critical++ }
      else if (pct >= 80) { printf "WARN: %s at %d%%\n", mount, pct; warning++ }
    }
    END {
      printf "Disk summary: %d mount(s) checked; %d critical, %d warning(s).\n", checked, critical, warning
      if (checked == 0) print "Disk usage readings unavailable."
    }')
  printf '%s\n' "$disk_findings"
else
  printf 'Disk information unavailable.\n'
fi

printf '\n=== Processes / CPU ===\n'
ps -A -r -o pid,pcpu,pmem,comm | head -n 6

printf '\n=== Summary ===\n'
if (( disk_available )); then
  case "$disk_findings" in
    *CRIT:*) printf '❌ Disk threshold exceeded. Review the affected mount(s) above.\n' ;;
    *WARN:*) printf '⚠️ Disk usage needs review.\n' ;;
    *"0 mount(s) checked"*) printf '⚠️ Disk usage could not be classified from available output.\n' ;;
    *) printf '✅ No disk usage threshold breaches detected.\n' ;;
  esac
else
  printf '⚠️ Disk status unavailable.\n'
fi
printf 'CPU and memory readings are shown for context; this script does not assign them health thresholds.\n'
