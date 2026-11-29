#Requires -Version 7.0
[CmdletBinding()]
param(
    [ValidateSet('Compatibility', 'Market', 'CompareMarket', 'SequelMarket', 'PortMarket', 'EnhancedReleaseMarket')]
    [string]$Scenario,
    [switch]$SharedConsole,
    [switch]$MatchedConsoles,
    [switch]$CompareStandalone,
    [switch]$EstablishedRivals,
    [switch]$MatchArcadeAwareness,
    [string]$BaselineSave,
    [string]$GamePath = 'E:\SteamLibrary\steamapps\common\Software Inc',
    [string]$CecilPath = 'D:\Mod Tools\ILSpy\11.0.0.9375\ILSpy_windows_11.0.0.9375-x64\Mono.Cecil.dll'
)

$ErrorActionPreference = 'Stop'
if ($SharedConsole -and $Scenario -ne 'Market') { throw '-SharedConsole requires -Scenario Market.' }
if ($MatchedConsoles -and $Scenario -ne 'CompareMarket') { throw '-MatchedConsoles requires -Scenario CompareMarket.' }
if ($CompareStandalone -and $Scenario -ne 'SequelMarket') { throw '-CompareStandalone requires -Scenario SequelMarket.' }
if ($EstablishedRivals -and $Scenario -ne 'PortMarket') { throw '-EstablishedRivals requires -Scenario PortMarket.' }
if ($MatchArcadeAwareness -and $Scenario -ne 'EnhancedReleaseMarket') {
    throw '-MatchArcadeAwareness requires -Scenario EnhancedReleaseMarket.'
}
$baselineScenarios = @('SequelMarket', 'PortMarket', 'EnhancedReleaseMarket')
if ($Scenario -in $baselineScenarios -and !$BaselineSave) {
    throw "$Scenario requires a Sports pilot save as -BaselineSave."
}
if ($BaselineSave) {
    if ($Scenario -ne 'CompareMarket' -and $Scenario -notin $baselineScenarios) {
        throw '-BaselineSave requires CompareMarket, SequelMarket, PortMarket, or EnhancedReleaseMarket.'
    }
    if (!(Test-Path -LiteralPath $BaselineSave -PathType Leaf) -or [IO.Path]::GetExtension($BaselineSave) -ne '.sav') {
        throw '-BaselineSave must point to an archived Sports pilot baseline save.'
    }
    $BaselineSave = (Resolve-Path -LiteralPath $BaselineSave).Path
}

function Copy-GameFolder($Source, $Destination) {
    & robocopy $Source $Destination /E /XJ /R:1 /W:1 /NFL /NDL /NJH /NJS /NP /XF '*.pdb' '0Harmony.dll' 'ModFramework.dll' | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "Copy failed from $Source to $Destination (robocopy $LASTEXITCODE)." }
}

function Get-HookMethod($Module, $Type, $Name, $ParameterCount) {
    $methods = @($Module.GetType($Type).Methods | Where-Object { $_.Name -eq $Name -and $_.Parameters.Count -eq $ParameterCount })
    if ($methods.Count -ne 1 -or !$methods[0].HasBody) { throw "Could not find $Type.$Name on this build." }
    return $methods[0]
}

