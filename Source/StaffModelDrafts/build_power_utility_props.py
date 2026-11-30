"""Build the solar, battery, and wind utility variants."""

from math import cos, pi, sin, tau
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_station_clutter import FIXED_COLORS, PACKAGES, SOURCE, box, disc, drafts, game_obj, tube


def black_solar_array(group):
    rack, cells = "Trim", "Body"
    roof = "roof"
    deck_angle = .153
    frame = ((0, 0, 2.131), (deck_angle, 0, 0))

    def framed(name, location, dimensions, finish, bevel):
        part = drafts.framed_box(group, name, frame, location, dimensions, finish, bevel)
        part["export_part"] = roof

    for x in (-.727, .727):
        for y in (-.326, .326):
            box(group, "Flashed rack foot", (x, y, 2.011), (.188, .139, .022), "Black", .014)["export_part"] = roof
            tube(group, "Shallow rack support", [(x, y, 2.016), (x, y, 2.111 + deck_angle * y)],
                 .023, rack, 1)["export_part"] = roof
        tube(group, "A-frame spreader", [(x, -.326, 2.037), (x, .326, 2.045)], .012, rack, 1)["export_part"] = roof
    for y in (-.270, .270):
        framed("Continuous rack rail", (0, y, -.032), (1.900, .042, .027), rack, .005)

    for cx in (-.497, .497):
        framed("Graphite module frame", (cx, 0, 0), (.978, .874, .047), rack, .009)
        framed("Dark glass laminate", (cx, 0, .024), (.929, .824, .011), "Black", .005)
        for row in range(5):
            for column in range(6):
                x = cx + (column - 2.5) * .151
                y = (row - 2) * .160
                framed("Monocrystalline cell", (x, y, .031), (.146, .154, .0038), cells, .0018)
        for x in (cx - .473, cx + .473):
            for y in (-.377, .377):
                framed("Flush retention clip", (x, y, .029), (.024, .042, .016), "Steel", .003)

    box(group, "Indoor junction enclosure", (.898, .179, 1.055), (.180, .391, .369), rack, .020)
    box(group, "Recessed inverter panel", (.805, .179, 1.056), (.021, .337, .288), "Black", .008)
    box(group, "Disconnect handle", (.790, .102, 1.054), (.019, .057, .029), rack, .006)
    box(group, "Inverter service label", (.791, .235, 1.129), (.007, .079, .034), "Paper", .001)
    for y in (.073, .285):
        tube(group, "Conduit riser", [(.904, y, 1.232), (.907, y, 1.757), (.907, y, 1.995)],
             .014, rack, 1)
    box(group, "Ceiling pass-through plate", (.883, .179, 1.989), (.211, .364, .020), rack, .007)


def weatherproof_battery_cabinet(group):
    box(group, "Recessed rubber plinth", (0, 0, .065), (.647, 1.777, .130), "Black", .018)
    for y in (-.754, .754):
        box(group, "Zinc mounting rail", (0, y, .033), (.726, .199, .066), "Trim", .009)
    box(group, "Sealed cabinet shell", (0, 0, .667), (.700, 1.868, 1.110), "Body", .029)
    box(group, "Folded rain lip", (0, 0, 1.244), (.747, 1.894, .063), "Body", .016)
    box(group, "Recessed cabinet front", (.351, 0, .654), (.022, 1.782, 1.019), "Trim", .010)
    for index, y in enumerate((-.446, .446)):
        box(group, "Gasketed access door", (.369, y, .658), (.046, .864, .985), "Body", .012)
        box(group, "Recessed filter bay", (.393, y, .391), (.010, .604, .227), "Black", .008)
        for step in range(6):
            box(group, "Folded intake louver", (.405, y, .306 + step * .033), (.023, .580, .017), "Trim",
                .003, (0, -.24, 0))
        handle_y = y + (.314 if index == 0 else -.314)
        box(group, "Recessed latch pocket", (.393, handle_y, .816), (.014, .117, .145), "Black", .010)
        box(group, "Latching handle", (.406, handle_y, .816), (.025, .021, .104), "Steel", .006)
        hinge_y = y + (-.420 if index == 0 else .420)
        for z in (.446, .989):
            box(group, "External service hinge", (.401, hinge_y, z), (.039, .053, .093), "Trim", .006)

    box(group, "Charge display bezel", (.395, -.499, 1.015), (.013, .254, .108), "Black", .008)
    box(group, "Smoked charge display", (.404, -.512, 1.019), (.006, .166, .067), "Glass", .004)
    for y in (-.559, -.521, -.483):
        box(group, "Muted status legend", (.408, y, 1.019), (.002, .019, .024), "Ink", .002)
    box(group, "Charge status marker", (.409, -.407, 1.019), (.003, .016, .016), "Amber", .003)
    box(group, "Battery service label", (.394, .451, 1.029), (.006, .137, .066), "Paper", .003)
    box(group, "Service label stripe", (.398, .451, 1.046), (.003, .109, .011), "Amber", .001)
    for side in (-1, 1):
        for z in (.938, .975, 1.012, 1.049, 1.086):
            box(group, "Side vent recess", (0, .935 * side, z), (.348, .007, .019), "Black", .002)
            box(group, "Side vent crease", (0, .941 * side, z + .007), (.348, .012, .009), "Trim", .002)


