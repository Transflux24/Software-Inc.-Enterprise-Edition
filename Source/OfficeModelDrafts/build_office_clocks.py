"""Build the office clock faces and picker icons in Blender."""

from math import cos, radians, sin, tau
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy


SOURCE = Path(__file__).resolve().parent
sys.path.insert(0, str(SOURCE))
sys.dont_write_bytecode = True

import build_office_drafts as drafts
from sync_furniture_meshes import PACKAGE, game_obj


DIAL_HEIGHT = 1.50
PALETTE = {
    "Ivory case": ("E0DACB", .71, 0),
    "Charcoal trim": ("414A50", .65, 0),
    "Silver dial": ("D2DBD9", .66, 0),
    "Oak bezel": ("AC8055", .68, 0),
    "Oak edge": ("8D6745", .74, 0),
    "Warm inner trim": ("655240", .72, 0),
    "Cream dial": ("EEE6D3", .76, 0),
    "Dark indices": ("2A3133", .80, 0),
    "Clock hands": ("151819", .68, 0),
    "Neutral stage": ("A7AFB1", .82, 0),
    "Powder-coated steel": ("56646C", .62, 0),
    "Instrument recess": ("343D42", .74, 0),
    "Instrument dial": ("DBDFD6", .69, 0),
    "Brushed fittings": ("ADBFC1", .48, 0),
    "Standoff barrels": ("4F6869", .63, 0),
    "Jade dial backing": ("C8DCD1", .77, 0),
    "Frosted jade glass": ("BCDDD1", .38, 0),
}
PAINT = {
    "Ivory case": "FF0000",
    "Charcoal trim": "00FF00",
    "Silver dial": "0000FF",
    "Oak bezel": "FF0000",
    "Oak edge": "D30000",
    "Warm inner trim": "00FF00",
    "Cream dial": "0000FF",
    "Powder-coated steel": "FF0000",
    "Instrument recess": "00FF00",
    "Instrument dial": "0000FF",
    "Brushed fittings": "FF0000",
    "Standoff barrels": "00FF00",
    "Jade dial backing": "0000FF",
}


def chamfered_outline(depth, half_size, chamfer):
    edge = half_size - chamfer
    return [(x, -depth, DIAL_HEIGHT + z) for x, z in (
        (-edge, -half_size), (edge, -half_size), (half_size, -edge), (half_size, edge),
        (edge, half_size), (-edge, half_size), (-half_size, edge), (-half_size, -edge),
    )]


def circular_outline(depth, radius):
    return [(radius * cos(tau * i / 64), -depth, DIAL_HEIGHT + radius * sin(tau * i / 64))
            for i in range(64)]


def add_indices(group, positions, radial_position, depth, wide_cardinals):
    for index in positions:
        angle = tau * index / 60
        cardinal = index % 15 == 0
        major = index % 5 == 0
        length = .028 if cardinal and wide_cardinals else (.017 if major else .007)
        width = .012 if cardinal and wide_cardinals else (.007 if major else .004)
        drafts.box(group, "Printed hour index" if major else "Printed minute index",
                   (radial_position * sin(angle), -depth, DIAL_HEIGHT + radial_position * cos(angle)),
                   (width, .0018, length), "Dark indices", rotation=(0, angle, 0))


def build_square_quartz(group):
    drafts.loft(group, "Chamfered ivory quartz case", [
        chamfered_outline(.0980, .248, .026),
        chamfered_outline(.1110, .267, .028),
        chamfered_outline(.1470, .267, .032),
        chamfered_outline(.1590, .255, .030),
        chamfered_outline(.1590, .242, .024),
        chamfered_outline(.1350, .238, .024),
    ], "Ivory case", cap_end=False)
    drafts.loft(group, "Inset charcoal chapter rim", [
        chamfered_outline(.1355, .240, .024),
        chamfered_outline(.1475, .241, .024),
        chamfered_outline(.1475, .231, .020),
        chamfered_outline(.1345, .226, .019),
    ], "Charcoal trim", cap_start=False, cap_end=False)
    drafts.loft(group, "Contrast silver writing dial", [
        chamfered_outline(.127, .230, .020),
        chamfered_outline(.134, .230, .020),
    ], "Silver dial")
    add_indices(group, range(60), .204, .135, wide_cardinals=True)


