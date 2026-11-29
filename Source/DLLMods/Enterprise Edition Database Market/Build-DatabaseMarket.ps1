#Requires -Version 7.0
[CmdletBinding()]
param(
    [string]$GamePath = 'E:\SteamLibrary\steamapps\common\Software Inc',
    [Parameter(Mandatory)] [string]$OutputPath
)

$ErrorActionPreference = 'Stop'
$managed = Join-Path (Resolve-Path -LiteralPath $GamePath).Path 'Software Inc_Data/Managed'
if (!(Test-Path -LiteralPath (Join-Path $managed 'ModFramework.dll') -PathType Leaf)) {
    throw 'Install ModFramework in the game Managed directory to build the Database Market code mod.'
}

$sdk = dotnet --list-sdks | Select-Object -Last 1
if ($sdk -notmatch '^(\S+) \[(.+)\]$') { throw 'Install a .NET SDK to compile the Database Market code mod.' }
$compiler = Join-Path $Matches[2] "$($Matches[1])/Roslyn/bincore/csc.dll"
$references = @('mscorlib', 'System', 'System.Core', 'UnityEngine', 'UnityEngine.CoreModule', 'UnityEngine.UI',
    'Assembly-CSharp-firstpass', 'Assembly-CSharp', 'ModFramework') |
    ForEach-Object { '/reference:' + (Join-Path $managed "$_.dll") }
& dotnet $compiler /nologo /noconfig /nostdlib /target:library /langversion:7.3 @references "/out:$OutputPath" (Join-Path $PSScriptRoot 'DatabaseMarket.cs')
if ($LASTEXITCODE -ne 0) { throw 'The Database Market code mod did not compile.' }
