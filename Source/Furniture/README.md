# Enterprise Edition office furniture

Tested with Software Inc. Beta 1.8.42. The furniture package is `Enterprise Edition Office` in this directory. It loads from the game's `Furniture` directory. The `Enterprise Edition Office Power` companion lives under `Source/DLLMods` and goes in the game's `DLLMods` directory. Enable it for vanilla desktop images, vanilla CRT glass, the Aqua All-in-One's translucent shell, and the full modular computer power. The furniture package has its own fallback materials and desktop images.

| Item | Vanilla base | Placement |
| --- | --- | --- |
| Starter Computer | Old Computer | Six styles share one desk snap and one normal PC accessory slot |
| 90s Office Computer | 90s Computer | Beige Desktop, Beige Minitower, Graphite Workstation, and Aqua All-in-One each have a CRT, keyboard, mouse, and one normal PC accessory slot |
| Pedestal Desk | Desk | One chair and the standard Desk's surface and snap layout |
| Bench Desk | Modern Desk | Two workstation positions with the Modern Desk's chair and surface anchors |
| 2000 Office Tower | Modern Computer | Snaps to a desk and provides individual monitor, keyboard, mouse, and PC accessory slots |
| RGB Mesh Tower | RGB Computer | Snaps to a desk and provides slots for a modular monitor, keyboard, mouse, and one normal PC accessory |
| 2030 Office Computer | HoloComputer | Three case styles share four modular attachment slots |
| Rotary Desk Phone, Push-Button Desk Phone | Phone | Fit the standard PC accessory slot |
| Printing Calculator, Pocket Calculator | Calculator | Fit the standard PC accessory slot |
| Wire Inbox | Inbox | Fits the standard PC accessory slot |

Both desks are available from the start. They keep their vanilla purchase prices, environmental values, and snap layouts.

Starter Computer offers the Early Terminal, Compact All-in-One, Late-’80s Upright PC, Boxy Terminal, Horizontal Office PC, and Keyboard Wedge. All six styles are available from 1980 and retain the Old Computer's price, age curve, wattage, and wear. Existing Early Terminal placements use the original housing by default.

The four ’90s styles share the 1990 unlock and the vanilla ’90s Computer's stats. Existing placements default to the Beige Desktop. The Graphite Workstation has fixed graphite accents around the CRT and on the front fascia. The Aqua All-in-One has a fixed aqua shell and paintable front fascia, drive trim, and keyboard deck.

The left-hand pane offers the computer case and peripheral styles during placement. The default style comes from `Replacements`. Each `AltStyles` preset provides paint colors and a `Replacement1` key from `replacements.tyd`.

All 18 office items use the native color picker. Their default colors follow the authored finishes. The paint atlas keeps drawer hardware, keycaps, controls, cords, rubber feet, and paper in their authored colors.

| Furniture | Paint controls |
| --- | --- |
| Pedestal Desk and Bench Desk | Worktop, Frame |
| Starter Computer and 90s Office Computer styles | Case, Trim |
| 2000 and RGB towers | Case, Front Panel |
| 2030 Office Computer | Case, Trim |
| 2000 and RGB monitors | Bezel, Stand |
| 2000 and RGB keyboards and mice | Shell |
| Phones and calculators | Shell |
| Wire Inbox | Tray |

The Office Power companion restores the authored finish on older placements of the items that gained paint controls in the full color pass. New paint selections travel with saves and blueprints. The RGB lighting keeps its original cyan and violet color scheme.

The CRTs use the game's reflective screen material when powered off. Their screen meshes use curved shading normals to produce a small highlight as the light or camera angle changes. The companion references the installed materials and maps the landscape displays to the corresponding part of the game's atlas at runtime. The portrait LCD has original code-window artwork laid out for its 3:4 panel. The 2000 LCDs have matte off screens. The CRT, LCD, and RGB screens follow the tower's power state, as do the RGB fan rings, keyboard strip and mouse light.

The five accessories are available from the start and inherit their vanilla family's price and bonuses. They share the normal one-accessory limit and work with the furniture package alone.

## Modular workstations

