#Requires -Version 7.0
[CmdletBinding()]
param(
    [string]$GamePath = 'E:\SteamLibrary\steamapps\common\Software Inc',
    [string]$CecilPath = 'D:\Mod Tools\ILSpy\11.0.0.9375\ILSpy_windows_11.0.0.9375-x64\Mono.Cecil.dll',
    [ValidateSet(1980, 1990, 2000, 2010)]
    [int]$Year = 2000,
    [string]$DataModPath,
    [string[]]$ExpectedSoftwareType,
    [switch]$Lifecycle,
    [switch]$Office,
    [switch]$Editor2D,
    [switch]$AudioTool,
    [switch]$VideoEditor,
    [string]$ReplayVideoSave,
    [switch]$Backup,
    [switch]$Accounting,
    [switch]$Database,
    [switch]$Inventory,
    [switch]$Contacts,
    [switch]$Reporting,
    [switch]$Logistics,
    [switch]$VersionControl,
    [switch]$BuildAutomation,
    [switch]$SoftwareTesting,
    [switch]$FrameworkSdk
)

$ErrorActionPreference = 'Stop'
if (@($Lifecycle, $Office, $Editor2D, $AudioTool, $VideoEditor, $Backup, $Accounting, $Database, $Inventory, $Contacts, $Reporting, $Logistics, $VersionControl, $BuildAutomation, $SoftwareTesting, $FrameworkSdk).Where({ $_ }).Count -gt 1) { throw 'Choose one software lifecycle scenario per run.' }
if ($ReplayVideoSave) {
    if (!$VideoEditor -or $Year -lt 2000) { throw 'Replay requires -VideoEditor and the original 2000 or 2010 start year.' }
    $ReplayVideoSave = (Resolve-Path -LiteralPath $ReplayVideoSave).Path
    if (!(Test-Path -LiteralPath $ReplayVideoSave -PathType Leaf)) { throw 'Provide the original Video Editor pilot save file.' }
}
$use2DEditor = $Editor2D -or $AudioTool -or $VideoEditor
$use3DEditor = $Editor2D -or $VideoEditor
$useAudioTool = $AudioTool -or $VideoEditor
$useDatabaseMarket = $Database -or $Inventory -or $Contacts -or $Reporting -or $Logistics -or $VersionControl -or $BuildAutomation -or $SoftwareTesting -or $FrameworkSdk -or $Backup -or $use2DEditor
if (!$DataModPath) {
    if ($Accounting -or $useDatabaseMarket) {
        $DataModPath = Join-Path $PSScriptRoot '../../Software/Enterprise Edition Software'
        $ExpectedSoftwareType = if ($VideoEditor) { @('Video Editor') }
            elseif ($Backup) { @('Backup Software') }
            elseif ($use2DEditor) { @('Programming Language', 'IDE') }
            elseif ($FrameworkSdk) { @('Framework SDK', 'Programming Language', 'IDE') }
            elseif ($SoftwareTesting) { @('Software Testing', 'Build Automation', 'Version Control Software', 'IDE', 'Programming Language') }
            elseif ($BuildAutomation) { @('Build Automation', 'Version Control Software', 'IDE', 'Programming Language') }
            elseif ($VersionControl) { @('Version Control Software', 'IDE', 'Programming Language') }
            elseif ($Logistics) { @('Logistics Software', 'Inventory Software', 'Database Software') }
            elseif ($Reporting) { @('Business Reporting Software', 'Inventory Software', 'Database Software') }
            elseif ($Contacts) { @('Contact Management Software', 'Database Software') }
            elseif ($Inventory) { @('Inventory Software', 'Database Software') }
            elseif ($Database) { @('Accounting Software', 'Database Software') }
            else { @('Accounting Software') }
    } else {
        $DataModPath = Join-Path $PSScriptRoot 'Fixture'
        $ExpectedSoftwareType = @('EE Software Pilot Fixture')
    }
} elseif (!$ExpectedSoftwareType -or ($ExpectedSoftwareType -match '^\s*$|[\r\n]')) {
    throw 'Supply at least one nonblank -ExpectedSoftwareType when testing a data mod.'
}

