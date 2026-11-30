# Founder beard playtest

Run these scripts with PowerShell 7. The build reads managed assemblies from the workspace's shared Software Inc. test game and exports the beard assets from the private review Blender file.

- `./Build-Founder-Beard.ps1` builds the fixture under `Resources/Research/character-beard-pilot/build/`.
- `./Launch-Founder-Beard.ps1` stages a fresh build and opens the interactive founder test.
- `./Launch-Founder-Beard.ps1 -Probe` runs the founder slider and fit check.
- `./Launch-Founder-Beard.ps1 -Office` runs the office save and reload checks and measures beard clearance.

The launcher saves outputs, including any generated saves, under `Resources/Research/character-beard-pilot/runs/`. It holds the shared game while the test runs and restores the stock assembly when it exits. Use the workspace's copy at `Resources/Test Game/Software Inc/`.
