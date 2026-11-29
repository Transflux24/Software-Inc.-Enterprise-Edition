# Enterprise Edition Database Market

Enable this code mod alongside the Enterprise Edition Software data pack before creating a company. Server specialists target Network-capable Computer OS releases. Accounting, inventory, contact management, reporting, and logistics specialists can make the same choice for their first shared project once a server database is available under the game's licensing rules.

Shared Warehouse, Shared Contacts, Shared Reporting, and Shared Dispatch unlock in the 1990 calendar year along with their selectable features. They can use a compatible server licensed from an earlier year, and that server still caps the product’s Network technology.

Team Repository specialists also target Network-capable Computer OS releases. IDE specialists can make that choice for their first Repository integration project once a Team Repository is available. Repository integration and its options use the 1990 calendar unlock and retain their separate repository license and Network technology cap.

Team Build Server specialists target Network-capable Computer OS releases as well. The design window keeps its required repository picker available after an incompatible choice and blocks development until the selected tool is a Team Repository.

If no public Computer OS has shipped with Network after Server Database unlocks, the first eligible rival stock Computer OS already scheduled to release can include the stock Network feature. Its publisher must have access to the required technology. The regular simulation still schedules, releases, and sells the product.

Build the DLL with PowerShell 7 and a .NET SDK. The build uses the installed ModFramework runtime, tested with version 6.1.0. Run from the repository root.

```powershell
$output = '../Resources/Mods/Manual Installs/Local Mods/Enterprise Edition Database Market'
New-Item -ItemType Directory -Path $output -Force | Out-Null
& './Source/DLLMods/Enterprise Edition Database Market/Build-DatabaseMarket.ps1' `
    -OutputPath (Join-Path $output 'EnterpriseEdition.DatabaseMarket.dll')
```

Copy the output folder with the compiled DLL to the game's `DLLMods` directory, then enable Enterprise Edition Database Market under Code mods. Keep ModFramework installed in the game's `Software Inc_Data/Managed` directory. The build uses the existing runtime and keeps its files outside the project. Existing saves retain their original market history. [Software Inc. code modding](https://softwareinc.coredumping.com/wiki/index.php/Code_Modding) · [ModFramework](https://github.com/Dykke/modframework)
