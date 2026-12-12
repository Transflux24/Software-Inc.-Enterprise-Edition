# Enterprise Edition Security Styles

Copy **Enterprise Edition Security** into the game's `Furniture` directory and this source mod folder into `DLLMods`. Enable the source mod before opening a company. The three styles appear alongside the original model in the **Security Camera** picker.

| Style | Paint presets |
| --- | --- |
| Vintage Box Camera | Warm ivory and black, or olive gray and brushed steel |
| Smoked Dome Camera | Matte white and smoked gray, or charcoal and smoked bronze |
| Yoke-Mount Camera | Off-white and graphite, or gunmetal and black |

The styles use the stock $400 camera, 5 W active draw, indoor and exterior wall placement, and repair behavior. The recording lamp follows the camera's power state. The stock Surveillance Desk operates the cameras and renders their feeds.

Edit the original models in `Source/SecurityModelDrafts/Security Camera Drafts.blend`. Run `build_security_cameras.py` with Blender 4.2 to rebuild the meshes, paint textures, and thumbnails.

## Smoke alarms

The ceiling and wall smoke alarms come from **Enterprise Edition Staff**. In Beta 2, enable Security Styles to use the game's Fire Alarm sound for both models. Their red indicators follow the room fire state.

## Security and surveillance desks

| Catalog entry | Style | Paint presets |
| --- | --- | --- |
| Security Desk | Steel Checkpoint Counter | Putty and charcoal, or industrial blue and gray |
| Security Desk | Open Lobby Post | Pale oak and graphite, or walnut and warm white |
| Surveillance Desk | CRT Rack Console | Parchment and charcoal, or olive gray and black |
| Surveillance Desk | Low LCD Console | Light gray and graphite, or charcoal and muted blue |

Both Security Desk styles keep the stock guard post, footprint, and $150 price. Both Surveillance Desk styles keep the operator seat, repair points, $5,000 price, and 60 W active draw. Each console carries four live feeds. The LCD style arranges them on two shallow tiers.

Edit the original models in `Source/SecurityModelDrafts/Security Desk Drafts.blend`. Run `build_security_desks.py` with Blender 4.2 to rebuild the meshes, paint textures, and thumbnails.

## Modular security furniture

The six modules appear under **Security**. Choose a module's shape from the catalog, then use its picker to choose the matching desk style and one of its two paints. Each module has a tabletop snap for props and draws no power. The working desk supplies the guard or CCTV function for the layout.

| Working desk style | Matching modules | Assembly |
| --- | --- | --- |
| Open Lobby Post or Steel Checkpoint Counter | Checkpoint Straight Counter, Checkpoint Corner Counter, Checkpoint End Pedestal | Line up the straight counter with either side of the desk's main worktop. Add a corner for a 90-degree turn and rotate the pedestal to finish the run. |
| Low LCD Console or CRT Rack Console | Surveillance Rear Worktop, Surveillance Corner Worktop, Surveillance Rack End | Put the rear worktops one row behind the console and center them on the two halves of its back edge. Turn the run with a corner and finish it with a rack end. Keep the left and right sides of the console clear for repairs. |

Add repeatable sections one tile at a time. With the same paint on adjacent pieces, matching worktop edges meet at the grid line to give the run a continuous surface. Use the game's **Shift Grid** shortcut when the corner or end needs the alternate grid alignment.

Edit the module models in `Source/SecurityModelDrafts/Security Module Drafts.blend`. Run `build_security_modules.py` with Blender 4.2 to rebuild their meshes, thumbnails, and furniture definitions. The modules share `SecurityDeskPaint.png` and `SecurityDeskExtra.png` with the matching desk styles.

## Staff desk styles

Install `Furniture/Enterprise Edition Staff` alongside the source mod to add these styles to the existing **Staff** pickers.

| Catalog entry | Style | Paint presets |
| --- | --- | --- |
| IT Station | Electronics Service Bench | Cream and petrol blue, or warm gray and olive |
| IT Station | Slim Operations Pod | Light gray and slate blue, or graphite and muted teal |
| Reception Desk | Curved Walnut Reception | Walnut and aged brass, or light oak and cream |
| Reception Desk | Folded-Shell Reception | Chalk white and slate, or graphite and muted clay |

The IT Station uses the stock desk and linked chair snaps. Its Subsidiary unlock, $500 cost, 1,000 W rating, and server-linked remote repair apply to both styles. The Slim Operations Pod uses the station's native screen power behavior on its flat panel. Both Reception Desk styles keep the $500 cost and separate staff and visitor interactions.

Edit the models in `Source/StaffModelDrafts/Staff Desk Drafts.blend`. Run `build_staff_desks.py` with Blender 4.2 to rebuild the meshes, paint textures, and thumbnails.

### Modular staff furniture

| Working desk | Matching modules | Assembly |
| --- | --- | --- |
| Electronics Service Bench or Slim Operations Pod | IT Workbench, IT Straight Bench, IT Corner Bench, IT Drawer End | Snap the IT Station and a chair to the IT Workbench. Line up the straight bench with either end of the workbench. Use the corner and drawer end to turn and finish the run. |
| Curved Walnut Reception or Folded-Shell Reception | Reception Straight Counter, Reception Corner Counter, Reception End Cabinet | Line up the straight counter with either end of the Reception Desk. The lower writing surface joins flush beneath the raised visitor ledge. Keep the receptionist and visitor sides accessible. |

The seven pieces are listed in **Staff**. Each offers both matching desk styles and their two paint presets. Adjacent worktops with the same paint blend when their joining edges meet on the grid. The auxiliary pieces have tabletop snaps for props.

Edit the modules in `Source/StaffModelDrafts/Staff Module Drafts.blend`. Run `build_staff_modules.py` with Blender 4.2 to regenerate their meshes, thumbnails, and furniture definitions.

## Tabletop station props

The Electronics Repair Mat and Diagnostics Dock suit IT benches. The Radio Charging Cradle and CCTV Control Pad suit checkpoint and surveillance worktops. The Visitor Sign-In Stand and Badge Printer and Tray suit reception counters. All six are available in **Decoration** with two paint presets each.

Use the tabletop snaps on the matching straight, corner, and end modules. The core checkpoint, surveillance, and reception desks have no tabletop snaps. An installed IT Station occupies the side tabletop snaps on its workbench.

Edit the props in `Source/StaffModelDrafts/Station Clutter Drafts.blend`. Run `build_station_clutter.py` with Blender 4.2 to regenerate the meshes, icons, paint textures, and furniture definitions in the Staff and Security packages.

## Floor and wall station props

The **Rolling IT Parts Cart** and **Freestanding Reception Brochure Rack** use the indoor floor grid and can rotate. The **Wall-Mounted Security Key Cabinet** mounts on an interior wall at an adjustable height. Each appears under **Decoration** with two paint presets.

Edit the models in `Source/StaffModelDrafts/Station Room Props Drafts.blend`. Run `build_station_room_props.py` with Blender 4.2 to regenerate these three objects with the shared station paint textures.
