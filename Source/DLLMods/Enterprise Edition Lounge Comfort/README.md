# Enterprise Edition Lounge Comfort

Build with `Build-LoungeComfort.ps1`, passing the game directory as `-GamePath` and the target DLL as `-OutputPath`. Place the DLL in the game's `DLLMods/Enterprise Edition Lounge Comfort` directory and install `Enterprise Edition Lounges` in `Furniture`. Enable Lounge Comfort in the main menu before opening a save.

The furniture loader caps inherited comfort at 1.0. Lounge Comfort reads the vanilla Leather Couch's 1.25 comfort and the Modern Couch's 1.5 comfort. It applies each tier's value to its corresponding catalog entry and placed sofas.
