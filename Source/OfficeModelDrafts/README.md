# Office model drafts

Open `Office Server Drafts.blend` for all five server housings. Run `build_server_drafts.py` with Blender 4.2 to regenerate their meshes, style icons, and shared paint textures.

Open `Office Printing Drafts.blend` for the office printers and copiers. Run `build_office_printing.py` with Blender 4.2 to regenerate their meshes and catalog icons.

Open `Office Projection Drafts.blend` for the overhead, tabletop, and ceiling projectors and the pull-down screen. Run `build_office_projectors.py` with Blender 4.2 to regenerate their meshes and catalog icons.

Open `Office Model Drafts.blend` in Blender 4.2 or later. `00 Office Overview` shows the two furnished desks at the same scale. `01 Modular Setup` shows the four 2000 pieces assembled. `09 Computer Era Comparison` shows the ’90s, 2000, and RGB setups together. The ’90s computer is editable in scene `10`. Scene `11` shows the RGB assembly, and scenes `12`–`15` contain its individual pieces.

`16 Desk Accessory Review` shows the rotary phone, push-button phone, printing calculator, pocket calculator, and wire inbox together. Edit them individually in scenes `17`–`21`.

`22 Starter Computer Comparison` shows all six starter styles together. Edit the compact all-in-one, late-’80s upright PC, boxy terminal, horizontal office PC, and keyboard wedge in scenes `23`–`27`. The six styles share the CRT and power indicator objects.

`28 90s Style Comparison` shows all four ’90s styles. Edit the Beige Minitower, Graphite Workstation, and Aqua All-in-One in scenes `29`–`31`. All four use the same CRT and LED meshes. The Aqua All-in-One exports its translucent rear shell separately from the opaque housing.

`32 2000 Tower Comparison` shows all five towers with the same peripherals. Edit the Slim Tower, Black Workstation, Beige Bay Tower, and Aluminum Tower in scenes `33`–`36`.

`37 2000 Monitor Comparison` shows the four monitor styles on assembled workstations. Edit the Flat CRT, Aluminum Widescreen, and Portrait LCD in scenes `38`–`40`.

`41 2000 Keyboard Comparison` shows the four wired keyboard styles. Edit the Split Ergonomic, Thin Aluminum, and Compact Office keyboards in scenes `42`–`44`.

`45 2000 Mouse Comparison` shows the four pointing devices. Edit the Desktop Trackball, Vertical Ergonomic Mouse, and Frosted Oval Mouse in scenes `46`–`48`. The oval mouse exports its translucent rim separately from its graphite body.

`49 RGB Tower Comparison` shows the Mesh, Solid-Front Office, Low Cube, Glass-Sided Showcase, Angular Full Tower, and Perforated Aluminum Tower with the same peripherals. Edit the variants in scenes `50`–`54`. The showcase exports its front and left smoked panes separately from its chassis and lights. Its motherboard tray sits on the right when viewed from the front.

`55 RGB Monitor Comparison` shows the flat widescreen, curved ultrawide, silver reference display, and hooded studio monitor on assembled workstations. Edit the three alternatives in scenes `56`–`58`.

`59 RGB Keyboard Comparison` shows the tenkeyless, full-size mechanical, two-piece split, and compact 65% mechanical layouts. Edit the three alternatives in scenes `60`–`62`.

`63 RGB Mouse Comparison` shows the angular mouse, honeycomb mouse, aluminum trackpad, and MMO mouse. Edit the alternatives in scenes `64`–`66`.

`67 2030 Tower Comparison` shows the Low Aluminum Desktop, Slim Upright, and Sculpted Workstation on assembled workstations. Edit the three cases in scenes `68`–`70`.

`71 2030 Monitor Comparison` shows the Stacked Dual Display, Arm-Mounted Widescreen, and Low Twin-Foot Display on assembled workstations. Edit the displays in scenes `72`–`74`.

`75 2030 Keyboard Comparison` shows the Shortcut-Strip Keyboard, Left-Side Control Deck, and Ergonomic Keyboard. Edit the keyboards in scenes `76`–`78`.

`79 2030 Mouse Comparison` shows the Low Wedge Mouse, Thumb Trackball, and Round Puck Mouse. Edit them in scenes `80`–`82`.

`83 1995 Laptop Comparison` shows the Black Business Notebook, Beige Trackball Portable, and Color Clamshell Laptop. Edit them in scenes `84`–`86`. They share a recessed 4:3 LCD. The clamshell exports its translucent rim separately from its paintable case and trim.