function Write-PatchedGame($Original, $Probe, $Output) {
    $gameModule = [Mono.Cecil.ModuleDefinition]::ReadModule($Original)
    try {
        $probeModule = [Mono.Cecil.ModuleDefinition]::ReadModule($Probe)
        try {
            $probeType = 'EnterpriseEdition.Testing.SoftwarePilotProbe'
            $begin = Get-HookMethod $probeModule $probeType 'BeginSportsPilot' 0
            $menu = Get-HookMethod $gameModule 'MainMenuController' 'Start' 0
            $editor = $menu.Body.GetILProcessor()
            $editor.InsertBefore($menu.Body.Instructions[0], $editor.Create([Mono.Cecil.Cil.OpCodes]::Call, $gameModule.ImportReference($begin)))

            $requirements = Get-HookMethod $probeModule $probeType 'MeetsSportsRequirements' 2
            $check = Get-HookMethod $gameModule 'SoftwareType' 'OSDependenciesMet' 2
            $editor = $check.Body.GetILProcessor()
            $first = $check.Body.Instructions[0]
            $editor.InsertBefore($first, $editor.Create([Mono.Cecil.Cil.OpCodes]::Ldarg_0))
            $editor.InsertBefore($first, $editor.Create([Mono.Cecil.Cil.OpCodes]::Ldarg_1))
            $editor.InsertBefore($first, $editor.Create([Mono.Cecil.Cil.OpCodes]::Call, $gameModule.ImportReference($requirements)))
            $editor.InsertBefore($first, $editor.Create([Mono.Cecil.Cil.OpCodes]::Brtrue, $first))
            $editor.InsertBefore($first, $editor.Create([Mono.Cecil.Cil.OpCodes]::Ldc_I4_0))
            $editor.InsertBefore($first, $editor.Create([Mono.Cecil.Cil.OpCodes]::Ret))

            $remove = Get-HookMethod $probeModule $probeType 'RemoveIncompatibleSportsTargets' 1
            $toggle = Get-HookMethod $gameModule 'DesignDocumentWindow' 'FeatureToggle' 0
            $editor = $toggle.Body.GetILProcessor()
            $first = $toggle.Body.Instructions[0]
            $editor.InsertBefore($first, $editor.Create([Mono.Cecil.Cil.OpCodes]::Ldarg_0))
            $editor.InsertBefore($first, $editor.Create([Mono.Cecil.Cil.OpCodes]::Call, $gameModule.ImportReference($remove)))

            $filter = Get-HookMethod $probeModule $probeType 'FilterSportsDesignPicker' 1
            $picker = Get-HookMethod $gameModule 'DesignDocumentWindow' 'ActuallyAddOS' 0
            $editor = $picker.Body.GetILProcessor()
            $returns = @($picker.Body.Instructions | Where-Object { $_.OpCode.Code -eq 'Ret' })
            foreach ($return in $returns) {
                # Keep branch targets pointing to the original instruction.
                $return.OpCode = [Mono.Cecil.Cil.OpCodes]::Ldarg_0
                $call = $editor.Create([Mono.Cecil.Cil.OpCodes]::Call, $gameModule.ImportReference($filter))
                $editor.InsertAfter($return, $call)
                $editor.InsertAfter($call, $editor.Create([Mono.Cecil.Cil.OpCodes]::Ret))
            }

            if ($Output) {
                $gameModule.Write($Output)
            } else {
                $checkStream = [IO.MemoryStream]::new()
                try { $gameModule.Write($checkStream) }
                finally { $checkStream.Dispose() }
            }
        } finally {
            $probeModule.Dispose()
        }
    } finally {
        $gameModule.Dispose()
    }
}

