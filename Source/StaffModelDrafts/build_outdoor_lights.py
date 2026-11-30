"""Build the courtyard and rooftop outdoor light fixtures."""

from math import cos, pi, sin, tau
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_station_clutter import FIXED_COLORS, PACKAGES, SOURCE, box, disc, drafts, game_obj, tube


def louvered_path_bollard(group):
    def ring(height, radius, sides=32):
        return [(radius * cos(tau * i / sides), radius * sin(tau * i / sides), height) for i in range(sides)]

    drafts.loft(group, "Cast circular mounting flange", [
        ring(0, .142), ring(.006, .154), ring(.025, .154), ring(.042, .135),
    ], "Trim")
    disc(group, "Ground seal", (0, 0, .008), .145, .012, "Black", sides=32)
    drafts.loft(group, "Powder-coated steel post", [
        ring(.023, .111), ring(.049, .118), ring(.422, .118), ring(.454, .124), ring(.465, .121),
    ], "Trim")
    disc(group, "Head gasket", (0, 0, .456), .119, .016, "Black", sides=32)
    for i in range(4):
        angle = i * pi / 2 + pi / 4
        x, y = cos(angle), sin(angle)
        disc(group, "Recessed anchor", (x * .133, y * .133, .027), .009, .008, "Steel", sides=8)
        tube(group, "Lens support", [(x * .095, y * .095, .452), (x * .095, y * .095, .653)], .009, "Trim", 1)
    for height in (.500, .549, .598):
        drafts.loft(group, "Downturned circular louver", [
            ring(height - .015, .128), ring(height - .006, .130), ring(height + .005, .099),
            ring(height + .009, .096), ring(height - .014, .097),
        ], "Trim")
    drafts.loft(group, "Beveled rain cap", [
        ring(.630, .113), ring(.634, .132), ring(.653, .132), ring(.678, .119), ring(.683, .105),
    ], "Trim")
    box(group, "Access plate", (0, -.117, .151), (.090, .011, .115), "Black", .006)
    box(group, "Flush access cover", (0, -.123, .151), (.079, .010, .103), "Trim", .006)
    disc(group, "Cover screw", (0, -.129, .184), .007, .004, "Steel", angle=pi / 2, sides=8)
    lens = drafts.loft(group, "Recessed opal light band", [
        ring(.465, .096), ring(.471, .101), ring(.626, .101), ring(.632, .095),
    ], "Lens")
    lens["export_part"] = "diffuser"


def oval_bulkhead_sconce(group):
    def oval(depth, width, height):
        return [(width * cos(tau * i / 40), -depth, height * sin(tau * i / 40)) for i in range(40)]

    drafts.loft(group, "Cast oval back box", [
        oval(.076, .201, .106), oval(.090, .219, .122), oval(.128, .219, .122),
        oval(.151, .206, .114), oval(.160, .196, .103),
    ], "Trim")
    drafts.loft(group, "Rubber lens seal", [
        oval(.150, .206, .113), oval(.166, .208, .114), oval(.177, .200, .109),
    ], "Black")
    drafts.loft(group, "Cast cage rim", [
        oval(.168, .212, .117), oval(.181, .209, .114), oval(.188, .199, .105),
        oval(.185, .188, .093), oval(.173, .192, .098),
    ], "Trim", cap_start=False, cap_end=False)
    lens = drafts.loft(group, "Frosted convex oval glass", [
        oval(.171, .193, .103), oval(.181, .192, .102), oval(.199, .184, .093),
        oval(.218, .160, .072), oval(.229, .116, .051), oval(.233, .064, .026),
    ], "Lens")
    lens["export_part"] = "diffuser"
    for x in (-.105, 0, .105):
        end = .103 if x == 0 else .085
        tube(group, "Curved protective cage rib", [
            (x, -.184, -end), (x, -.215, -end * .72), (x, -.238, -end * .30),
            (x, -.242, end * .26), (x, -.219, end * .68), (x, -.184, end),
        ], .009, "Trim", 2)
    for x in (-.198, .198):
        disc(group, "Stainless captive screw", (x, -.188, 0), .011, .006, "Steel", angle=pi / 2, sides=12)
        box(group, "Slotted screw detail", (x, -.192, 0), (.012, .003, .002), "Black", .0005)


def folded_side(group, name, x, section, thickness):
    drafts.loft(group, name, [
        [(edge, y, z) for y, z in section] for edge in (x - thickness / 2, x + thickness / 2)
    ], "Trim")


def hooded_deck_light(group):
    box(group, "Raised sealing foot", (0, .004, .014), (.440, .342, .028), "Black", .014)
    box(group, "Folded mounting tray", (0, .002, .034), (.421, .320, .023), "Trim", .009)
    box(group, "Formed rear enclosure", (0, .119, .119), (.403, .066, .168), "Trim", .011)
    box(group, "Sloped overhanging hood", (0, -.010, .186), (.432, .333, .027), "Trim", .010, (.185, 0, 0))
    box(group, "Hemmed glare shield", (0, -.171, .142), (.423, .026, .040), "Trim", .008)
    side_profile = [(-.160, .043), (.154, .043), (.154, .210), (-.160, .155), (-.150, .119), (-.040, .083)]
    for x in (-.198, .198):
        folded_side(group, "Bent side cheek", x, side_profile, .022)
        disc(group, "Recessed cap screw", (x * .81, .093, .221), .010, .004, "Steel", sides=10)
    box(group, "Recessed dark reflector", (0, -.069, .134), (.370, .169, .033), "Black", .010, (.225, 0, 0))
    lens = box(group, "Recessed opal paving lens", (0, -.084, .117), (.348, .139, .014), "Lens", .006, (.25, 0, 0))
    lens["export_part"] = "diffuser"


