# Project Direction

Enterprise Edition is a curated Software Inc. Steam Workshop collection built around MegaMod Data and MegaMod Core. MegaMod supplies the gameplay foundation. We author furniture and equipment, modular additions, and focused bridges for selected mods. Download the upstream mods from their authors.

## Package boundaries

| Package | Scope |
| --- | --- |
| Enterprise Edition Furniture | Placeable furnishings and equipment, including office computers, server housings, game tables, and art workstations. |
| Enterprise Edition Furniture - Code Addon | Logic for the furniture's ordinary use and furnishing options. This includes Office Power, cabinet runs, reflections, fridge doors, heating and security styles, and cooker behavior. |
| Enterprise Edition Characters - Code Mod | Character models and changes to character generation. |
| Enterprise Edition Animations - Code Mod | New employee actions, AI behavior, and animations for activities such as playing a game or using art equipment. Keep audio assets and logic that are specific to those activities with the activity. |
| Enterprise Edition Audio - Code Mod | Music Radio and audio features shared across the game. |
| Enterprise Edition Hardware | Original Hardware Designer models for existing MegaMod hardware products, such as PCs and consoles. Add the models to the relevant MegaMod categories and use their existing product unlocks, recipes, markets, and platform rules. |

These are the planned release packages. Existing source folders and in-game item IDs serve the current development builds. Keep IDs stable for saves and blueprints through package changes. Make ordinary placement and furniture use available without the Animations package where practical.

## Compatibility and release scope

- Name bridges and patches for the mods they connect, for example **MegaMod - Server Operations Bridge**. Keep each independent and write down its required items, tested versions, what it changes, and when players should start a new save.
- Start compatibility testing with MegaMod Data and Core enabled in a fresh company. Add one module at a time. Report the exact tested combination and distinguish configuration reads from in-game results.
- Prefer furniture and data packages or game-compiled source for Workshop distribution. Keep compiled DLL or full-access integrations in a separate manual-install track.
- Keep third-party mods in their original install or reference locations. Add only original work and material we have permission to modify and distribute. Ship from an explicit list of active packages.
- Keep the hardware product catalog on MegaMod. PapaGordon's Hardware Expansion and Console Expansion are retired comparison references. Extra models belong in Hardware Designer, inside the products players already select.
- Retire the standalone software and game progression, Database Market, Early Start, and their pilots from the active tree. Preserve working snapshots and supporting evidence under the workspace's Resources/Archive.
- Use the Steam collection for subscriptions. Keep GitHub Pages focused on Enterprise Edition’s packages, including setup, tested compatibility, and the furniture catalog. Name required mods and tested versions where they affect an Enterprise Edition feature.

## Furniture availability during playtesting

Make Enterprise Edition's non-computer furnishings available at game start. This includes desks, ordinary PC accessories, printers, copiers, boards, and decor. Clear any inherited unlock conditions on those mod items so a fresh company can place them. Computers and their required modular parts, such as towers, monitors, keyboards, and mice, follow their computer release tiers.

Keep the intended eras in the design notes as art references. Assign non-computer unlock conditions in a later progression pass after grouping compatible models into styles and deciding which entries should unlock together.
