# Enterprise Edition office furniture

Install the five Office folders below into the game's `Furniture` directory. Install them together for the complete Office lineup, including desks and accessories that use matching snap points. For a local upgrade, replace the previous all-in-one `Enterprise Edition Office` folder with the new one before adding the four other folders. All furniture IDs and style keys carry forward.

When rebuilding Office artwork or screen textures from source, put FFmpeg on your path. The export tools use Lanczos scaling to produce power-of-two textures while retaining the full image on the model.

| Folder | Contents |
| --- | --- |
| `Enterprise Edition Office` | Desks, tables, seating, storage, boards, and desk supplies |
| `Enterprise Edition Office Workstations` | Computers, laptops, modular peripherals, server housings, Slim Aluminum Keyboard, and the Desktop All-in-One printer |
| `Enterprise Edition Office Creative Workstations` | Drafting, storyboarding, animation, and music workstations and accessories |
| `Enterprise Edition Office Equipment` | Printers, copiers, phones, handheld electronics, calculators, and projection equipment |
| `Enterprise Edition Office Decor` | Artwork, lighting, plants, clocks, and acoustic panels |

The `Enterprise Edition Office Power` companion lives under `Source/DLLMods` and goes in the game's `DLLMods` directory. Enable it for vanilla desktop images, vanilla CRT glass, the Aqua All-in-One's translucent shell, the full modular computer power, and the vanilla server styles. The furniture packages have their own fallback materials and desktop images.

In Beta 2, enable Office Power and choose Upright Tabletop, Drive Tray, or Louvered Tower from the stock tabletop **Server** style picker. The tower rests on its side. All three fit the same chassis and leave its hardware face accessible. The installed product determines capacity. In 1.8.42 these styles appear on Small Server, Medium Server, and the floor-standing Tower Server respectively.

Both game versions offer the open-frame style on Server Rack and the double-width cabinet on Big Server Rack. The cases keep the stock placement rules and repair points.

All six desktop printers snap to desk and shelf surfaces. All five standing copiers, including the department model with a separate finisher cabinet, have front-facing standing use points. Both lines are available from game start as decorative office furnishings.

The overhead cart, portable projector, ceiling conference projector, ultra-short-throw projector, and pull-down screen are available from game start as decorative furnishings. The ultra-short-throw housing has tabletop and ceiling entries that share the same model. The screen mounts independently at adjustable wall heights.

| Item | Vanilla base | Placement |
| --- | --- | --- |
| Starter Computer | Old Computer | Six styles share one desk snap and one normal PC accessory slot |
| 90s Office Computer | 90s Computer | Beige Desktop, Beige Minitower, Graphite Workstation, and Aqua All-in-One each have a CRT, keyboard, mouse, and one normal PC accessory slot |
| 1995 Office Laptop | Laptop | Black Business Notebook, Beige Trackball Portable, and Color Clamshell Laptop share one style picker and one PC accessory slot each |
| 2000 Office Laptop | Laptop | Widescreen Desktop Replacement, Compact Netbook, and Silver Wedge Laptop share one style picker and one PC accessory slot each |
| RGB Office Laptop | Laptop | Business Ultrabook, Rear-Vent Mobile Workstation, and Flat Aluminum Pro Laptop share one style picker and one PC accessory slot each |
| 2030 Office Laptop | Laptop | Tall-Screen Ultrathin and Kickstand Convertible share one style picker and one PC accessory slot each |
| Pedestal Desk | Desk | Pedestal Desk, Cubicle Panel Desk, Writing Desk, and Crank-Frame Desk styles share one chair and the standard Desk's surface and snap layout |
| Bench Desk | Modern Desk | Bench Desk and Steel Loop Bench styles share the Modern Desk's two side workstations and center anchor |
| Tubular Sled Chair | Office Chair | Tubular Sled Chair, Molded Shell Chair, and Split-Back Mesh Chair styles share the standard chair anchor and the Office Chair's seating and repair points |
| Ribbed Executive Chair | Executive Chair | Keeps the Executive Chair's seating, repair, comfort, posture, and wear settings |
| Office Cubicle Wall | Cubicle Wall | Rounded Fabric Tackboard, Frosted-Glass Transom, and Recessed Rail Panel share the stock divider's build and navigation bounds |
| 2000 Office Tower | Modern Computer | Snaps to a desk and provides individual monitor, keyboard, mouse, and PC accessory slots |
| RGB Mesh Tower | RGB Computer | Snaps to a desk and provides slots for a modular monitor, keyboard, mouse, and one normal PC accessory |
| 2030 Office Computer | RGB Computer with a 2030 unlock | Three case styles share four modular attachment slots |
| 2030 Office Monitor | Calculator | Three display styles share one modular monitor slot |
| 2030 Office Keyboard | Calculator | Shortcut-Strip Keyboard, Left-Side Control Deck, and Ergonomic Keyboard share one modular keyboard slot |
| 2030 Office Mouse | Calculator | Low Wedge Mouse, Thumb Trackball, and Round Puck Mouse share one modular mouse slot |
| Rotary Desk Phone, Push-Button Desk Phone | Phone | Fit the standard PC accessory slot |
| Printing Calculator, Pocket Calculator | Calculator | Fit the standard PC accessory slot |
| Wire Inbox | Inbox | Fits the standard PC accessory slot |