def helical_wind_turbine(group):
    def ring(height, radius, sides=32):
        return [(radius * cos(tau * i / sides), radius * sin(tau * i / sides), height) for i in range(sides)]

    drafts.loft(group, "Cast foundation collar", [
        ring(0, .53), ring(.10, .56), ring(.25, .56), ring(.36, .49),
    ], "Black")
    drafts.loft(group, "Graphite central mast", [
        ring(.27, .45), ring(.42, .46), ring(3.84, .39), ring(6.10, .29),
        ring(11.42, .235), ring(17.50, .205), ring(18.70, .185),
    ], "Trim")
    for index in range(8):
        angle = tau * index / 8
        disc(group, "Anchor bolt cap", (.495 * cos(angle), .495 * sin(angle), .284),
             .037, .067, "Steel", sides=8)
    box(group, "Flush service door", (0, -.446, 1.12), (.438, .061, 1.22), "Trim", .028)
    box(group, "Inset access panel", (0, -.483, 1.12), (.345, .021, 1.104), "Black", .022)
    box(group, "Low-profile latch", (.111, -.505, 1.19), (.043, .028, .17), "Steel", .009)
    box(group, "Service warning plate", (-.055, -.502, 1.496), (.147, .014, .083), "Amber", .009)
    for height, radius in ((4.95, .405), (17.94, .324), (18.65, .265)):
        disc(group, "Stationary bearing collar", (0, 0, height), radius, .172, "Trim", sides=32)
        disc(group, "Bearing retainer", (0, 0, height + .085), radius * .86, .044, "Steel", sides=32)

    def blade_axes(blade, progress):
        angle = blade * tau / 3 + (progress - .5) * 2.42
        return cos(angle), sin(angle), 3.02 + .38 * sin(pi * progress)

    blade_profile = (
        (-.04, -.52), (.13, -.39), (.19, -.12), (.10, .22), (0, .49),
        (-.06, .36), (-.15, 0), (-.15, -.32),
    )
    for blade in range(3):
        sections = []
        for step in range(33):
            progress = step / 32
            dx, dy, radius = blade_axes(blade, progress)
            chord = .45 + .72 * sin(pi * progress) ** .48
            z = 5.23 + 12.53 * progress
            sections.append([
                (dx * (radius + thickness * chord) - dy * width * chord,
                 dy * (radius + thickness * chord) + dx * width * chord, z)
                for thickness, width in blade_profile
            ])
        foil = drafts.loft(group, "Pale helical airfoil", sections, "Body")
        foil["export_part"] = "rotor"
        for polygon in foil.data.polygons:
            polygon.use_smooth = len(polygon.vertices) == 4
        for progress in (.065, .935):
            dx, dy, radius = blade_axes(blade, progress)
            z = 5.23 + 12.53 * progress
            spoke = tube(group, "Tapered rotor support", [
                (dx * .27, dy * .27, z), (dx * 1.48, dy * 1.48, z + .14),
                (dx * (radius - .08), dy * (radius - .08), z),
            ], .086, "Trim", 1)
            spoke["export_part"] = "rotor"

    for height in (6.044, 16.946):
        disc(group, "Rotating spoke hub", (0, 0, height), .398, .242, "Trim",
             sides=32)["export_part"] = "rotor"


def build():
    package = PACKAGES["Staff"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    with TemporaryDirectory(prefix="siee-utility-") as scratch:
        drafts.EXPORTS = Path(scratch)
        for title, model, colors, parts, target, view, zoom in (
            ("Low-Profile Black Solar Array", black_solar_array, ("18292E", "3D494E"),
             ((None, "_Inverter", .8705), ("roof", "", 2.0)), (0, 0, 2.10), (2.75, -3.6, 2.17), 2.11),
            ("Weatherproof Battery Cabinet", weatherproof_battery_cabinet, ("718477", "465057"),
             ((None, "", 0),), (0, 0, .645), (3.24, -2.53, 1.3), 2.09),
            ("Helical Wind Turbine", helical_wind_turbine, ("E0E6E4", "46545A"),
             ((None, "", 0), ("rotor", "_Rotor", 5.23)), (0, 0, 9.25), (7.1, -15.0, 4.1), 20.8),
        ):
            asset = title.replace(" ", "_")
            drafts.PALETTE = {**FIXED_COLORS, "Body": (colors[0], .52, 0), "Trim": (colors[1], .62, 0)}
            drafts.create_palette()
            scene, group = drafts.create_asset(title, asset, model)
            for part, suffix, bottom in parts:
                source = drafts.EXPORTS / f"{asset}{suffix}.obj"
                drafts.export_asset(scene, group, source.stem, part, bottom_height=bottom)
                (package / "Models" / source.name).write_text(game_obj(source), encoding="utf-8")
            for name in drafts.PALETTE:
                drafts.MATERIALS[name].name = f"{name}.{asset}"
            drafts.studio(scene, target, view, zoom, (192, 192))
            scene.cycles.samples = 16
            scene.render.film_transparent = True
            scene.render.image_settings.color_mode = "RGBA"
            for fixture in scene.collection.children[f"{scene.name} lighting"].objects:
                if fixture.type == "MESH":
                    fixture.hide_render = True
            if model is black_solar_array:
                for piece in group.objects:
                    piece.hide_render = piece.get("export_part") != "roof"
            scene.render.filepath = str(package / "Icons" / f"{asset}.png")
            bpy.ops.render.render(write_still=True, scene=scene.name)
            scene.render.filepath = f"//../Furniture/{package.name}/Icons/{asset}.png"
    bpy.context.window.scene = bpy.data.scenes["Low-Profile Black Solar Array"]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Power Utility Drafts.blend"))


if __name__ == "__main__":
    build()
