# Early Sports and Home Console Pilot

The 1980 test fixture extends the stock Sports and Console categories. Sports gets ten prototype choices alongside the stock catalog. The console starts with a cartridge interface, one wired controller connection, standard 2D, and basic audio. It can add a second port and persistent saves independently. Graphics and audio upgrades are outside these two scenarios. The stock Joystick is still a separate peripheral. Sports keeps the stock art and audio tool dependencies.

## Staging

Run from the repository root in PowerShell 7. With no scenario argument, the runner copies the fixture to a new run directory, compiles the probe against the installed game, and resolves the test hooks in memory.

```powershell
& './Source/Testing/Sports Pilot/Run-SportsPilot.ps1'
```

The stage command leaves the installed game and the other software pilot alone. It creates no game copy and starts no game process. The runner uses the workspace's installed Software Inc., .NET SDK, and ILSpy Mono.Cecil paths. Use `-GamePath` or `-CecilPath` for different installations.

## Compatibility and console costs

After the other software testing is cleared, run this fresh 1980 scenario.

```powershell
& './Source/Testing/Sports Pilot/Run-SportsPilot.ps1' -Scenario Compatibility
```

The scenario seeds four released console models with controlled installed bases. It tests the native design window's platform picker and changes a selected feature after choosing a target.

| Sports build | PC | Base console | Two ports | Saves | Both |
| --- | --- | --- | --- | --- | --- |
| Solo arcade with knockout cups | Yes | Yes | Yes | Yes | Yes |
| Couch arcade | Yes | | Yes | | Yes |
| Match-focused sim | Yes | Yes | Yes | Yes | Yes |
| Season sim | Yes | | | Yes | Yes |
| Local two-player and season mode | Yes | | | | Yes |

The native manufacturing calculation must show the second socket and storage only on the designs that selected them. The initial printed component costs are $50, $54, $58, and $62. The base amount and upgrade prices are pilot values. This test exercises the recipe and its cost calculation. Factory throughput, controller purchases, and demand for the consoles themselves need a separate playtest.

## Sports release and sales

```powershell
& './Source/Testing/Sports Pilot/Run-SportsPilot.ps1' -Scenario Market
```

This scenario develops a couch arcade release and a season sim for PC, then repeats them for the two-port console and the save-capable console respectively. Each build selects three options totaling nine nominal development-time units beyond the game core. The scenarios assume a PC with suitable local inputs and persistent storage. The console models begin with the same installed user count as the selected PC. The runner uses the normal work and release methods with accelerated development, equal starting awareness and stock, and six monthly sales passes. It records development effort, quality, price, reach, units sold, and active users. Use the results to compare the builds at comparable scope and starting reach.

Use the full console for both builds to compare head-to-head sales on one PC and one console.

```powershell
& './Source/Testing/Sports Pilot/Run-SportsPilot.ps1' -Scenario Market -SharedConsole
```

The scenario checks which consoles each released PC game can port to. A second game process reloads the save and repeats the release, manufacturing, and port eligibility checks. Both profiles compete in the stock Sports market. This run does not model separate arcade and sim audience demand.

## Compare both setups from one save

```powershell
& './Source/Testing/Sports Pilot/Run-SportsPilot.ps1' -Scenario CompareMarket
```

This saves one 1980 market with all four console models before developing any Sports releases. Each branch loads the same save and starts with the same market and main-thread random seeds. The split branch uses the two-port console for arcade and the save console for sim. The shared branch uses the full console for both. Both branches keep the same PC and run the same six-month sales procedure. The runner checks that the baseline file and starting platform IDs and user counts match, reloads both final saves, and archives all three saves and logs.

Use `-MatchedConsoles` to compare two identical full consoles in a fresh 1980 market. Supply `-BaselineSave` with an archived baseline to run the same comparison in that market. The runner adds a copy of the original full console to the baseline and gives it the same starting software catalog. It verifies the pair's hardware, technology, price, installed base, release state, and market ratings. Arcade stays on the original full console in both branches. Season sim launches on the copy in the split branch and on the original in the shared branch.

## Arcade and sim sequels

```powershell
& './Source/Testing/Sports Pilot/Run-SportsPilot.ps1' -Scenario SequelMarket -BaselineSave $archivedSharedSave
```

Set `$archivedSharedSave` to the path of a 1980 shared-console save produced by the six-month market test. The control keeps selling both originals. The sequel branch adds Local co-op and Custom cups to arcade and Multi-season careers and Player development to sim through the native sequel workflow. Both originals and both sequels use the full console. The originals retain their old prices and the sequels cost 20% more. Each tracked title starts the six-month sales window with 100,000 physical copies. The runner reloads both outputs and checks the products and sales records. Compare sales and recorded product cash flow during the six-month window by subtracting the originals' starting totals. The scenario accelerates development and supplies stock directly, so these figures do not include the ordinary costs of developing or stocking a sequel.

Add `-CompareStandalone` to compare native sequels against fresh IPs with the same designs. Both branches keep the originals on sale and launch both new builds on the full console. The runner matches the new builds' release date, price, launch awareness, stock, feature selection, technology, and audience targeting. The native game determines development effort and launch quality in each branch.

## Port arcade and season sim to the enhanced 2D console

```powershell
& './Source/Testing/Sports Pilot/Run-SportsPilot.ps1' -Scenario PortMarket -BaselineSave $archivedSharedSave
```

The pilot loads the archived 1980 shared-console save and adds a distinct console with two controller ports, persistent saves, and an enhanced 2D chipset. The chipset adds $12 to the prototype's printed parts cost. The model starts with the same installed audience as the early console. Both six-month branches load that derived save. One keeps the originals on the early model and the other ports both games through the native platform picker and work system. The original releases keep their early console support, price, and feature set. Both branches stock 250,000 copies of each game at the start and verify availability during each monthly sales pass. The port adds platform support to the existing product, so its sales and cash flow are recorded across platforms. This measures what adding support does to the studio's total, with hardware adoption and port completion dates controlled by the test.

Add `-EstablishedRivals` and point `-BaselineSave` at the archived Port Baseline save to give two existing paid AI Sports games support for the enhanced console. The runner selects compatible games by active users and carries over their sales histories and existing platform support. It creates one new baseline containing both rivals, then compares the early-only and ported branches at the same prices and stock levels.

## Compare the arcade port with a new enhanced game

```powershell
& './Source/Testing/Sports Pilot/Run-SportsPilot.ps1' -Scenario EnhancedReleaseMarket -BaselineSave $archivedRivalsSave
```

Use the Port Baseline save with the two established rivals. Both branches preserve the early arcade and season sim releases. One ports arcade and the other ships a new standalone arcade game with the same options plus Animated players and crowds. The native launch picker requires the enhanced hardware for the new feature. The port retains the old title's awareness. The new game gets the pilot's standard 0.20 starting awareness. Both options match the original arcade price. Every tracked title starts with 250,000 physical copies, and the simulation verifies stock after each monthly pass. Compare the whole arcade line, including both titles in the new-release branch, over six months. Development work is accelerated and its wages, marketing, and stocking expenses are outside the test.

Add `-MatchArcadeAwareness` to start the enhanced game at the original arcade title's saved awareness. The runner then verifies that both arcade options match on starting awareness as well as price and stock.

## Isolation

The scenario commands use a dedicated game copy under `Resources/Research/sports-pilot/.game` and the installed game as a read-only reference. The test hooks are temporary and only run in that copy. Inputs, logs, and the Market save stay in `Resources/Research/sports-pilot/runs/`. The pilot lives under `Source/Testing` for use with this runner.
