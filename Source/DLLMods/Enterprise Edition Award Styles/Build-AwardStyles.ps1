#Requires -Version 7.0
[CmdletBinding()]
param(
    [Parameter(Mandatory)] [string] $GamePath,
    [Parameter(Mandatory)] [string] $OutputPath
)

$ErrorActionPreference = 'Stop'
$managed = Join-Path (Resolve-Path -LiteralPath $GamePath).Path 'Software Inc_Data/Managed'
if (!(Test-Path -LiteralPath (Join-Path $managed 'ModFramework.dll') -PathType Leaf)) {
    throw 'Install ModFramework in the game Managed directory to build Award Styles.'
}

$sdk = dotnet --list-sdks | Select-Object -Last 1
if ($sdk -notmatch '^(\S+) \[(.+)\]$') { throw 'Install a .NET SDK to compile Award Styles.' }
$compiler = Join-Path $Matches[2] "$($Matches[1])/Roslyn/bincore/csc.dll"
$references = @('mscorlib', 'System', 'System.Core', 'UnityEngine', 'UnityEngine.CoreModule',
    'UnityEngine.UI', 'Assembly-CSharp-firstpass', 'Assembly-CSharp', 'ModFramework') |
    ForEach-Object { '/reference:' + (Join-Path $managed "$_.dll") }
& dotnet $compiler /nologo /noconfig /nostdlib /target:library /langversion:7.3 @references "/out:$OutputPath" (Join-Path $PSScriptRoot 'AwardStyles.cs')
if ($LASTEXITCODE -ne 0) { throw 'The Award Styles code mod did not compile.' }