function Start-SportsTest {
    param(
        [string]$Phase,
        [string]$PassMarker,
        [string]$OutputSave,
        [string]$BaselineName,
        [switch]$Reload,
        [switch]$Shared,
        [switch]$CreateBaseline,
        [switch]$OriginalsOnly,
        [switch]$Standalone,
        [switch]$PortGames
    )

    $log = Join-Path $runDirectory "$Phase.log"
    $start = [System.Diagnostics.ProcessStartInfo]::new($testExe)
    $start.WorkingDirectory = $testGame
    $start.UseShellExecute = $false
    $start.CreateNoWindow = $true
    $gameScenario = if ($Scenario -eq 'CompareMarket') { 'Market' } else { $Scenario }
    foreach ($argument in @('-batchmode', '-force-d3d11', '-logFile', $log, '-ee-sports-pilot',
        '-ee-sports-scenario', $gameScenario, '-ee-sports-save', $OutputSave, '-ee-sports-data', $fixtureCopy)) {
        $start.ArgumentList.Add($argument)
    }
    if ($Reload) { $start.ArgumentList.Add('-ee-sports-reload') }
    if ($Shared) { $start.ArgumentList.Add('-ee-sports-shared-console') }
    if ($CreateBaseline) { $start.ArgumentList.Add('-ee-sports-create-baseline') }
    if ($Scenario -eq 'CompareMarket' -and ($MatchedConsoles -or $BaselineSave)) {
        $start.ArgumentList.Add('-ee-sports-matched-consoles')
    }
    if ($OriginalsOnly) { $start.ArgumentList.Add('-ee-sports-originals-only') }
    if ($Standalone) { $start.ArgumentList.Add('-ee-sports-standalone') }
    if ($PortGames) { $start.ArgumentList.Add('-ee-sports-run-ports') }
    if ($EstablishedRivals) { $start.ArgumentList.Add('-ee-sports-established-rivals') }
    if ($MatchArcadeAwareness) { $start.ArgumentList.Add('-ee-sports-match-arcade-awareness') }
    if ($BaselineName) {
        $start.ArgumentList.Add('-ee-sports-baseline')
        $start.ArgumentList.Add($BaselineName)
    }
    if ($BaselineSave) {
        $start.ArgumentList.Add('-ee-sports-source-save')
        $start.ArgumentList.Add($BaselineSave)
    }

    $process = [System.Diagnostics.Process]::Start($start)
    try {
        if (!$process.WaitForExit(120000)) { throw "The Sports $Phase phase timed out. Log $log" }
        $markers = @(Get-Content -LiteralPath $log -ErrorAction SilentlyContinue |
            Where-Object { $_ -like 'EE SPORTS PILOT *' -or $_ -like 'EE SOFTWARE PILOT FAIL *' })
        $markers | Write-Host
        if ($process.ExitCode -ne 0 -or $markers -notcontains "EE SPORTS PILOT $PassMarker") {
            throw "The Sports $Phase phase did not pass (exit $($process.ExitCode)). Log $log"
        }
        $markers | Where-Object { $_ -match '^EE SPORTS PILOT (BOM|RESULT|PORT) ' }
    } finally {
        if (!$process.HasExited) {
            $process.Kill()
            $process.WaitForExit()
        }
        $process.Dispose()
    }
}

function Invoke-SportsMarket {
    param(
        [string]$Phase,
        [string]$ReloadPhase,
        [string]$OutputSave,
        [string]$BaselineName,
        [switch]$Shared,
        [switch]$OriginalsOnly,
        [switch]$Standalone,
        [switch]$PortGames
    )

    $arguments = @{
        OutputSave = $OutputSave; BaselineName = $BaselineName; Shared = $Shared
        OriginalsOnly = $OriginalsOnly; Standalone = $Standalone; PortGames = $PortGames
    }
    $saved = @(Start-SportsTest @arguments -Phase $Phase -PassMarker 'SAVE PASS')
    $reloaded = @(Start-SportsTest @arguments -Phase $ReloadPhase -PassMarker 'RELOAD PASS' -Reload)
    if ($saved.Count -eq 0 -or ($saved -join '|') -cne ($reloaded -join '|')) {
        throw "Sports costs, release results, or compatible port targets changed on reload. Logs $runDirectory"
    }
}

$game = (Resolve-Path -LiteralPath $GamePath).Path
$gameManaged = Join-Path $game 'Software Inc_Data/Managed'
$original = Join-Path $gameManaged 'Assembly-CSharp.dll'
if (!(Test-Path -LiteralPath $original -PathType Leaf)) { throw 'The installed Software Inc. game assembly is missing.' }
$sdk = dotnet --list-sdks | Select-Object -Last 1
if ($sdk -notmatch '^(\S+) \[(.+)\]$') { throw 'Install a .NET SDK to compile the Sports pilot.' }
$compiler = Join-Path $Matches[2] "$($Matches[1])/Roslyn/bincore/csc.dll"
Add-Type -Path (Resolve-Path -LiteralPath $CecilPath).Path