Place the tower on a desk and attach any unlocked modular monitor, keyboard, and mouse directly to it. All three tower generations accept 2000 and RGB peripherals. The dedicated slots can be filled in any order. A calculator or other normal PC accessory uses the fourth slot. Use the tower's Replace Furniture action to change generations and keep the snapped peripherals.

The 2000 Office Tower offers the original curved-front case, Slim Tower, Black Workstation, Beige Bay Tower, and Aluminum Tower. Each style swaps the case and its power indicator using the same mount, peripheral slots, and power split.

The RGB Mesh Tower offers its original two-fan mesh case, the Solid-Front Office Tower with a white power light, the Low Cube with one illuminated intake, the Glass-Sided Showcase with visible internal components, the tall Angular Full Tower with an amber light, and the Perforated Aluminum Tower with rounded carry rails. The six styles share the 2015 unlock and use the same modular peripherals and power split. The Office Power companion sets the showcase glass's render order.

The 2030 Office Computer offers the Low Aluminum Desktop, the Slim Upright, and the Sculpted Workstation with rounded side panels and a recessed cooling channel. All three share the HoloComputer's 2030 unlock and match its stats with a full peripheral set. The Office Power companion hides the stock hologram from the furniture catalog when the replacement is available. Existing HoloComputer placements still load.

The 2000 Office Monitor offers the silver 4:3 LCD, beige flat-face 4:3 CRT, aluminum 16:10 widescreen LCD, and graphite 3:4 portrait LCD. Each swaps the housing, panel, and power indicator. All four use the same slot and stats on all five towers.

The RGB Widescreen Monitor offers the original flat panel with an angular stand, a curved 21:9 ultrawide with a broad base, a silver reference display with a hinged stand and vented back, and a graphite studio monitor with a wraparound glare hood. All four use the same 2015 unlock and fit every modular tower generation. The Office Power companion applies the installed RGB desktop to each panel.

The RGB Compact Keyboard offers the original tenkeyless layout, a full-size mechanical board with a numpad and volume knob, a two-piece ergonomic split with angled halves and thumb keys, and a compact 65% mechanical board with a red Esc key and integrated arrows. All four use the same keyboard slot and stats across the modular tower generations. Both halves of the split keyboard place together.

The RGB Mouse offers the original angular mouse, a pale rounded mouse with open hexagonal vents, a low aluminum trackpad with a frosted surface, and a wide MMO mouse with a thumb shelf and button bank. All four use the same mouse slot and stats across the modular tower generations.

The 2000 Office Keyboard offers the original full-size office keyboard, a graphite split ergonomic board with a wrist rest, a thin aluminum board with pale keycaps, and a black compact office board with a red pointing stick and three buttons below the spacebar. All four use the same slot and stats.

The 2000 Office Mouse offers the original silver wired mouse, a graphite desktop trackball with a burgundy ball, an upright ergonomic mouse with a thumb shelf, and a frosted oval mouse with a continuous graphite click surface. All four use the same slot and stats. The Office Power companion sets the translucent rim's render order alongside the Aqua All-in-One shell.

| Part | Share of vanilla power | Wattage |
| --- | ---: | ---: |
| Tower | 70% | 650 W |
| Monitor | 15% | 145 W |
| Keyboard | 10% | 3 W |
| Mouse | 5% | 2 W |
| Total | 100% | 800 W |

Each complete set matches its tower's vanilla tier for productivity and power at the same age. The towers inherit their vanilla wear and decline schedules. Peripherals keep their contribution after their catalog unlock year and follow normal furniture condition rules. Each tower purchase covers all four pieces and follows vanilla computer pricing. Each peripheral costs $0 and turns on and off with the tower. Removing a part subtracts its power share, and reattaching it restores the share.

The 2035 workspace playtest used Replace Furniture in both directions between the 2000 and RGB towers. The same peripherals stayed snapped, including the painted 2000 trackball on the RGB tower. The mixed workstations survived a rotated blueprint copy and a save reload. Both matched their tower's vanilla power, price, and productivity at that date.

## Model edits

The editable scenes are under `Source/OfficeModelDrafts`. After exporting updated meshes from Blender, run `sync_furniture_meshes.py` in that folder to refresh the game meshes and textures. The sync converts Blender's OBJ handedness to the game's coordinates and preserves the palette swatches and screen texture mapping.