def build_oak_bezel(group):
    drafts.loft(group, "Turned oak wall casing", [
        circular_outline(.0980, .251),
        circular_outline(.1060, .267),
        circular_outline(.1330, .267),
        circular_outline(.1490, .260),
        circular_outline(.1600, .247),
        circular_outline(.1590, .233),
        circular_outline(.1460, .222),
    ], "Oak bezel", cap_end=False)
    drafts.loft(group, "Rebated inner rim", [
        circular_outline(.1460, .224),
        circular_outline(.1380, .218),
        circular_outline(.1345, .216),
    ], "Oak edge", cap_start=False, cap_end=False)
    drafts.loft(group, "Dark edge around the dial", [
        circular_outline(.1345, .218),
        circular_outline(.1341, .213),
    ], "Warm inner trim", cap_start=False, cap_end=False)
    drafts.loft(group, "Ivory enamel dial", [
        circular_outline(.126, .218),
        circular_outline(.134, .218),
    ], "Cream dial")
    add_indices(group, range(0, 60, 5), .196, .135, wide_cardinals=False)


def instrument_outline(depth, half_width, half_height):
    points = []
    for index in range(64):
        angle = tau * index / 64
        x, z = cos(angle), sin(angle)
        scale = 1 / max(abs(x) / half_width, abs(z) / half_height)
        points.append((x * scale, -depth, DIAL_HEIGHT + z * scale))
    return points


def build_recessed_instrument(group):
    drafts.loft(group, "Formed rectangular instrument case", [
        instrument_outline(.098, .255, .211),
        instrument_outline(.107, .267, .222),
        instrument_outline(.145, .267, .222),
        instrument_outline(.155, .258, .214),
        circular_outline(.155, .211),
    ], "Powder-coated steel", cap_end=False)
    drafts.loft(group, "Recessed circular dial pocket", [
        circular_outline(.155, .211),
        circular_outline(.149, .206),
        circular_outline(.133, .201),
    ], "Instrument recess", cap_start=False, cap_end=False)
    drafts.loft(group, "Pale instrument dial", [
        circular_outline(.127, .204),
        circular_outline(.134, .204),
    ], "Instrument dial")
    add_indices(group, range(0, 60, 5), .190, .135, wide_cardinals=True)
    for x in (-.228, .228):
        for z in (DIAL_HEIGHT - .174, DIAL_HEIGHT + .174):
            drafts.disc(group, "Recessed steel screw", (x, -.1565, z), .011, .006,
                        "Instrument dial", angle=tau / 4, sides=16)
            drafts.box(group, "Screw slot", (x, -.1601, z),
                       (.013, .001, .0028), "Dark indices", rotation=(0, tau / 12, 0))


def build_frosted_glass(group):
    drafts.loft(group, "Recessed pale jade backing", [
        circular_outline(.101, .229),
        circular_outline(.108, .242),
        circular_outline(.119, .245),
    ], "Jade dial backing")
    add_indices(group, range(0, 60, 5), .209, .120, wide_cardinals=False)
    pane = drafts.loft(group, "Polished edge of frosted dial", [
        circular_outline(.119, .252),
        circular_outline(.124, .264),
        circular_outline(.134, .264),
        circular_outline(.139, .255),
    ], "Frosted jade glass")
    pane["export_part"] = "glass"
    for x in (-.170, .170):
        for z in (DIAL_HEIGHT - .170, DIAL_HEIGHT + .170):
            drafts.disc(group, "Wall standoff barrel", (x, -.115, z), .016, .030,
                        "Standoff barrels", angle=tau / 4, sides=20)
            drafts.disc(group, "Brushed standoff cap", (x, -.146, z), .014, .016,
                        "Brushed fittings", angle=tau / 4, sides=20)


def add_hand(group, name, extent, width, depth, height, angle=0):
    center = extent / 2 - .01
    return drafts.box(group, name, (center * sin(angle), -depth, height + center * cos(angle)),
                      (width, .004, extent + .02), "Clock hands", .002, (0, angle, 0))


