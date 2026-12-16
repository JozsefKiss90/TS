# Stage every lab's traces/ folder so git tracks the recordings.
#
# Why: hermes-sdk-lab/.gitignore ignores traces/, so the recordings that
# benchmark-v1 hashes (ADR 0003) lived only on the Windows workspace. A fresh
# checkout had none, and labs 12-16 failed with ENOENT. Once committed, git
# tracks them and the ignore rule no longer hides them.
#
# Run in PowerShell, from anywhere inside the repo, on the machine that has
# the original recordings:
#
#   powershell -ExecutionPolicy Bypass -File tools\track-lab-recordings.ps1
#
# It stages and stops. Review the list, then commit and push yourself.
# Line endings: git stores these files with LF. benchmarkHash reads CRLF as
# LF, so the hash should still match; check it after the pull.

$ErrorActionPreference = 'Stop'
Set-Location (git rev-parse --show-toplevel)
git status --short --branch | Select-Object -First 1

# The three recordings benchmark-v1 hashes. Stop if any is missing.
$required = @(
  'hermes-sdk-lab/07-tool-loop/traces/audit-atlas.jsonl',
  'hermes-sdk-lab/12-workflow-graph/traces/parked-audit.jsonl',
  'hermes-sdk-lab/11-evidence-in-the-loop/traces/audit-atlas-grounded.jsonl'
)
$missing = $required | Where-Object { -not (Test-Path $_) }
if ($missing) { throw "Missing: $($missing -join ', ')" }

# Stage every lab's traces/ folder. The labs' tests read the other recordings too.
Get-ChildItem hermes-sdk-lab -Directory |
  ForEach-Object { Join-Path $_.FullName 'traces' } |
  Where-Object { Test-Path $_ } |
  ForEach-Object { git add -f -- (Resolve-Path -Relative $_) }

git diff --cached --stat
Write-Host "`nReview the list above. Unstage anything unwanted with: git restore --staged <path>"
Write-Host 'If it is right:'
Write-Host '  git commit -m "Track the frozen benchmark and lab recordings"'
Write-Host '  git push'
