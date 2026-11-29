#Requires -Version 7.0
[CmdletBinding()]
param(
    [switch]$Probe,
    [switch]$Office,
    [string]$BlenderPath = 'D:\Mod Tools\Blender\4.2.23\blender-4.2.23-windows-x64\blender.exe'
)

$ErrorActionPreference = 'Stop'
$workspace = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../../../..')).Path
$pilot = Join-Path $workspace 'Resources/Research/character-beard-pilot'
$root = (Resolve-Path -LiteralPath (Join-Path $pilot '.game')).Path
$exe = Join-Path $root 'Software Inc.exe'
if (Get-Process -Name 'Software Inc' -ErrorAction SilentlyContinue | Where-Object Path -EQ $exe) {
    throw 'The beard test copy is already open.'
}
if ($Probe -and $Office) { throw 'Choose either the founder slider probe or the office probe.' }
if (-not ($Probe -or $Office)) {
    Start-Process -FilePath $exe -WorkingDirectory $root
    return
}

$run = Join-Path $pilot ('runs/' + [DateTime]::UtcNow.ToString('yyyyMMdd-HHmmss') + '-' + [Guid]::NewGuid().ToString('N').Substring(0, 6))
$null = New-Item -ItemType Directory -Path $run -Force
Write-Host "Beard probe output: $run"
function Start-BeardProbe([string]$Phase) {
    $log = Join-Path $run "$Phase.log"
    $start = [System.Diagnostics.ProcessStartInfo]::new($exe)
    $start.WorkingDirectory = $root
    $start.UseShellExecute = $false
    $start.CreateNoWindow = $true
    $arguments = @('-batchmode', '-force-d3d11', '-logFile', $log, '-ee-beard-probe', $run)
    if ($Office) { $arguments += @('-ee-beard-office', $Phase) }
    foreach ($argument in $arguments) { $start.ArgumentList.Add($argument) }
    $process = [System.Diagnostics.Process]::Start($start)
    try {
        if (!$process.WaitForExit(100000)) { throw "Beard $Phase probe timed out. Log: $log" }
        $markers = @(Get-Content -LiteralPath $log | Where-Object { $_ -like 'EE BEARD PILOT *' })
        $markers | Write-Host
        $passed = if ($Office) { $markers -contains "EE BEARD PILOT OFFICE $($Phase.ToUpperInvariant()) PASS" }
                  else { $markers -like 'EE BEARD PILOT PASS *' }
        if ($process.ExitCode -ne 0 -or -not $passed) {
            throw "Beard $Phase probe failed (exit $($process.ExitCode)). Log: $log"
        }
    } finally {
        if (!$process.HasExited) {
            $process.Kill()
            $process.WaitForExit()
        }
        $process.Dispose()
    }
}

$fittingSource = Join-Path $workspace 'Resources/Research/character-beard-review/Close-Cropped Beard.blend'
if ($Office) {
    Start-BeardProbe 'save'
    Start-BeardProbe 'reload'
} else {
    Start-BeardProbe 'founder'
}
& $BlenderPath --background $fittingSource --python-exit-code 1 --python (Join-Path $PSScriptRoot 'Check-BeardFit.py') -- $run $(if ($Office) { 'office' } else { 'founder' })
if ($LASTEXITCODE -ne 0) { throw "Live beard clearance check failed. Results: $run" }
