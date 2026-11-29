# Enterprise Edition Database Market

Enable this code mod alongside the Enterprise Edition Software data pack before creating a company. Server specialists target Network-capable Computer OS releases. Accounting, inventory, contact management, reporting, and logistics specialists can make the same choice for their first shared project once a server database is available under the game's licensing rules.

Shared Warehouse, Shared Contacts, Shared Reporting, and Shared Dispatch unlock in the 1990 calendar year along with their selectable features. They can use a compatible server licensed from an earlier year, and that server still caps the product’s Network technology.

Network Backup also opens in 1990 and requires a Network-capable Computer OS. It needs no tool license. Rival backup specialists favor compatible OS releases for their first Network Backup project.

Team Repository specialists also target Network-capable Computer OS releases. IDE specialists can make that choice for their first Repository integration project once a Team Repository is available. Repository integration and its options use the 1990 calendar unlock and retain their separate repository license and Network technology cap.

Team Build Server and Team Test Server specialists target Network-capable Computer OS releases as well. The design window keeps each required tool picker available after an incompatible choice. Development requires a Team Repository for a Team Build Server or a Team Build Server for a Team Test Server.

The design window also keeps the required Programming Language picker available for Systems SDK and Desktop Application SDK. Both categories require a licensed language with System support, including when reusing a native framework.

Rival SDK releases record their selected language even when the game charged no license fees. Automatic System technology updates stay within that license's cap and still apply bug fixes. Loading an older save applies the cap to existing rival SDKs with a recorded language. If the record is missing, bug fixes continue and automatic System technology upgrades are blocked.

Rival Video Editors also record the selected tools when no license fee was paid. Updates and saved releases use separate caps for the licensed 2D Editor, Audio Tool, and 3D Editor. If an older save has a missing supplier record, that specialization keeps its saved technology and blocks automatic tech changes while bug fixes continue.

The market publishes the stock 1985 Network baseline when Server Database unlocks. If no suitable Computer OS launch is due, the rival scheduling code can bring forward a stock Computer OS project toward October 1985 with at least four months of development. The first eligible release can use the baseline Network feature. Rival Server Databases targeting compatible OS releases carry at least that baseline so their licenses can support Shared ledger. Later technology levels still come from normal research, and rivals develop and sell Server Database through the regular simulation.

The same rollout makes the stock 1985 3D baseline available to the first qualifying Computer OS. Rival 3D Editor projects target Computer OS releases that include 3D rendering. Their first releases can use the 1985 baseline when their target OSs support it. The data pack provides one dedicated supplier that competes in the stock 3D Editor market and supplies the game's 3D Graphics license.

Build the DLL with PowerShell 7 and a .NET SDK. The build uses the installed ModFramework runtime, tested with version 6.1.0. Run from the repository root.

```powershell
$output = '../Resources/Mods/Manual Installs/Local Mods/Enterprise Edition Database Market'
New-Item -ItemType Directory -Path $output -Force | Out-Null
& './Source/DLLMods/Enterprise Edition Database Market/Build-DatabaseMarket.ps1' `
    -OutputPath (Join-Path $output 'EnterpriseEdition.DatabaseMarket.dll')
```

Copy the output folder with the compiled DLL to the game's `DLLMods` directory, then enable Enterprise Edition Database Market under Code mods. Keep ModFramework installed in the game's `Software Inc_Data/Managed` directory. The build uses the existing runtime and keeps its files outside the project. Existing saves retain their original market history. [Software Inc. code modding](https://softwareinc.coredumping.com/wiki/index.php/Code_Modding) · [ModFramework](https://github.com/Dykke/modframework)
