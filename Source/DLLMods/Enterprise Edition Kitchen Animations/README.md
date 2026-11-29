# Enterprise Edition Kitchen Animations

Build the companion with `Build-KitchenAnimations.ps1`, using the game install as `-GamePath` and a DLL filename as `-OutputPath`. Put the DLL in the game's `DLLMods/Enterprise Edition Kitchen Animations` directory and the furniture package in `Furniture`. Enable Kitchen Animations at the main menu before opening a save. The companion uses the installed game's original full-size fridge and mini-fridge clips. The furniture package includes original meshes and art. The range uses the stock Stove component and requires no companion for cooking.

The companion is built against the installed game because the in-game source compiler lacks the Unity animation module reference.

The companion also runs the Countertop Cooker. After taking a packed lunch from a mini fridge, an employee can heat it at a free cooker in the same room. All styles share one use slot and draw 1,000 W during heating. The employee keeps the original meal and can continue straight to eating when the cooker is unavailable.

For mesh edits, run `build_kitchen_drafts.py` in Blender 4.2 from `Source/KitchenModelDrafts`. The Blender file includes editable scenes for the kitchen styles. The builder exports fridge doors relative to the shared stock hinge. Cookers export their moving fronts separately for the microwave hinge, air fryer basket, and toaster oven drop-down door.