function Copy-Directory($Source, $Destination, $ExcludeFiles = @()) {
    $arguments = @($Source, $Destination, '/E', '/XJ', '/R:1', '/W:1', '/NFL', '/NDL', '/NJH', '/NJS', '/NP')
    if ($ExcludeFiles.Count) { $arguments += @('/XF') + $ExcludeFiles }
    & robocopy @arguments | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "Copy failed from $Source to $Destination (robocopy $LASTEXITCODE)." }
}

function Start-Scenario($Phase) {
    $log = Join-Path $runDirectory "$($Phase.ToLowerInvariant()).log"
    $start = [System.Diagnostics.ProcessStartInfo]::new($testExe)
    $start.WorkingDirectory = $testGame
    $start.UseShellExecute = $false
    $start.CreateNoWindow = $true
    foreach ($argument in @('-batchmode', '-force-d3d11', '-logFile', $log, '-ee-software-pilot',
        '-ee-pilot-year', "$Year", '-ee-pilot-save', $saveName, '-ee-pilot-data', $dataCopy,
        '-ee-pilot-types', $typeList)) {
        $start.ArgumentList.Add($argument)
    }
    if ($Phase -eq 'RELOAD') { $start.ArgumentList.Add('-ee-pilot-reload') }
    if ($Lifecycle) { $start.ArgumentList.Add('-ee-pilot-lifecycle') }
    if ($Accounting) { $start.ArgumentList.Add('-ee-pilot-accounting') }
    if ($Database) { $start.ArgumentList.Add('-ee-pilot-database') }
    if ($Inventory) { $start.ArgumentList.Add('-ee-pilot-inventory') }
    if ($Contacts) { $start.ArgumentList.Add('-ee-pilot-contacts') }
    if ($Reporting) { $start.ArgumentList.Add('-ee-pilot-reporting') }
    if ($Logistics) { $start.ArgumentList.Add('-ee-pilot-logistics') }
    if ($VersionControl) { $start.ArgumentList.Add('-ee-pilot-version-control') }
    if ($BuildAutomation) { $start.ArgumentList.Add('-ee-pilot-build-automation') }
    if ($SoftwareTesting) { $start.ArgumentList.Add('-ee-pilot-software-testing') }
    if ($FrameworkSdk) { $start.ArgumentList.Add('-ee-pilot-framework-sdk') }
    if ($Office) { $start.ArgumentList.Add('-ee-pilot-office') }
    if ($Office -or $Editor2D) {
        $start.ArgumentList.Add('-ee-pilot-office-source')
        $start.ArgumentList.Add($officeSource)
    }
    if ($use2DEditor) {
        $start.ArgumentList.Add('-ee-pilot-editor-2d-source')
        $start.ArgumentList.Add($editor2DSource)
    }
    if ($Editor2D) { $start.ArgumentList.Add('-ee-pilot-editor-2d') }
    if ($AudioTool) { $start.ArgumentList.Add('-ee-pilot-audio-tool') }
    if ($VideoEditor) { $start.ArgumentList.Add('-ee-pilot-video-editor') }
    if ($Backup) { $start.ArgumentList.Add('-ee-pilot-backup') }
    if ($ReplayVideoSave) {
        $start.ArgumentList.Add('-ee-pilot-video-replay')
        if ($Phase -eq 'SAVE') {
            $start.ArgumentList.Add('-ee-pilot-video-replay-source')
            $start.ArgumentList.Add($ReplayVideoSave)
        }
    }
    if ($use3DEditor) {
        $start.ArgumentList.Add('-ee-pilot-editor-3d-source')
        $start.ArgumentList.Add($editor3DSource)
    }
    if ($useAudioTool) {
        $start.ArgumentList.Add('-ee-pilot-audio-tool-source')
        $start.ArgumentList.Add($audioToolSource)
    }

    $timer = [System.Diagnostics.Stopwatch]::StartNew()
    $process = [System.Diagnostics.Process]::Start($start)
    try {
        if (!$process.WaitForExit(105000)) { throw "The $Phase run timed out. Log: $log" }
        $markers = @(Get-Content -LiteralPath $log -ErrorAction SilentlyContinue | Where-Object { $_ -like 'EE SOFTWARE PILOT *' })
        $markers | Write-Host
        if ($process.ExitCode -ne 0 -or $markers -notcontains "EE SOFTWARE PILOT $Phase PASS year=$Year") {
            throw "The $Phase run did not pass (exit $($process.ExitCode)). Log: $log"
        }
        Write-Host "$Phase completed in $([math]::Round($timer.Elapsed.TotalSeconds, 1)) seconds."
        $markers | Where-Object { $_ -match '^EE SOFTWARE PILOT (TOOL|SALES|CONTRACT) ' }
    } finally {
        if (!$process.HasExited) {
            $process.Kill()
            $process.WaitForExit()
        }
        $process.Dispose()
    }
}

