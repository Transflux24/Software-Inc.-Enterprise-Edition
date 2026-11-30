#Requires -Version 7.0
[CmdletBinding()]
param(
    [switch]$Probe,
    [switch]$Office,
    [string]$BlenderPath = 'D:\Mod Tools\Blender\4.2.23\blender-4.2.23-windows-x64\blender.exe',
    [string]$CecilPath = 'D:\Mod Tools\ILSpy\11.0.0.9375\ILSpy_windows_11.0.0.9375-x64\Mono.Cecil.dll'
)

$ErrorActionPreference = 'Stop'
if ($Probe -and $Office) { throw 'Choose either the founder slider probe or the office probe.' }
$workspace = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../../../..')).ProviderPath
$pilot = Join-Path $workspace 'Resources/Research/character-beard-pilot'
$scriptRoot = $PSScriptRoot
. (Join-Path $scriptRoot '../Shared Test Game.ps1')

function Start-BeardProbe($Session, [string]$Phase) {
    $log = Join-Path $Session.Run "$Phase.log"
    $arguments = @('-batchmode', '-force-d3d11', '-logFile', $log, '-ee-beard-probe', $Session.Run)
    if ($Office) { $arguments += @('-ee-beard-office', $Phase) }
    $exitCode = Start-SharedTestProcess $Session $arguments 100000
    $markers = @(Get-Content -LiteralPath $log | Where-Object { $_ -like 'EE BEARD PILOT *' })
    $markers | Write-Host
    $passed = if ($Office) { $markers -contains "EE BEARD PILOT OFFICE $($Phase.ToUpperInvariant()) PASS" }
              else { $markers -like 'EE BEARD PILOT PASS *' }
    if ($exitCode -ne 0 -or !$passed) {
        throw "Beard $Phase probe failed (exit $exitCode). Log: $log"
    }
}

$label = if ($Office) { 'office' } elseif ($Probe) { 'founder' } else { 'interactive' }
Invoke-SharedTestGame $workspace $pilot $label {
    param($session)
    $build = Join-Path $session.Run 'build'
    & (Join-Path $scriptRoot 'Build-Founder-Beard.ps1') -BuildPath $build -BlenderPath $BlenderPath -CecilPath $CecilPath
    Copy-SharedTestInput $session (Join-Path $build 'EnterpriseEdition.FounderBeardPilot.dll') 'Software Inc_Data/Managed/EnterpriseEdition.FounderBeardPilot.dll'
    foreach ($asset in Get-ChildItem -LiteralPath (Join-Path $build 'BeardPilot') -File) {
        Copy-SharedTestInput $session $asset.FullName ('Software Inc_Data/BeardPilot/' + $asset.Name)
    }
    Set-SharedTestAssembly $session (Join-Path $build 'Assembly-CSharp.dll')

    if (!$Probe -and !$Office) {
        $log = Join-Path $session.Run 'interactive.log'
        $exitCode = Start-SharedTestProcess $session @('-logFile', $log)
        if ($exitCode -ne 0) { throw "The game exited with code $exitCode. Log: $log" }
        return
    }
    if ($Office) {
        Start-BeardProbe $session 'save'
        Start-BeardProbe $session 'reload'
    } else {
        Start-BeardProbe $session 'founder'
    }
    $fittingSource = Join-Path $workspace 'Resources/Research/character-beard-review/Close-Cropped Beard.blend'
    & $BlenderPath --background $fittingSource --python-exit-code 1 --python (Join-Path $scriptRoot 'Check-BeardFit.py') -- $session.Run $label
    if ($LASTEXITCODE -ne 0) { throw "Live beard clearance check failed. Results: $($session.Run)" }
}