`87 2000 Laptop Comparison` shows the Widescreen Desktop Replacement, Compact Netbook, and Silver Wedge Laptop. Edit them in scenes `88`–`90`. Each has its own 16:10 LCD mesh.

`91 RGB Laptop Comparison` shows the Business Ultrabook, Rear-Vent Mobile Workstation, and Flat Aluminum Pro Laptop. Edit them in scenes `92`–`94`. The Windows-inspired laptops use 16:9 LCD meshes. The aluminum laptop has a taller 16:10 LCD with a camera notch. The workstation's powered overlay includes its rear accent strip.

`97 2030 Laptop Comparison` shows the Tall-Screen Ultrathin and Kickstand Convertible. Edit them in scenes `95` and `96`. The convertible's keyboard cover and kickstand are modeled in their open typing position.

| Draft | Visual details | Vanilla size reference |
| --- | --- | --- |
| Early terminal | Warm ivory CRT housing, green display and built-in keyboard | Fits the regular Desk |
| Compact all-in-one | Upright case with a floppy slot, separate keyboard, and single-button mouse | Fits the regular Desk |
| Late-’80s upright PC | Full-depth CRT on a stand, narrow case with dual floppy drives, and extended keyboard | Fits the regular Desk |
| Boxy terminal | Broad CRT cabinet with a dark fascia and a separate wired keyboard | Fits the regular Desk |
| Horizontal office PC | CRT stacked on a low chassis with two floppy drives and a separate keyboard | Fits the regular Desk |
| Keyboard wedge | Sloped case with an integrated keyboard, separate CRT, and external floppy drive | Fits the regular Desk |
| ’90s beige desktop | Stacked horizontal drive case and curved CRT with a beige keyboard and ball mouse | Fits the regular Desk |
| ’90s beige minitower | Slim tower with stacked drive bays, separate CRT, and a rounded compact keyboard with a dedicated arrow cluster | Fits the regular Desk |
| ’90s graphite workstation | Wide graphite chassis, broad CRT bezel with side grilles, and a keyboard with a wrist rest and dark ball mouse | Fits the regular Desk |
| ’90s aqua all-in-one | Rounded translucent CRT enclosure with a carry handle, optical slot, rimmed keyboard, and wired puck mouse | Fits the regular Desk |
| Modular 2000 setup | Graphite tower with drive bays, silver 4:3 LCD, full-size keyboard and wired mouse | Fits the Modern Desk |
| Modular RGB setup | Mesh-front tower with two lit fans, thin matte widescreen, compact keyboard and mouse | Fits the regular or Modern Desk |
| Pedestal desk | Oak laminate top, three-drawer left pedestal and open metal frame on the right | Desk, 1.598 × 0.798 |
| Bench desk | Off-white top with cable grommets, splayed steel legs and a rear cable tray | Modern Desk, 1.980 × 0.998 |

Both worktops sit at 0.63 game units. The Blender empties mark the vanilla `OnTable`, `OnDesk`, and chair anchor positions for integration. The standing geometry starts at Z = 0 in each source scene. Each computer module has its own desktop-level origin. The offsets below are relative to the assembled setup’s origin, in Blender coordinates with Z up and the front facing −Y.

| 2000 module | X | Y | Z |
| --- | ---: | ---: | ---: |
| Tower | 0.265 | 0.072 | 0 |
| Monitor | −0.144 | 0.088 | 0 |
| Keyboard | −0.114 | −0.181 | 0 |
| Mouse | 0.175 | −0.204 | 0 |

| RGB module | X | Y | Z |
| --- | ---: | ---: | ---: |
| Tower | 0.290 | 0.080 | 0 |
| Monitor | −0.135 | 0.092 | 0 |
| Keyboard | −0.114 | −0.182 | 0 |
| Mouse | 0.175 | −0.204 | 0 |

`Exports/` contains triangulated, Y-up asset meshes with separate faces for the CRT screens, LCD panels, and status lights. The screen faces reserve the full UV square for their fallback textures and for runtime remapping to the vanilla desktop atlas. Other meshes sample `OfficeDraftPalette.png`. Blender markers and studio objects are excluded from the meshes.

The game definitions and modular power code live under `Source/Furniture` and `Source/DLLMods`. See the furniture package notes for the tested behavior and stat budgets.

`build_office_drafts.py` generates the source, exports and preview renders in the workspace. Running the generator again replaces those outputs, so save a separate copy before making manual edits in Blender.