Both desks are available from the start. They keep their vanilla purchase prices, environmental values, and snap layouts.

The Pedestal Desk styles cost $300 and use the same stock workstation anchors. The Tubular Sled Chair styles cost $150 and keep the stock Office Chair's comfort, posture setting, and wear. Choose a style in the placement picker or switch it after furnishing the workstation.

Both Bench Desk styles cost $150 and keep the Modern Desk's two side workstation positions and its separate center anchor. The Ribbed Executive Chair costs $400 and keeps the Executive Chair's stock comfort, neutral posture setting, and 120-month wear setting.

All Office Cubicle Wall styles cost $100, carry the stock 0.99 environment value, and use the vanilla Cubicle type for noise and nearby-coworker screening. They use the stock placement grid and expose Panel and Frame paint. Enable Office Power for the frosted pane's transparent render order.

Starter Computer offers the Early Terminal, Compact All-in-One, Late-’80s Upright PC, Boxy Terminal, Horizontal Office PC, and Keyboard Wedge. All six styles are available from 1980 and retain the Old Computer's price, age curve, wattage, and wear. Existing Early Terminal placements use the original housing by default.

The four ’90s styles share the 1990 unlock and the vanilla ’90s Computer's stats. Existing placements default to the Beige Desktop. The Graphite Workstation has fixed graphite accents around the CRT and on the front fascia. The Aqua All-in-One has a fixed aqua shell and paintable front fascia, drive trim, and keyboard deck.

The left-hand pane offers the computer case and peripheral styles during placement. The default style comes from `Replacements`. Each `AltStyles` preset provides paint colors and a `Replacement1` key from `replacements.tyd`.

The office items use the native color picker. Their default colors follow the authored finishes. The paint atlas keeps drawer hardware, keycaps, controls, cords, rubber feet, and paper in their authored colors.

| Furniture | Paint controls |
| --- | --- |
| Pedestal Desk styles and Bench Desk | Worktop, Frame |
| Tubular Sled Chair and Ribbed Executive Chair | Upholstery, Frame |
| Office Cubicle Wall | Panel, Frame |
| Starter Computer and 90s Office Computer styles | Case, Trim |
| 2000 and RGB towers | Case, Front Panel |
| 2030 Office Computer | Case, Trim |
| Modular monitors | Bezel, Stand |
| 2000 and RGB keyboards and mice | Shell |
| 2030 Office Keyboard | Shell, Controls |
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