$workspace = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../../../..')).Path
$testRoot = Join-Path $workspace 'Resources/Research/sports-pilot'
$testGame = Join-Path $testRoot '.game'
if ($game -eq $testGame) { throw 'Use the original game installation as -GamePath.' }
$runId = [DateTime]::UtcNow.ToString('yyyyMMdd-HHmmss') + '-' + [guid]::NewGuid().ToString('N').Substring(0, 8)
$runDirectory = Join-Path $testRoot "runs/$runId"
$null = New-Item -ItemType Directory -Path $runDirectory -Force
$probe = Join-Path $runDirectory 'EnterpriseEdition.SportsPilotProbe.dll'
$fixtureCopy = Join-Path $runDirectory 'fixture'
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'Fixture') -Destination $fixtureCopy -Recurse
$sharedSources = Join-Path $PSScriptRoot '../Software Pilot'
$sources = @(
    (Join-Path $PSScriptRoot 'SportsPilotScenario.cs')
    (Join-Path $PSScriptRoot 'SportsSequelScenario.cs')
    (Join-Path $PSScriptRoot 'SportsPortScenario.cs')
    (Join-Path $PSScriptRoot 'SportsEnhancedReleaseScenario.cs')
) +
    @(Get-ChildItem -LiteralPath $sharedSources -Filter '*.cs' -File | Sort-Object Name | ForEach-Object FullName)
$references = @('mscorlib', 'System', 'System.Core', 'UnityEngine', 'UnityEngine.CoreModule',
    'UnityEngine.UI', 'Assembly-CSharp-firstpass', 'Assembly-CSharp') |
    ForEach-Object { '/reference:' + (Join-Path $gameManaged "$_.dll") }

& dotnet $compiler /nologo /noconfig /nostdlib /target:library /langversion:7.3 @references "/out:$probe" @sources
if ($LASTEXITCODE -ne 0) { throw 'The Sports pilot probe did not compile.' }

if (!$Scenario) {
    Write-PatchedGame $original $probe $null
    Write-Host "Sports pilot probe compiled and game hooks resolved. Staged files: $runDirectory"
    return
}

