#Requires -Version 7.0

function Get-SharedTestGame([string]$Workspace, [switch]$Beta2) {
    $resources = Join-Path $Workspace 'Resources'
    $area = Join-Path $resources 'Test Game'
    $version = if ($Beta2) { Join-Path $area 'Beta 2' } else { $area }
    $game = Join-Path $version 'Software Inc'
    foreach ($path in @($resources, $area, $version, $game) | Select-Object -Unique) {
        $item = Get-Item -LiteralPath $path -Force -ErrorAction Stop
        if (!$item.PSIsContainer -or $item.FullName -ine $path -or
            ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
            throw "Unexpected shared test directory: $path"
        }
    }
    $game
}

function Get-SharedTestRelative([string]$Root, [string]$Path) {
    [IO.Path]::GetRelativePath($Root, $Path).Replace('\', '/')
}

function Assert-SharedTestBaseline([string]$Game, [object[]]$Baseline) {
    $paths = @{}
    foreach ($file in $Baseline) {
        $paths[$file.Path] = $file
        $path = Join-Path $Game $file.Path
        if (!(Test-Path -LiteralPath $path -PathType Leaf) -or
            (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -ine $file.SHA256) {
            throw "Shared game file differs from the baseline: $path"
        }
    }
    foreach ($file in Get-ChildItem -LiteralPath $Game -File -Recurse -Force) {
        if (!$paths.ContainsKey((Get-SharedTestRelative $Game $file.FullName))) {
            throw "Found a file outside the shared game baseline: $($file.FullName)"
        }
    }
}

function Copy-SharedTestInput($Session, [string]$Source, [string]$RelativePath) {
    $target = [IO.Path]::GetFullPath((Join-Path $Session.Game $RelativePath))
    if (!$target.StartsWith($Session.Game + '\', [StringComparison]::OrdinalIgnoreCase) -or
        (Test-Path -LiteralPath $target)) { throw "Unexpected staging target: $target" }
    $null = New-Item -ItemType Directory -Path (Split-Path -Parent $target) -Force
    Copy-Item -LiteralPath $Source -Destination $target
    $Session.Inputs[$target] = (Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash
}

function Set-SharedTestAssembly($Session, [string]$PatchedAssembly) {
    $stock = Join-Path $Session.Game 'Software Inc_Data/Managed/Assembly-CSharp.dll'
    if ($Session.AssemblyBackup) { throw 'The game assembly is already patched for this session.' }
    $backup = Join-Path $Session.Run 'stock-assembly.tmp'
    Copy-Item -LiteralPath $stock -Destination $backup
    if ((Get-FileHash -LiteralPath $backup).Hash -ne (Get-FileHash -LiteralPath $stock).Hash) {
        throw "The stock assembly backup failed verification: $backup"
    }
    $Session.AssemblyBackup = $backup
    Copy-Item -LiteralPath $PatchedAssembly -Destination $stock -Force
}

function Save-SharedTestOutput($Session, [string]$Folder) {
    foreach ($item in Get-ChildItem -LiteralPath $Folder -Force) {
        $relative = Get-SharedTestRelative $Session.Game $item.FullName
        if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
            throw "Unexpected filesystem link in the shared game: $($item.FullName)"
        }
        if ($Session.BaselineFiles.Contains($relative)) { continue }
        if ($item.PSIsContainer -and $Session.BaselineDirectories.Contains($relative)) {
            Save-SharedTestOutput $Session $item.FullName
            continue
        }
        $target = Join-Path $Session.Run ('game-output/' + $relative)
        if (Test-Path -LiteralPath $target) { throw "The run already contains $target" }
        $null = New-Item -ItemType Directory -Path (Split-Path -Parent $target) -Force
        if (!$item.FullName.StartsWith($Session.Game + '\', [StringComparison]::OrdinalIgnoreCase) -or
            !$target.StartsWith($Session.Run + '\', [StringComparison]::OrdinalIgnoreCase)) {
            throw "Unexpected test output path: $($item.FullName)"
        }
        Move-Item -LiteralPath $item.FullName -Destination $target
    }
}

function Invoke-SharedTestGame([string]$Workspace, [string]$Pilot, [string]$Label, [scriptblock]$RunTest, [switch]$Beta2) {
    $game = Get-SharedTestGame $Workspace -Beta2:$Beta2
    $area = Split-Path -Parent $game
    $lockPath = Join-Path $Workspace 'Resources/Test Game/.session.lock'
    try {
        $lock = [IO.File]::Open($lockPath, [IO.FileMode]::OpenOrCreate, [IO.FileAccess]::ReadWrite, [IO.FileShare]::None)
    } catch [IO.IOException] {
        throw 'Another pilot is using the shared game. Close that test before starting this one.'
    }
    try {
        $exe = Join-Path $game 'Software Inc.exe'
        if (Get-Process -Name 'Software Inc' -ErrorAction SilentlyContinue | Where-Object Path -EQ $exe) {
            throw 'Close the shared Software Inc. window before starting a pilot.'
        }
        $link = Get-ChildItem -LiteralPath $game -Recurse -Force -Attributes ReparsePoint | Select-Object -First 1
        if ($link) { throw "Unexpected filesystem link in the shared game: $($link.FullName)" }
        $baseline = @(Import-Csv -LiteralPath (Join-Path $area 'Baseline checksums.csv'))
        if (!$baseline.Count) { throw 'The shared game checksum list is empty.' }
        Assert-SharedTestBaseline $game $baseline
        $name = [DateTime]::UtcNow.ToString('yyyyMMdd-HHmmss') + '-' + [guid]::NewGuid().ToString('N').Substring(0,6) + '-' + $Label
        $run = Join-Path $Pilot ('runs/' + $name)
        $null = New-Item -ItemType Directory -Path $run
        $run = (Resolve-Path -LiteralPath $run).ProviderPath
        Write-Host "Test output: $run"
        $session = @{
            Game=$game; Exe=$exe; Run=$run; Inputs=@{}; AssemblyBackup=$null
            BaselineFiles=[Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
            BaselineDirectories=[Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
        }
        foreach ($file in $baseline) {
            $null = $session.BaselineFiles.Add($file.Path)
            $parent = $file.Path
            while ($parent.Contains('/')) {
                $parent = $parent.Substring(0, $parent.LastIndexOf('/'))
                $null = $session.BaselineDirectories.Add($parent)
            }
        }
        try {
            & $RunTest $session
        } finally {
            if ($session.AssemblyBackup -and (Test-Path -LiteralPath $session.AssemblyBackup -PathType Leaf)) {
                Copy-Item -LiteralPath $session.AssemblyBackup -Destination (Join-Path $game 'Software Inc_Data/Managed/Assembly-CSharp.dll') -Force
                Remove-Item -LiteralPath $session.AssemblyBackup
            }
            foreach ($entry in $session.Inputs.GetEnumerator()) {
                if ((Test-Path -LiteralPath $entry.Key -PathType Leaf) -and
                    (Get-FileHash -LiteralPath $entry.Key -Algorithm SHA256).Hash -eq $entry.Value) {
                    Remove-Item -LiteralPath $entry.Key
                }
            }
            Save-SharedTestOutput $session $game
            Assert-SharedTestBaseline $game $baseline
        }
    } finally {
        $lock.Dispose()
    }
}

function Start-SharedTestProcess($Session, [string[]]$Arguments, [int]$TimeoutMilliseconds = -1) {
    $start = [Diagnostics.ProcessStartInfo]::new($Session.Exe)
    $start.WorkingDirectory = $Session.Game
    $start.UseShellExecute = $false
    $start.CreateNoWindow = $TimeoutMilliseconds -ge 0
    foreach ($argument in $Arguments) { $start.ArgumentList.Add($argument) }
    $process = [Diagnostics.Process]::Start($start)
    try {
        if (!$process.WaitForExit($TimeoutMilliseconds)) { throw "Shared game timed out. Results: $($Session.Run)" }
        $process.ExitCode
    } finally {
        if (!$process.HasExited) {
            $process.Kill()
            $process.WaitForExit()
        }
        $process.Dispose()
    }
}
