# Enterprise Edition Award Styles

When you place an earned award, choose Vanilla, Laurel Medallion, or Faceted Column. The medallion pairs a raised laurel rim with a walnut plinth. The column pairs a raked metal or glass body with a graphite plinth. Both have distinct emblems for Best Employer, Best Product, Best Designer, and Most Profitable.

The display attaches to the game's original trophy. The trophy handles the year, recipient, tier finish, tabletop snap, room bonus, age decay, and sell value.

Copy `Source/Furniture/Enterprise Edition Awards` into the game's `Furniture` directory. Build the code mod with PowerShell 7, a .NET SDK, and the game's installed ModFramework runtime. Pass the destination DLL path to `Build-AwardStyles.ps1`, put the DLL in `DLLMods/Enterprise Edition Award Styles`, and enable it under Code Mods before opening a company.

Edit the original models in `Source/StaffModelDrafts/Award Styles Drafts.blend`. Run `build_award_styles.py` there with Blender 4.2 to regenerate the eight award bodies, the two plinths, and the thumbnails.