The 2030 Office Monitor offers a stacked pair of screens on a shared column, a thin widescreen on an offset articulated arm, and a low widescreen on two short feet. All three fit every tower generation and have the same stats. The Office Power companion shows the installed vanilla TV presentation on the stacked display's upper panel and the vanilla code editor below. The original activity dashboard is available as a fallback.

The RGB Compact Keyboard offers the original tenkeyless layout, a full-size mechanical board with a numpad and volume knob, a two-piece ergonomic split with angled halves and thumb keys, and a compact 65% mechanical board with a red Esc key and integrated arrows. All four use the same keyboard slot and stats across the modular tower generations. Both halves of the split keyboard place together.

The 2030 Office Keyboard offers a shallow silver board with a full-width shortcut strip, an asymmetrical board with nine macro keys and two dials on the left, and a one-piece ergonomic board with tented key fields and integrated palm pads. All three fit every modular tower generation and contribute the standard keyboard stats.

The RGB Mouse offers the original angular mouse, a pale rounded mouse with open hexagonal vents, a low aluminum trackpad with a frosted surface, and a wide MMO mouse with a thumb shelf and button bank. All four use the same mouse slot and stats across the modular tower generations.

The 2030 Office Mouse offers a low wedge with a tapered shell, a thumb trackball with an offset amber ball, and a round aluminum puck mouse with a dark front click band. All three use the standard mouse slot and stats across the modular tower generations.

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

## Lounge games

The Foosball Table, Arcade Cabinet, Pinball Machine, and Air Hockey Table are decorative Breakroom furniture with separate style pickers. Foosball reserves standing space along the long sides. The arcade cabinet and pinball machine reserve space in front of the controls. Air hockey reserves space at both goals. The reserved areas stay walkable.

The Foosball Table offers walnut and blue laminate with square steel legs. The Arcade Cabinet offers woodgrain and a painted amber-and-teal cabinet with a wider marquee. Each pair shares its cabinet footprint, player positions, and animation pivots.

Edit `Source/LoungeModelDrafts/Lounge Game Drafts.blend` or rebuild it and the game assets with `build_lounge_games.py` in Blender 4.2. The eight `FoosballRod` parts translate and rotate around local Z in game. `FoosballBall`, `ArcadeCRT`, `ArcadeMarquee`, `ArcadeJoystick`, and the three `ArcadeButton` parts have separate transforms. `FoosballPlayerNear`, `FoosballPlayerFar`, and `ArcadePlayer` mark the standing positions for future animation.

The arcade marquees and both pinball designs use an original set of fictional glyphs. The Space-Race and Neon City pinball styles have separate backglass, playfield lamps, and score window parts for future lighting and sound. The white-and-blue air hockey table mounts its displays overhead. The low black table recesses the same two display parts into the end rails so each face can be animated independently of the puck and mallets. `PinballPlayer`, `AirHockeyPlayerNear`, and `AirHockeyPlayerFar` mark the standing positions.

## Model edits

Kitchen Base Cabinets, Overhead Cabinets, and Office Storage Cabinets support automatic straight runs through the [Cabinet Runs companion](../DLLMods/Enterprise%20Edition%20Cabinet%20Runs/README.md). Place matching cabinets on consecutive tiles and use **Select cabinet run** from the furniture context menu to move or duplicate them together.

The divider source scenes are in `Source/OfficeModelDrafts/Cubicle Wall Drafts.blend`. Run `build_cubicle_dividers.py` in Blender 4.2 to rebuild their game meshes and icons.

The workstation desk and chair models have editable scenes in `Source/OfficeModelDrafts/Workstation Furniture.blend`. The `build_workstation_furniture.py` script rebuilds their game meshes and icons in Blender 4.2.

The editable scenes are under `Source/OfficeModelDrafts`. After exporting updated meshes from Blender, run `sync_furniture_meshes.py` in that folder to refresh the game meshes and textures. The sync converts Blender's OBJ handedness to the game's coordinates and preserves the palette swatches and screen texture mapping.