def add_pivot(group, depth, height):
    return drafts.disc(group, "Clock hand pivot", (0, -depth, height), .016, .005,
                       "Clock hands", angle=tau / 4, sides=20)


def add_preview_hands(group):
    hour = add_hand(group, "Hour hand", .126, .023, .143, DIAL_HEIGHT, radians(305))
    minute = add_hand(group, "Minute hand", .190, .014, .149, DIAL_HEIGHT, radians(60))
    for part in (hour, minute, add_pivot(group, .151, DIAL_HEIGHT)):
        part["export_part"] = "preview"


def build_hour_hand(group):
    add_hand(group, "Hour hand", .126, .023, 0, 0)


def build_minute_hand(group):
    add_hand(group, "Minute hand", .190, .014, 0, 0)
    add_pivot(group, .002, 0)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    drafts.PALETTE = PALETTE
    drafts.create_palette()
    glass = drafts.MATERIALS["Frosted jade glass"]
    glass.node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value = .62
    drafts.write_palette(PACKAGE / "Textures" / "OfficeClockPalette.png",
                         (PAINT.get(name, values[0]) for name, values in PALETTE.items()))
    drafts.write_palette(PACKAGE / "Textures" / "OfficeClockExtra.png",
                         (f"{round((1 - values[1]) * 255):02X}00{'FF' if name in PAINT else '00'}"
                          for name, values in PALETTE.items()))
    styles = (
        ("Square_Quartz_Clock", "Square Quartz Clock", build_square_quartz, 1.233),
        ("Oak_Bezel_Clock", "Oak Bezel Clock", build_oak_bezel, 1.233),
        ("Recessed_Instrument_Clock", "Recessed Instrument Clock", build_recessed_instrument, 1.278),
        ("Frosted_Glass_Clock", "Frosted Glass Clock", build_frosted_glass, 1.255),
    )
    with TemporaryDirectory(prefix="siee-office-clocks-") as directory:
        drafts.EXPORTS = Path(directory)
        for filename, title, model, bottom in styles:
            scene, group = drafts.create_asset(title, filename, model)
            add_preview_hands(group)
            drafts.export_asset(scene, group, filename, bottom_height=bottom)
            mesh = drafts.EXPORTS / (filename + ".obj")
            (PACKAGE / "Models" / mesh.name).write_text(game_obj(mesh), encoding="utf-8")
            if model is build_frosted_glass:
                pane_name = filename + "_Pane"
                drafts.export_asset(scene, group, pane_name, "glass", bottom_height=1.236)
                pane = drafts.EXPORTS / (pane_name + ".obj")
                (PACKAGE / "Models" / pane.name).write_text(game_obj(pane), encoding="utf-8")
            drafts.studio(scene, (0, -.128, DIAL_HEIGHT), (1.23, -4.5, .73), .66, (128, 128))
            for fixture in scene.collection.children[scene.name + " lighting"].objects:
                if fixture.type == "MESH":
                    fixture.hide_render = True
            scene.render.film_transparent = True
            scene.render.image_settings.color_mode = "RGBA"
            scene.render.filepath = str(PACKAGE / "Icons" / (filename + ".png"))
            bpy.ops.render.render(write_still=True, scene=scene.name)
            scene.render.filepath = "//../Furniture/Enterprise Edition Office/Icons/" + filename + ".png"
        for filename, model in (("Office_Clock_Hour_Hand", build_hour_hand),
                                ("Office_Clock_Minute_Hand", build_minute_hand)):
            scene, group = drafts.create_asset(filename.replace("_", " "), filename, model)
            drafts.export_asset(scene, group, filename, bottom_height=-.02)
            mesh = drafts.EXPORTS / (filename + ".obj")
            (PACKAGE / "Models" / mesh.name).write_text(game_obj(mesh), encoding="utf-8")
    bpy.context.window.scene = bpy.data.scenes["Recessed Instrument Clock"]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Office Clock Drafts.blend"))


if __name__ == "__main__":
    build()