$lock = [IO.File]::Open((Join-Path $testRoot 'runner.lock'), 'OpenOrCreate', 'Write', 'None')
try {
    $testExe = Join-Path $testGame 'Software Inc.exe'
    if (Get-Process -Name 'Software Inc' -ErrorAction SilentlyContinue | Where-Object Path -EQ $testExe) {
        throw 'The Sports pilot game copy is already running.'
    }

    foreach ($folder in @('Software Inc_Data', 'MonoBleedingEdge', 'Localization')) {
        Copy-GameFolder (Join-Path $game $folder) (Join-Path $testGame $folder)
    }
    foreach ($file in @('Software Inc.exe', 'UnityPlayer.dll', 'UnityCrashHandler64.exe', 'WinPixEventRuntime.dll')) {
        $source = Join-Path $game $file
        if (Test-Path -LiteralPath $source -PathType Leaf) { Copy-Item -LiteralPath $source -Destination $testGame -Force }
    }
    '362620' | Set-Content -LiteralPath (Join-Path $testGame 'steam_appid.txt') -Encoding ascii

    $testManaged = Join-Path $testGame 'Software Inc_Data/Managed'
    $gameAssembly = Join-Path $testManaged 'Assembly-CSharp.dll'
    $deployedProbe = Join-Path $testManaged 'EnterpriseEdition.SportsPilotProbe.dll'
    $patched = Join-Path $runDirectory 'patched-game.dll'
    $saveStem = "EE Sports Pilot $runId"
    $controlPhase = if ($CompareStandalone) { 'standalone' } else { 'originals' }
    $saveNames = if ($Scenario -eq 'CompareMarket') {
        @("$saveStem Baseline", "$saveStem Split", "$saveStem Shared")
    } elseif ($Scenario -eq 'SequelMarket') {
        @("$saveStem $controlPhase", "$saveStem Sequels")
    } elseif ($Scenario -eq 'PortMarket') {
        @("$saveStem Port Baseline", "$saveStem Early Only", "$saveStem Ported")
    } elseif ($Scenario -eq 'EnhancedReleaseMarket') {
        @("$saveStem Arcade Port", "$saveStem Enhanced Arcade")
    } else {
        @($saveStem)
    }
    try {
        Write-PatchedGame $original $probe $patched
        Copy-Item -LiteralPath $probe -Destination $deployedProbe -Force
        Copy-Item -LiteralPath $patched -Destination $gameAssembly -Force

        if ($Scenario -eq 'Compatibility') {
            Start-SportsTest -Phase 'compatibility' -PassMarker 'COMPATIBILITY PASS' -OutputSave $saveStem | Out-Null
        } elseif ($Scenario -eq 'CompareMarket') {
            $baselineName = $saveNames[0]
            $baselinePath = Join-Path $testGame "Saves/$baselineName.sav"
            if ($BaselineSave) {
                $sourceHash = (Get-FileHash -LiteralPath $BaselineSave -Algorithm SHA256).Hash
                Write-Host "Deriving a matched-console baseline from archived save SHA256 $sourceHash"
            }
            Start-SportsTest -Phase 'baseline' -PassMarker 'BASELINE PASS' -OutputSave $baselineName -CreateBaseline | Out-Null
            $baselineHash = (Get-FileHash -LiteralPath $baselinePath -Algorithm SHA256).Hash
            Write-Host "Starting both market branches from baseline SHA256 $baselineHash"
            Invoke-SportsMarket -Phase 'split' -ReloadPhase 'split-reload' -OutputSave $saveNames[1] -BaselineName $baselineName
            Invoke-SportsMarket -Phase 'shared' -ReloadPhase 'shared-reload' -OutputSave $saveNames[2] -BaselineName $baselineName -Shared

            $states = foreach ($phase in @('baseline', 'split', 'shared')) {
                $log = Join-Path $runDirectory "$phase.log"
                $state = @(Get-Content -LiteralPath $log | Where-Object { $_ -like 'EE SPORTS PILOT BASELINE year=*' })
                if ($state.Count -ne 1) { throw "Missing or duplicate starting market state in $log." }
                $state[0]
            }
            if ($states[0] -cne $states[1] -or $states[0] -cne $states[2] -or
                (Get-FileHash -LiteralPath $baselinePath -Algorithm SHA256).Hash -ne $baselineHash) {
                throw "The two market branches did not preserve the same starting save. Logs $runDirectory"
            }
            if ($BaselineSave -and (Get-FileHash -LiteralPath $BaselineSave -Algorithm SHA256).Hash -ne $sourceHash) {
                throw "The archived source save changed. Logs $runDirectory"
            }
        } elseif ($Scenario -eq 'PortMarket') {
            $baselineName = $saveNames[0]
            $baselinePath = Join-Path $testGame "Saves/$baselineName.sav"
            $sourceHash = (Get-FileHash -LiteralPath $BaselineSave -Algorithm SHA256).Hash
            Start-SportsTest -Phase 'port-baseline' -PassMarker 'BASELINE PASS' -OutputSave $baselineName -CreateBaseline | Out-Null
            $baselineHash = (Get-FileHash -LiteralPath $baselinePath -Algorithm SHA256).Hash
            Write-Host "Starting both port market branches from baseline SHA256 $baselineHash"
            Invoke-SportsMarket -Phase 'early-only' -ReloadPhase 'early-only-reload' -OutputSave $saveNames[1] -BaselineName $baselineName
            Invoke-SportsMarket -Phase 'ported' -ReloadPhase 'ported-reload' -OutputSave $saveNames[2] -BaselineName $baselineName -PortGames

            $starts = foreach ($phase in @('port-baseline', 'early-only', 'ported')) {
                $state = @(Get-Content -LiteralPath (Join-Path $runDirectory "$phase.log") |
                    Where-Object { $_ -like 'EE SPORTS PILOT PORT-BASELINE year=*' })
                if ($state.Count -ne 1) { throw "Expected one starting state in the $phase market log." }
                $state[0]
            }
            if ($starts[0] -cne $starts[1] -or $starts[0] -cne $starts[2] -or
                (Get-FileHash -LiteralPath $baselinePath -Algorithm SHA256).Hash -ne $baselineHash -or
                (Get-FileHash -LiteralPath $BaselineSave -Algorithm SHA256).Hash -ne $sourceHash) {
                throw "The port market branches did not preserve the same starting save. Logs $runDirectory"
            }
        } elseif ($Scenario -eq 'EnhancedReleaseMarket') {
            $sourceHash = (Get-FileHash -LiteralPath $BaselineSave -Algorithm SHA256).Hash
            Write-Host "Running both arcade options from archived save SHA256 $sourceHash"
            Invoke-SportsMarket -Phase 'arcade-port' -ReloadPhase 'arcade-port-reload' -OutputSave $saveNames[0] -PortGames
            Invoke-SportsMarket -Phase 'enhanced-arcade' -ReloadPhase 'enhanced-arcade-reload' -OutputSave $saveNames[1]

            $starts = foreach ($phase in @('arcade-port', 'enhanced-arcade')) {
                $log = Get-Content -LiteralPath (Join-Path $runDirectory "$phase.log")
                $state = @($log | Where-Object { $_ -like 'EE SPORTS PILOT PORT-BASELINE year=*' })
                $setting = @($log | Select-String '^EE SPORTS PILOT ARCADE-OPTION .* (price=[\d.]+ stock=\d+) (awareness=\S+) ')
                if ($state.Count -ne 1 -or $setting.Count -ne 1) { throw "Incomplete starting data in the $phase log." }
                $settings = $setting[0].Matches[0].Groups
                $matchKey = "$($state[0]) $($settings[1].Value)"
                if ($MatchArcadeAwareness) { $matchKey += " $($settings[2].Value)" }
                $matchKey
            }
            if ($starts[0] -cne $starts[1] -or
                (Get-FileHash -LiteralPath $BaselineSave -Algorithm SHA256).Hash -ne $sourceHash) {
                throw "The arcade branches did not preserve the same starting save and matched launch settings. Logs $runDirectory"
            }
        } elseif ($Scenario -eq 'SequelMarket') {
            $sourceHash = (Get-FileHash -LiteralPath $BaselineSave -Algorithm SHA256).Hash
            Write-Host "Running both sequel market branches from archived save SHA256 $sourceHash"
            Invoke-SportsMarket -Phase $controlPhase -ReloadPhase "$controlPhase-reload" -OutputSave $saveNames[0] `
                -OriginalsOnly:(!$CompareStandalone) -Standalone:$CompareStandalone
            Invoke-SportsMarket -Phase 'sequels' -ReloadPhase 'sequels-reload' -OutputSave $saveNames[1]
            $starts = foreach ($phase in @($controlPhase, 'sequels')) {
                $state = @(Get-Content -LiteralPath (Join-Path $runDirectory "$phase.log") |
                    Where-Object { $_ -like 'EE SPORTS PILOT SEQUEL BASELINE year=*' })
                if ($state.Count -ne 1) { throw "Expected one starting state in the $phase market log." }
                $state[0]
            }
            if ($starts[0] -cne $starts[1] -or
                (Get-FileHash -LiteralPath $BaselineSave -Algorithm SHA256).Hash -ne $sourceHash) {
                throw "The sequel branches did not preserve the same starting save. Logs $runDirectory"
            }
            if ($CompareStandalone) {
                $standaloneLaunches = @(Get-Content -LiteralPath (Join-Path $runDirectory 'standalone.log') |
                    Where-Object { $_ -like 'EE SPORTS PILOT MATCHED LAUNCH *' })
                $sequelLaunches = @(Get-Content -LiteralPath (Join-Path $runDirectory 'sequels.log') |
                    Where-Object { $_ -like 'EE SPORTS PILOT MATCHED LAUNCH *' })
                if ($standaloneLaunches.Count -ne 2 -or ($standaloneLaunches -join '|') -cne ($sequelLaunches -join '|')) {
                    throw "Standalone and sequel launch settings differed. Logs $runDirectory"
                }
            }
        } else {
            Invoke-SportsMarket -Phase 'market' -ReloadPhase 'reload' -OutputSave $saveStem -Shared:$SharedConsole
        }
    } finally {
        Copy-Item -LiteralPath $original -Destination $gameAssembly -Force
        foreach ($file in @($deployedProbe, $patched)) {
            if (Test-Path -LiteralPath $file -PathType Leaf) { Remove-Item -LiteralPath $file }
        }
        foreach ($saveName in $saveNames) {
            $savePath = Join-Path $testGame "Saves/$saveName.sav"
            if (Test-Path -LiteralPath $savePath -PathType Leaf) {
                Move-Item -LiteralPath $savePath -Destination $runDirectory
            }
        }
    }

    Write-Host "Sports $Scenario test passed. Logs and any save: $runDirectory"
} finally {
    $lock.Dispose()
}
