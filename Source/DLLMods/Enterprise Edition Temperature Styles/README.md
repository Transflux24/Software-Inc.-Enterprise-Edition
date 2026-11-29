# Enterprise Edition Temperature Styles

Copy the **Enterprise Edition Temperature** asset folder into the game's `Furniture` directory and this source mod folder into `DLLMods`. Enable the source mod before opening a company. Each fixture gains two finishes in its existing vanilla style picker.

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

The editable source is `Source/TemperatureModelDrafts/Temperature Furniture Drafts.blend`. Run `build_temperature_drafts.py` with Blender 4.2 to rebuild meshes, paint textures, and style thumbnails. The generator also updates the Blender source file.
