# Software Pilot Test Runner

Run the smoke test from the repository root in PowerShell 7.

```powershell
& './Source/Testing/Software Pilot/Run-SoftwarePilot.ps1'
```

The runner needs a local Software Inc. install, a .NET SDK, and the Mono.Cecil library from ILSpy. It defaults to this workspace’s installed paths. Set `-GamePath` or `-CecilPath` to use a different installation. `-Year` accepts 1980, 1990, 2000, or 2010 and defaults to 2000.

The first process starts a new company, loads a small TyD fixture, checks its 2000 unlock, and asks the native design code to choose a released 2D Editor and calculate the feature’s technology limit. It performs the same dependency check on vanilla Office Software. The second process loads the full save and repeats the checks. The runner compares the selected editor IDs and technology levels across both processes.

## Test a pilot data package

Run the Enterprise Edition development tools from a fresh 1980 company:

```powershell
& './Source/Testing/Software Pilot/Run-SoftwarePilot.ps1' `
    -Year 1980 `
    -DataModPath './Source/Software/Enterprise Edition Software' `
    -ExpectedSoftwareType 'Programming Language','IDE'
```

The pilot opens Systems and Application in the native design window, checks their feature pools, and verifies a rival has released a licensable language in each category. It queues a basic editor and an IDE with compiler integration, then checks both projects and the saved language selection after reload.

Add `-Lifecycle` to run the release and sales scenario. It develops one language per category and both IDE builds using the game's work and promotion methods. The runner supplies a trained founder and a stock workstation, accelerates work, then starts each release with the same initial awareness and 20,000 physical copies. It records development work steps, launch quality and bugs, price, and units sold over six monthly market updates. Reload verifies the sales totals and the integrated IDE's language license. Use these results for a controlled launch and demand check. Ordinary company finances and staffing need a playthrough with the normal calendar and expenses.

For another package, pass its root and the exact names of the product types it adds. The runner checks those types in the live and reloaded catalogs.

## Office Software pilot

Run the Office extension against a fresh company and measure sales for a word processor, spreadsheet, and presentation editor in the stock Office market.

```powershell
& './Source/Testing/Software Pilot/Run-SoftwarePilot.ps1' -Year 1980 -Office
```

This scenario checks the starting choices, later unlocks, original feature IDs, and Content Pack. It runs the same development and sales routine with 100,000 copies stocked per product and verifies the new features, 2D Editor license, and sales after reload.

## 2D Editor pilot

```powershell
& './Source/Testing/Software Pilot/Run-SoftwarePilot.ps1' -Year 1980 -Editor2D
```

The 1980 run ships Pixel Art and Print Layout in the stock market on the same Computer OS at comparable effort. Each editor is selected through the native license picker for an Office, Audio Tool, and game release. The pilot checks feature scope, audiences, sales, and persisted license IDs and technology caps. It also checks the 3D lockout.

## 3D Editor pilot

```powershell
& './Source/Testing/Software Pilot/Run-SoftwarePilot.ps1' -Year 1990 -Editor2D
```

The 1990 run ships Asset Modeling and Animation with Scene export on the same 3D-capable Computer OS. Matching Adventure releases license each player-built editor and check its technology cap below the game's available research. The pilot also ships a rival-licensed game and a game with 3D Graphics switched off after selecting an editor. It verifies all license records after reload and requires the first 3D-capable Computer OS and rival 3D Editor to ship in 1985 or 1986 with at least 1985 technology.

Both creative editor runs load the Enterprise Edition data pack, Database Market, and the Office, 2D Editor, and 3D Editor extensions in the isolated game copy.

## Audio Tool pilot

```powershell
& './Source/Testing/Software Pilot/Run-SoftwarePilot.ps1' -Year 1980 -AudioTool
```

The pilot ships Pixel Art and Print Layout at the same 2D technology, then licenses one for Music Sequencer and the other for Sound Editing. Both Audio Tools include Clip export. Matching Adventure releases license the two Audio Tools and choose their own 2D Editors. The pilot exercises both technology ceilings below available research and verifies the selected licenses and caps after reload. It runs the Audio Tool and 2D Editor extensions with the Enterprise Edition data pack in the isolated game copy.

## Video Editor pilot

```powershell
& './Source/Testing/Software Pilot/Run-SoftwarePilot.ps1' -Year 1990 -VideoEditor
```

The 1990 pilot ships Assembly without licenses on a Computer OS without 3D. It ships Finishing on the same OS, then ships three builds with one license apiece and a Finishing build with all three. Switching the combined design to a non-3D OS clears compositing and its active license. Switching back restores the choice. The pilot exercises each editor's cap below available research and compares the saved license IDs, technology levels, and sales after reload.

Use `-Year 2000` or `-Year 2010` to repeat the lifecycle in a later market. When every public Computer OS supports 3D, Assembly still ships with the feature off and no licenses. The logs record rival releases, compositor OS compatibility, and license cap mismatches before and after reload. A 1980 start checks the Video Editor lockout. All four starts use the Enterprise Edition data pack, Database Market, and the 2D Editor, Audio Tool, and 3D Editor extensions.

Pass `-ReplayVideoSave` with the path to an existing Video Editor pilot save and its original 2000 or 2010 `-Year`. The runner loads the input read-only, checks the repaired rival caps, submits valid and over-cap updates to each specialization, and saves and reloads a separate copy. It logs any missing supplier records and checks that bug fixes still work for those releases.

## Backup Software pilot

```powershell
& './Source/Testing/Software Pilot/Run-SoftwarePilot.ps1' -Year 1980 -Backup
& './Source/Testing/Software Pilot/Run-SoftwarePilot.ps1' -Year 1990 -Backup
```

The 1980 pilot ships Local Backup on a Computer OS without Network and checks that Network Backup is unavailable. The 1990 pilot ships both builds and exercises the compatible and incompatible OS choices in native player and rival design. Both runs check the platform, features, license-free toolchain, and sales after reload, then advance the market if needed to confirm a rival release in that era.

## Desktop Accounting Software pilot

Run the Enterprise Edition data package from a 1980 start.

```powershell
& './Source/Testing/Software Pilot/Run-SoftwarePilot.ps1' -Year 1980 -Accounting
```

The scenario verifies that a rival already sells Accounting Software and the desktop product has seven selectable features. It creates a billing build and a reconciliation and reporting build with comparable feature budgets, ships both through the native work stages, and records six months of paid sales. A fresh game process verifies the selected features, computer OS, sales, and local toolchain after reload.

## Database Software and shared accounting pilot

```powershell
& './Source/Testing/Software Pilot/Run-SoftwarePilot.ps1' -Year 1980 -Database
& './Source/Testing/Software Pilot/Run-SoftwarePilot.ps1' -Year 1990 -Database
& './Source/Testing/Software Pilot/Run-SoftwarePilot.ps1' -Year 2000 -Database
```

The database pilot builds and loads the Database Market code mod in the isolated game copy. It needs ModFramework in the original game's `Software Inc_Data/Managed` directory as a build and runtime input. [Database Market build and installation](../../DLLMods/Enterprise%20Edition%20Database%20Market/README.md)

The 1980 run ships a Desktop Database and checks that Server Database, Shared ledger, and Network support for Computer OS are still locked. Later runs require the first Network-capable Computer OS and first rival Server Database to ship in 1985 or 1986, and record how many months passed after the 1985 unlock. They use the native tool picker to check that a server database enables Shared ledger and that a desktop database cannot support it. They check live rival projects and releases for valid server licenses and exercise rival feature generation with a desktop-only supplier. The player ships both database categories and a shared accounting product with Role permissions and Audit trail, and the pilot checks the features, license, and sales after reload.

## Inventory Software pilot

```powershell
& './Source/Testing/Software Pilot/Run-SoftwarePilot.ps1' -Year 1980 -Inventory
& './Source/Testing/Software Pilot/Run-SoftwarePilot.ps1' -Year 1990 -Inventory
```

The 1980 run ships the Purchasing and Fulfillment builds at comparable scope. It checks their target audiences, features, and sales, and verifies that Shared Warehouse is locked. The 1990 run checks the native tool picker and rival design logic with both database categories. It ships a warehouse build with Stock reservations and Warehouse transfers and compares the server license and sales after reload. It then advances the reloaded market to verify that a rival ships Shared Warehouse with a server license. The runner loads the same Database Market code mod used by the database pilot.

## Contact Management pilot

```powershell
& './Source/Testing/Software Pilot/Run-SoftwarePilot.ps1' -Year 1980 -Contacts
& './Source/Testing/Software Pilot/Run-SoftwarePilot.ps1' -Year 1990 -Contacts
```

The 1980 run ships the Follow-up and Mailing builds at comparable effort and verifies they have separate audiences and local toolchains. The 1990 run checks that each Shared Contacts option can be selected independently. It checks both the player tool picker and rival design logic with both database categories, verifies the player's server license after reload, and advances the reloaded market until a rival ships a server-backed release. Both runs load the Database Market code mod in the isolated game copy.

## Business Reporting pilot

```powershell
& './Source/Testing/Software Pilot/Run-SoftwarePilot.ps1' -Year 1980 -Reporting
& './Source/Testing/Software Pilot/Run-SoftwarePilot.ps1' -Year 1990 -Reporting
```

The 1980 run ships Month-end Review and Stock Review, checks their audiences and file-based toolchains, and verifies that Inventory movement export is in the required Stock records group. The 1990 run checks that Scheduled snapshots and Shared report templates are independently selectable. It tests both database categories in the native player and rival design paths, verifies the player's server license after reload, and advances the reloaded market through a rival release. Both runs use the isolated game copy with the Database Market code mod.

## Logistics Software pilot

```powershell
& './Source/Testing/Software Pilot/Run-SoftwarePilot.ps1' -Year 1980 -Logistics
& './Source/Testing/Software Pilot/Run-SoftwarePilot.ps1' -Year 1990 -Logistics
```

The 1980 run ships the dispatch and route planning builds. Both years check the manifest handoff in the Inventory and shipment register definitions and fulfill a vanilla Logistics Application contract through the contract board. The 1990 contract exercises the stock Database management feature. The 1990 retail run checks the player picker and rival design logic against Desktop and Server Databases, verifies the saved server license, and advances the reloaded market through a rival Shared Dispatch release. Both runs use the isolated game copy with the Database Market code mod.

## Version Control Software pilot

```powershell
& './Source/Testing/Software Pilot/Run-SoftwarePilot.ps1' -Year 1980 -VersionControl
& './Source/Testing/Software Pilot/Run-SoftwarePilot.ps1' -Year 1990 -VersionControl
```

The 1980 run ships Local Revision Control and a basic IDE developed using a stock SCM server. The 1990 run allows native rival suppliers time to release Team Repository, then checks the IDE's compiler and repository licenses in the player picker and rival design logic. Both checks reject a local revision control tool for Repository integration and preserve the compiler license. The pilot verifies the player's licenses after reload and follows the reloaded market through a rival IDE release with both integrations.

## Build Automation pilot

```powershell
& './Source/Testing/Software Pilot/Run-SoftwarePilot.ps1' -Year 1980 -BuildAutomation
& './Source/Testing/Software Pilot/Run-SoftwarePilot.ps1' -Year 1990 -BuildAutomation
```

The 1980 run ships Local Build Runner and checks that local builds need no licensed tools. The 1990 run waits for a native Team Repository supplier and exercises the Team Build Server's required license through the player design window and rival design logic. The player also ships an IDE with both existing licenses. After reload, the pilot checks the licenses and follows the market through rival Team Build Server and dual-license IDE releases.

## Software Testing pilot

```powershell
& './Source/Testing/Software Pilot/Run-SoftwarePilot.ps1' -Year 1980 -SoftwareTesting
& './Source/Testing/Software Pilot/Run-SoftwarePilot.ps1' -Year 1990 -SoftwareTesting
```

The 1980 run ships a license-free Local Test Runner. The 1990 start gives rivals up to twelve simulated months to supply Team Build Server, then checks the player and rival tool selections with both build categories. If the test market has no active Local Build Runner, the isolated pilot uses the game's release code to supply one as the incompatible candidate. It ships Team Test Server and a dual-license IDE, verifies their licenses after reload, and follows the market through a rival release of each.

## Framework SDK pilot

```powershell
& './Source/Testing/Software Pilot/Run-SoftwarePilot.ps1' -Year 1980 -FrameworkSdk
```

The pilot checks the required language picker, ships Systems SDK with a Systems language, and creates a native framework with a Desktop Application SDK licensed to an Application language. It compares two further Desktop Application SDK releases with the same license, features, OS targets, and System technology. One reuses the framework. The run records the game's development estimates and checks both releases and the framework link after reload.

Both rival categories are checked at the 1980 start, after six months of sales, and after reloading. The pilot also sends an above-cap proposal through the game's update method in each category and tests the load fixup for an older above-cap release.

## Run files

The runner uses its own game copy under `Resources/Research/software-pilot/.game`. Each invocation keeps its inputs, `save.log`, `reload.log`, and the test save under `Resources/Research/software-pilot/runs/`. The launcher returns a failure if a phase times out, exits with an error, or omits its pass marker. The original installed game is a read-only input. The launcher restores the assembly in the test copy after the run.
