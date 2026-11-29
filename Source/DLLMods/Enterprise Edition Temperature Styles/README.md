# Enterprise Edition Temperature Styles

Copy the **Enterprise Edition Temperature** asset folder into the game's `Furniture` directory and this source mod folder into `DLLMods`. Enable the source mod before opening a company to add the styles to their existing vanilla fixtures.

| Vanilla fixture | Style | Presets |
| --- | --- | --- |
| Small Heater | Reflector Dish Heater | Warm ivory or muted olive enamel |
| Ceiling Fan | Three-Blade Sweep Fan | Charcoal and walnut, or off-white and pale ash |
| Radiator | Cast-Iron Column Radiator | Warm ivory or graphite |
| AC Unit | Stepped Through-Wall AC | Almond and dark brown, or warm gray and charcoal |
| Large Radiator | Low Baseboard Convector | Warm white or slate |
| Roof AC | Twin-Fan Roof Unit | Galvanized gray or sand, with fixed dark grilles |
| Gas boiler | Sectional Gas Boiler | Boiler green and black, or brick red and graphite |
| Ventilation | Round Wall Diffuser | Warm white or brushed gray |
| Industrial Ventilation | Hooded Server Exhaust | Galvanized steel and dark slate, or charcoal and graphite |
| Electric Radiator | Enamel Radiant Bar | Almond or charcoal enamel |
| Heat Pump | Side-Discharge Heat Pump | Silver and graphite, or sandstone and dark olive |
| Ceiling AC | Twin-Slot Ceiling Beam | Off-white and light gray, or silver and graphite |
| Heating Floor Grill | Cast-Iron Bar Register | Blackened iron or dark bronze |
| Cooling Floor Grill | Brushed-Aluminum Slot Register | Brushed silver or dark pewter |

The styles use the stock fixtures' temperature behavior, mounting, capacity, and utility draw. The heater uses the game's warm-up emission, and the ceiling fan keeps its animated blade pivot. The through-wall AC keeps its stock exterior wall opening, and the roof unit keeps its vanilla interior duct. The boiler, heat pump, and pipe-fed outlets use the original central connections. The server exhaust keeps the original rotor and animation behind its hood.

The floor registers share the stock central heating and cooling reward and sit within the original floor openings. Their replacement thumbnails use a sun for heating and a snowflake for cooling.

## Desk and standing fans

| Catalog entry | Style | Presets |
| --- | --- | --- |
| Desk Fan | Wire-Cage Desk Fan | Seafoam and bright steel, or ivory and graphite |
| Desk Fan | Carry-Handle Box Fan | Almond and brown, or slate and charcoal |
| Standing Fan | Slim Tower Fan | Matte white and graphite, or charcoal and slate |
| Standing Fan | Tripod Workshop Fan | Galvanized steel and charcoal, or industrial green and black |
| Standing Fan | Home Pedestal Fan | Warm white and mist blue, or graphite and cool silver-gray |

Both entries use the vanilla Ceiling Fan's price, cooling, power draw, sound, and occupancy switching. Both desk styles snap to desktops and shelves. The standing styles share a freestanding placement footprint. The wire-cage, box, tripod, and pedestal fans spin their visible blades while running. The tower's status indicator follows its power state.

The Temperature fixtures and portable fans are editable in `Source/TemperatureModelDrafts/Temperature Furniture Drafts.blend`. Run `build_temperature_drafts.py` with Blender 4.2 to rebuild their meshes, paint textures, and style thumbnails. The generator also updates the Blender source file.

## Modular HVAC ducts

Find **Interior Duct** and **Exterior Duct** parts in Temperature. Each kit has a straight, a 90-degree elbow, a tee, an end cap, and a grille. Place the parts on adjacent tiles and rotate them in 90-degree steps so their flanges meet. Use the end cap to close a branch or the grille for a finished vent. Both kits offer galvanized steel with slate fittings and charcoal with zinc fittings.

Interior ducts hang from the ceiling and have a round profile. Exterior ducts have a rectangular profile and sit on outdoor paving or open-air roof terraces. The duct runs are decorative and draw zero power. Use the game's heating, cooling, and ventilation fixtures for climate control.

The duct models are editable in `Source/TemperatureModelDrafts/HVAC Duct Modules.blend`. Run `build_duct_modules.py` with Blender 4.2 to rebuild their models, paint textures, thumbnails, and furniture definitions.
