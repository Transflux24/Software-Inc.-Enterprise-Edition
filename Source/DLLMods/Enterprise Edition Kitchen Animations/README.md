# Enterprise Edition Kitchen Animations

Install Enterprise Edition Kitchen Animations as a game-compiled source mod. For a local test, place both .cs files together in a folder with the same name under DLLMods. Install Enterprise Edition Kitchens in Furniture and enable the companion before opening a save.

The full-size and mini-fridge doors follow the game's furniture interactions. The companion moves each model's own hinge. The range uses the stock Stove component.

The companion also runs the Countertop Cooker. After taking a packed lunch from a mini fridge, an employee can heat it at a free cooker in the same room. All styles share one use slot and draw 1,000 W during heating. The employee keeps the original meal and can continue straight to eating when the cooker is unavailable.

For mesh edits, run `build_kitchen_drafts.py` in Blender 4.2 from `Source/KitchenModelDrafts`. The Blender file includes editable scenes for the kitchen styles. The builder exports fridge doors relative to the authored hinge. Cookers export their moving fronts separately for the microwave hinge, air fryer basket, and toaster oven drop-down door.
