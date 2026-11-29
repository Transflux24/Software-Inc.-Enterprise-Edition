# Enterprise Edition Kitchen Animations

Install the source folder in the game's `DLLMods` directory alongside the Enterprise Edition Kitchens furniture package in `Furniture`. Enable Kitchen Animations at the main menu before opening a save. The companion binds the rounded fridge to the installed game's original open and close clips at runtime. The furniture package includes original meshes and art. The range uses the stock Stove component and requires no companion for cooking.

For mesh edits, run `build_kitchen_drafts.py` in Blender 4.2 from `Source/KitchenModelDrafts`. The Blender file includes the two editable scenes. The builder exports the cabinet and hinged fridge door separately, plus the range and its burners. The door is exported relative to the shared stock hinge so later fridge styles can use the same animation.
