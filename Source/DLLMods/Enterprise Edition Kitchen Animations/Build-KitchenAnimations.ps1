#Requires -Version 7.0
[CmdletBinding()]
param(
    [string]$GamePath = 'E:/SteamLibrary/steamapps/common/Software Inc',
    [Parameter(Mandatory)] [string]$OutputPath
)

$ErrorActionPreference = 'Stop'
$managed = Join-Path (Resolve-Path -LiteralPath $GamePath).Path 'Software Inc_Data/Managed'
$sdk = dotnet --list-sdks | Select-Object -Last 1
if ($sdk -notmatch '^(\S+) \[(.+)\]$') { throw 'Install a .NET SDK to compile the kitchen animation companion.' }
$compiler = Join-Path $Matches[2] "$($Matches[1])/Roslyn/bincore/csc.dll"
$references = @('mscorlib', 'System', 'UnityEngine', 'UnityEngine.CoreModule', 'UnityEngine.AnimationModule',
    'Assembly-CSharp-firstpass', 'Assembly-CSharp') |
    ForEach-Object { '/reference:' + (Join-Path $managed "$_.dll") }
$sources = @('KitchenFridgeAnimation.cs', 'CountertopCooking.cs') |
    ForEach-Object { Join-Path $PSScriptRoot $_ }
$arguments = @('/nologo', '/noconfig', '/nostdlib', '/target:library', '/langversion:7.3', "/out:$OutputPath") +
    $references + $sources
& dotnet $compiler @arguments
if ($LASTEXITCODE -ne 0) { throw 'The kitchen animation companion did not compile.' }
