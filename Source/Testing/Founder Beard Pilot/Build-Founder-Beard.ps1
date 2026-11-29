#Requires -Version 7.0
[CmdletBinding()]
param(
    [string]$GamePath = 'E:\SteamLibrary\steamapps\common\Software Inc',
    [string]$BlenderPath = 'D:\Mod Tools\Blender\4.2.23\blender-4.2.23-windows-x64\blender.exe',
    [string]$CecilPath = 'D:\Mod Tools\ILSpy\11.0.0.9375\ILSpy_windows_11.0.0.9375-x64\Mono.Cecil.dll'
)

$ErrorActionPreference = 'Stop'
$workspace = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../../../..')).Path
$pilot = Join-Path $workspace 'Resources/Research/character-beard-pilot'
$gameCopy = (Resolve-Path -LiteralPath (Join-Path $pilot '.game')).Path
$gameSource = (Resolve-Path -LiteralPath $GamePath).Path
if ($gameCopy -eq $gameSource) { throw 'Build the founder probe only in the separate game copy.' }
if (Get-Process -Name 'Software Inc' -ErrorAction SilentlyContinue |
    Where-Object Path -EQ (Join-Path $gameCopy 'Software Inc.exe')) {
    throw 'Close the beard test copy before rebuilding.'
}

$dataPath = Join-Path $gameCopy 'Software Inc_Data'
$managed = Join-Path $dataPath 'Managed'
$stockAssembly = Join-Path $gameSource 'Software Inc_Data/Managed/Assembly-CSharp.dll'
$gameAssembly = Join-Path $managed 'Assembly-CSharp.dll'
$probeAssembly = Join-Path $managed 'EnterpriseEdition.FounderBeardPilot.dll'
$pilotAssetPath = Join-Path $dataPath 'BeardPilot'
$blenderSource = Join-Path $workspace 'Resources/Research/character-beard-review/Close-Cropped Beard.blend'
& $BlenderPath --background $blenderSource --python-exit-code 1 --python (Join-Path $PSScriptRoot 'Export-BeardFit.py') -- $pilotAssetPath
if ($LASTEXITCODE -ne 0) { throw 'The beard fit export did not complete.' }

$sdk = dotnet --list-sdks | Select-Object -Last 1
if ($sdk -notmatch '^(\S+) \[(.+)\]$') { throw 'Install a .NET SDK to compile the founder probe.' }
$compiler = Join-Path $Matches[2] "$($Matches[1])/Roslyn/bincore/csc.dll"
$refNames = @('mscorlib', 'System', 'System.Core', 'UnityEngine', 'UnityEngine.CoreModule',
    'UnityEngine.UI', 'UnityEngine.AnimationModule', 'UnityEngine.ImageConversionModule', 'Assembly-CSharp-firstpass')
$references = $refNames | ForEach-Object { '/reference:' + (Join-Path $managed "$_.dll") }
$probeSource = Join-Path $PSScriptRoot 'FounderBeardPilot.cs'
$officeSource = Join-Path $PSScriptRoot 'BeardOfficeScenario.cs'
& dotnet $compiler /nologo /noconfig /nostdlib /target:library /langversion:7.3 @references "/reference:$stockAssembly" "/out:$probeAssembly" $probeSource $officeSource
if ($LASTEXITCODE -ne 0) { throw 'The founder beard probe did not compile.' }

Add-Type -Path (Resolve-Path -LiteralPath $CecilPath).Path
$patched = Join-Path $managed 'Assembly-CSharp.beard-pilot.tmp'
$gameModule = [Mono.Cecil.ModuleDefinition]::ReadModule($stockAssembly)
try {
    $probeModule = [Mono.Cecil.ModuleDefinition]::ReadModule($probeAssembly)
    try {
        $probe = $probeModule.GetType('EnterpriseEdition.Testing.FounderBeardPilot')
        foreach ($hook in @(@('ActorCustomization', 'Register'), @('MainMenuController', 'Begin'))) {
            $start = $gameModule.GetType($hook[0]).Methods | Where-Object Name -EQ 'Start'
            $callback = $probe.Methods | Where-Object Name -EQ $hook[1]
            $il = $start.Body.GetILProcessor()
            $il.InsertBefore($start.Body.Instructions[0], $il.Create([Mono.Cecil.Cil.OpCodes]::Call,
                $gameModule.ImportReference($callback)))
        }
        $picker = $gameModule.GetType('ActorBodyItemToggle').Methods |
            Where-Object { $_.Name -eq 'Set' -and $_.Parameters.Count -eq 2 }
        $label = $probe.Methods | Where-Object Name -EQ 'LabelPickerButton'
        $pickerIl = $picker.Body.GetILProcessor()
        $first = $picker.Body.Instructions[0]
        $pickerIl.InsertBefore($first, $pickerIl.Create([Mono.Cecil.Cil.OpCodes]::Ldarg_0))
        $pickerIl.InsertBefore($first, $pickerIl.Create([Mono.Cecil.Cil.OpCodes]::Ldarg_1))
        $pickerIl.InsertBefore($first, $pickerIl.Create([Mono.Cecil.Cil.OpCodes]::Call,
            $gameModule.ImportReference($label)))
        $gameModule.Write($patched)
    } finally { $probeModule.Dispose() }
} finally { $gameModule.Dispose() }
Move-Item -LiteralPath $patched -Destination $gameAssembly -Force
Write-Host "Founder beard staged in $gameCopy"
