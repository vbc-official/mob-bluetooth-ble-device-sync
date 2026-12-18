<#
.SYNOPSIS
PowerShell runner for standalone skill repository mob-bluetooth-ble-device-sync.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/mob-bluetooth-ble-device-sync'
)

$ErrorActionPreference = 'Stop'
$SkillId = '096'
$SkillSlug = 'mob-bluetooth-ble-device-sync'
$RepoUrl = 'https://github.com/vbc-official/mob-bluetooth-ble-device-sync.git'

$RequiredInputs = @(
    @{ Field = 'GATT Profile Spec'; Detail = 'Service UUIDs, characteristic UUIDs, read/write/notify properties, and packet framing.' },
    @{ Field = 'Connection Lifecycle'; Detail = 'Foreground-only vs background state restoration, auto-reconnect, and bonding.' },
    @{ Field = 'Throughput & Payload'; Detail = 'Data volume per sync, MTU requirements, and ACK/checksum protocol.' },
    @{ Field = 'Platform Matrix'; Detail = 'Minimum iOS/Android versions and target hardware firmware quirks.' }
)
$Checklist = @(
    'OS-version-aware BLE permission configuration for iOS and Android.',
    'Sequential GATT command queue with explicit connection state machine.',
    'MTU-aware packet chunking, reassembly, and timeout/retry logic.',
    'Hardware integration test log covering pairing, disconnect recovery, and full sync.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Bluetooth Low Energy (BLE) Scanning, GATT Pairing, and Packet Sync'
            Category = 'Mobile, Desktop & Extensions'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
