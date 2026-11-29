# Enterprise Edition Kitchen Animations

Build the companion with `Build-KitchenAnimations.ps1`, using the game install as `-GamePath` and a DLL filename as `-OutputPath`. Put the DLL in the game's `DLLMods/Enterprise Edition Kitchen Animations` directory and the furniture package in `Furniture`. Enable Kitchen Animations at the main menu before opening a save. The companion uses the installed game's original full-size fridge and mini-fridge clips. The furniture package includes original meshes and art. The range uses the stock Stove component and requires no companion for cooking.

The companion is built against the installed game because the in-game source compiler lacks the Unity animation module reference.

For mesh edits, run `build_kitchen_drafts.py` in Blender 4.2 from `Source/KitchenModelDrafts`. The Blender file includes an editable scene for each fridge and range style. The builder exports the cabinet and hinged fridge door separately, plus the range and its burners. The door is exported relative to the shared stock hinge so later fridge styles can use the same animation.