$GamePath = (Resolve-Path -LiteralPath $GamePath).Path
$DataModPath = (Resolve-Path -LiteralPath $DataModPath).Path
if (!(Test-Path -LiteralPath (Join-Path $DataModPath 'SoftwareTypes') -PathType Container)) {
    throw 'The data mod folder must contain a SoftwareTypes directory.'
}

$sdk = dotnet --list-sdks | Select-Object -Last 1
if ($sdk -notmatch '^(\S+) \[(.+)\]$') { throw 'Install a .NET SDK to compile the probe.' }
$compiler = Join-Path $Matches[2] "$($Matches[1])/Roslyn/bincore/csc.dll"
Add-Type -Path (Resolve-Path -LiteralPath $CecilPath).Path

$workspace = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../../../..')).Path
$testRoot = Join-Path $workspace 'Resources/Research/software-pilot'
$testGame = Join-Path $testRoot '.game'
if ($GamePath -eq $testGame) { throw 'Use the original game install as -GamePath.' }
$null = New-Item -ItemType Directory -Path $testRoot -Force
$lock = [IO.File]::Open((Join-Path $testRoot 'runner.lock'), 'OpenOrCreate', 'Write', 'None')

try {
    $testExe = Join-Path $testGame 'Software Inc.exe'
    if (Get-Process -Name 'Software Inc' -ErrorAction SilentlyContinue | Where-Object Path -EQ $testExe) {
        throw 'The software pilot game copy is already running.'
    }

    $runId = [DateTime]::UtcNow.ToString('yyyyMMdd-HHmmss') + '-' + [guid]::NewGuid().ToString('N').Substring(0, 8)
    $runDirectory = Join-Path $testRoot "runs/$runId"
    $null = New-Item -ItemType Directory -Path $runDirectory -Force
    $saveName = if ($ReplayVideoSave) { [IO.Path]::GetFileNameWithoutExtension($ReplayVideoSave) } else { "EE Software Pilot $runId" }
    $savePath = Join-Path $testGame "Saves/$saveName.sav"
    if ($ReplayVideoSave -and (Test-Path -LiteralPath $savePath)) { throw "Replay output already exists in the isolated game copy. $savePath" }
    $dataCopy = Join-Path $runDirectory 'data-mod'
    $typeList = Join-Path $runDirectory 'expected-types.txt'
    $ExpectedSoftwareType | Set-Content -LiteralPath $typeList -Encoding utf8
    Copy-Directory $DataModPath $dataCopy
    if ($Office -or $Editor2D) {
        $officeSource = Join-Path $runDirectory 'OfficeSoftwareFeatures.cs'
        Copy-Item -LiteralPath (Join-Path $PSScriptRoot '../../DLLMods/Enterprise Edition Office Software/OfficeSoftwareFeatures.cs') -Destination $officeSource
    }
    if ($use2DEditor) {
        $editor2DSource = Join-Path $runDirectory 'EditorFeatures.cs'
        Copy-Item -LiteralPath (Join-Path $PSScriptRoot '../../DLLMods/Enterprise Edition 2D Editor/EditorFeatures.cs') -Destination $editor2DSource
    }
    if ($use3DEditor) {
        $editor3DSource = Join-Path $runDirectory 'Editor3DFeatures.cs'
        Copy-Item -LiteralPath (Join-Path $PSScriptRoot '../../DLLMods/Enterprise Edition 3D Editor/Editor3DFeatures.cs') -Destination $editor3DSource
    }
    if ($useAudioTool) {
        $audioToolSource = Join-Path $runDirectory 'AudioToolFeatures.cs'
        Copy-Item -LiteralPath (Join-Path $PSScriptRoot '../../DLLMods/Enterprise Edition Audio Tool/AudioToolFeatures.cs') -Destination $audioToolSource
    }

    foreach ($folder in @('Software Inc_Data', 'MonoBleedingEdge', 'Localization')) {
        Copy-Directory (Join-Path $GamePath $folder) (Join-Path $testGame $folder) @('*.pdb', '0Harmony.dll', 'ModFramework.dll')
    }
    foreach ($file in @('Software Inc.exe', 'UnityPlayer.dll', 'UnityCrashHandler64.exe', 'WinPixEventRuntime.dll')) {
        $source = Join-Path $GamePath $file
        if (Test-Path -LiteralPath $source -PathType Leaf) { Copy-Item -LiteralPath $source -Destination $testGame -Force }
    }
    '362620' | Set-Content -LiteralPath (Join-Path $testGame 'steam_appid.txt') -Encoding ascii

    $managed = Join-Path $testGame 'Software Inc_Data/Managed'
    $gameAssembly = Join-Path $managed 'Assembly-CSharp.dll'
    $original = Join-Path $GamePath 'Software Inc_Data/Managed/Assembly-CSharp.dll'
    $patched = Join-Path $runDirectory 'patched-game.dll'
    $probe = Join-Path $managed 'EnterpriseEdition.SoftwarePilotProbe.dll'
    $databaseMarket = Join-Path $managed 'EnterpriseEdition.DatabaseMarket.dll'
    $modFramework = Join-Path $managed 'ModFramework.dll'
    $references = @('mscorlib', 'System', 'System.Core', 'UnityEngine', 'UnityEngine.CoreModule',
        'UnityEngine.UI', 'Assembly-CSharp-firstpass', 'Assembly-CSharp') |
        ForEach-Object { '/reference:' + (Join-Path $managed "$_.dll") }

    try {
        Copy-Item -LiteralPath $original -Destination $gameAssembly -Force
        $probeSources = @(
            (Join-Path $PSScriptRoot 'SoftwarePilotProbe.cs'),
            (Join-Path $PSScriptRoot 'OfficePilotScenario.cs'),
            (Join-Path $PSScriptRoot 'Editor2DPilotScenario.cs'),
            (Join-Path $PSScriptRoot 'AudioToolPilotScenario.cs'),
            (Join-Path $PSScriptRoot 'VideoEditorPilotScenario.cs'),
            (Join-Path $PSScriptRoot 'BackupPilotScenario.cs'),
            (Join-Path $PSScriptRoot 'AccountingPilotScenario.cs'),
            (Join-Path $PSScriptRoot 'DatabasePilotScenario.cs'),
            (Join-Path $PSScriptRoot 'InventoryPilotScenario.cs'),
            (Join-Path $PSScriptRoot 'ContactPilotScenario.cs'),
            (Join-Path $PSScriptRoot 'ReportingPilotScenario.cs'),
            (Join-Path $PSScriptRoot 'LogisticsPilotScenario.cs'),
            (Join-Path $PSScriptRoot 'VersionControlPilotScenario.cs'),
            (Join-Path $PSScriptRoot 'BuildAutomationPilotScenario.cs'),
            (Join-Path $PSScriptRoot 'SoftwareTestingPilotScenario.cs'),
            (Join-Path $PSScriptRoot 'FrameworkSdkPilotScenario.cs')
        )
        $probeOptions = @()
        if ($useDatabaseMarket) {
            & (Join-Path $PSScriptRoot '../../DLLMods/Enterprise Edition Database Market/Build-DatabaseMarket.ps1') `
                -GamePath $GamePath -OutputPath $databaseMarket
            Copy-Item -LiteralPath (Join-Path $GamePath 'Software Inc_Data/Managed/ModFramework.dll') -Destination $modFramework -Force
            $probeOptions += '/define:EE_DATABASE_MARKET', "/reference:$databaseMarket"
        }
        & dotnet $compiler /nologo /noconfig /nostdlib /target:library /langversion:7.3 @references @probeOptions "/out:$probe" @probeSources
        if ($LASTEXITCODE -ne 0) { throw 'The software pilot probe did not compile.' }

        $gameModule = [Mono.Cecil.ModuleDefinition]::ReadModule($gameAssembly)
        try {
            $probeModule = [Mono.Cecil.ModuleDefinition]::ReadModule($probe)
            try {
                $menu = $gameModule.GetType('MainMenuController').Methods | Where-Object Name -EQ 'Start'
                $begin = $probeModule.GetType('EnterpriseEdition.Testing.SoftwarePilotProbe').Methods | Where-Object Name -EQ 'Begin'
                $instructions = $menu.Body.GetILProcessor()
                $hook = $instructions.Create([Mono.Cecil.Cil.OpCodes]::Call, $gameModule.ImportReference($begin))
                $instructions.InsertBefore($menu.Body.Instructions[0], $hook)
                if ($ReplayVideoSave) {
                    $resolver = $gameModule.GetType('MarketSimulation').Methods | Where-Object Name -EQ 'FixMarketRecognition'
                    $trace = $probeModule.GetType('EnterpriseEdition.Testing.SoftwarePilotProbe').Methods | Where-Object Name -EQ 'TraceVideoToolsBeforeRepair'
                    $firstInstruction = $resolver.Body.Instructions[0]
                    $resolverInstructions = $resolver.Body.GetILProcessor()
                    $resolverInstructions.InsertBefore($firstInstruction, $resolverInstructions.Create([Mono.Cecil.Cil.OpCodes]::Ldarg_0))
                    $resolverInstructions.InsertBefore($firstInstruction, $resolverInstructions.Create([Mono.Cecil.Cil.OpCodes]::Call, $gameModule.ImportReference($trace)))
                }
                $gameModule.Write($patched)
            } finally {
                $probeModule.Dispose()
            }
        } finally {
            $gameModule.Dispose()
        }
        Copy-Item -LiteralPath $patched -Destination $gameAssembly -Force

        $savedTools = @(Start-Scenario SAVE)
        $reloadedTools = @(Start-Scenario RELOAD)
        if ($savedTools.Count -eq 0 -or ($savedTools -join "`n") -ne ($reloadedTools -join "`n")) {
            throw "Tool selection, technology, sales, or contract records changed on reload. Logs: $runDirectory"
        }
    } finally {
        Copy-Item -LiteralPath $original -Destination $gameAssembly -Force
        foreach ($file in @($probe, $patched)) {
            if (Test-Path -LiteralPath $file -PathType Leaf) { Remove-Item -LiteralPath $file }
        }
        if ($useDatabaseMarket) {
            foreach ($file in @($databaseMarket, $modFramework)) {
                if (Test-Path -LiteralPath $file -PathType Leaf) { Remove-Item -LiteralPath $file }
            }
        }
        if (Test-Path -LiteralPath $savePath -PathType Leaf) {
            Move-Item -LiteralPath $savePath -Destination $runDirectory
        }
    }

    Write-Host "Software pilot smoke passed. Logs and save: $runDirectory"
} finally {
    $lock.Dispose()
}