def folded_steel_downlight(group):
    box(group, "Flush wall gasket", (0, -.082, 0), (.411, .015, .165), "Black", .008)
    box(group, "Folded mounting plate", (0, -.103, .003), (.426, .043, .189), "Trim", .011)
    box(group, "Formed rectangular top", (0, -.190, .075), (.412, .198, .030), "Trim", .009, (.11, 0, 0))
    side_profile = [(-.277, -.071), (-.114, -.075), (-.109, .086), (-.277, .069)]
    for x in (-.193, .193):
        folded_side(group, "Side return", x, side_profile, .018)
        disc(group, "Captive mounting screw", (x * .87, -.111, -.090), .009, .0045, "Steel", sides=10)
    box(group, "Flat folded front and lip", (0, -.277, .002), (.407, .029, .151), "Trim", .010)
    box(group, "Recessed underside frame", (0, -.190, -.067), (.381, .145, .019), "Black", .008)
    lens = box(group, "Recessed downward-facing diffuser", (0, -.194, -.076), (.348, .118, .010), "Lens", .004)
    lens["export_part"] = "diffuser"


def write_lens_textures(directory):
    for name, pixel in (
        ("OutdoorLampLens", (1, 0, 0, 1)),
        ("OutdoorLampLensExtra", (30 / 255, 1, 1, 1)),
    ):
        texture = bpy.data.images.new(name, width=8, height=8, alpha=True)
        texture.colorspace_settings.name = "Non-Color"
        texture.pixels = pixel * 64
        texture.filepath_raw = str(directory / f"{name}.png")
        texture.file_format = "PNG"
        texture.save()
        bpy.data.images.remove(texture)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    package = PACKAGES["Staff"]
    with TemporaryDirectory(prefix="siee-outdoor-light-") as scratch:
        drafts.EXPORTS = Path(scratch)
        for title, model, finish, target, view, size, bottom, envelope in (
            ("Louvered Path Bollard", louvered_path_bollard, "3E494D", (0, 0, .335), (1.0, -2.6, 1.1), .81, 0,
             (.158, 0, .690, -.158, .158)),
            ("Oval Bulkhead Sconce", oval_bulkhead_sconce, "667478", (0, -.164, 0), (1.9, -3.3, .93), .51, -.122,
             (.224, -.129, .129, .072, .257)),
            ("Low Hooded Deck Light", hooded_deck_light, "46535A", (0, -.012, .105), (1.32, -3.3, .72), .54, 0,
             (.226, 0, .233, -.181, .187)),
            ("Folded-Steel Downlight", folded_steel_downlight, "526067", (0, -.183, 0), (1.25, -3.3, -.88), .53, -.09225,
             (.218, -.112, .112, .070, .300)),
        ):
            asset = title.replace(" ", "_")
            drafts.PALETTE = {**FIXED_COLORS, "Body": (finish, .58, 0), "Trim": (finish, .48, 0),
                              "Lens": ("FFE5B5", .67, 0)}
            drafts.create_palette()
            scene, group = drafts.create_asset(title, asset, model)
            for part, name in ((None, asset), ("diffuser", asset + "_Diffuser")):
                drafts.export_asset(scene, group, name, part, bottom_height=bottom)
                source = drafts.EXPORTS / f"{name}.obj"
                obj = game_obj(source)
                (package / "Models" / source.name).write_text(obj, encoding="utf-8")
                half_width, low, high, back, front = envelope
                vertices = [tuple(map(float, line[2:].split())) for line in obj.splitlines() if line.startswith("v ")]
                assert all(abs(x) <= half_width and low <= y <= high and back <= z <= front
                           for x, y, z in vertices), name
            for name in drafts.PALETTE:
                drafts.MATERIALS[name].name = f"{name}.{asset}"
            drafts.studio(scene, target, view, size, (192, 192))
            scene.cycles.samples = 16
            scene.render.film_transparent = True
            scene.render.image_settings.color_mode = "RGBA"
            for fixture in scene.collection.children[f"{scene.name} lighting"].objects:
                if fixture.type == "MESH":
                    fixture.hide_render = True
            scene.render.filepath = str(package / "Icons" / f"{asset}.png")
            bpy.ops.render.render(write_still=True, scene=scene.name)
            scene.render.filepath = f"//../Furniture/{package.name}/Icons/{asset}.png"
    write_lens_textures(package / "Textures")
    bpy.context.window.scene = bpy.data.scenes["Louvered Path Bollard"]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Outdoor Lighting Drafts.blend"))


if __name__ == "__main__":
    build()
