"""Build the office boards, paint palette, and picker icons in Blender."""

from functools import partial
from math import pi
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.path.insert(0, str(SOURCE))
sys.dont_write_bytecode = True

import build_office_drafts as drafts
from sync_furniture_meshes import PACKAGE, game_obj


PALETTE = {
    "Brushed frame": ("ACBAC0", .50, 0),
    "Steel frame edge": ("89969B", .60, 0),
    "Marker rail": ("4A575C", .66, 0),
    "White enamel": ("EBEEE9", .56, 0),
    "Warm enamel": ("E3E8DF", .63, 0),
    "Board backing": ("667171", .75, 0),
    "Teal magnet": ("4F7A7B", .60, 0),
    "Ochre magnet": ("C19A55", .65, 0),
    "Marker ink": ("485C63", .80, 0),
    "Teal ink": ("538789", .80, 0),
    "Cork note": ("DBC68D", .84, 0),
    "Caster rubber": ("272F34", .83, 0),
    "Fixed hardware": ("8B9A9D", .59, 0),
    "Neutral stage": ("A7AFB1", .82, 0),
    "Frosted jade glass": ("BCDDD1", .38, 0),
    "Glass board backing": ("BFD9D0", .74, 0),
    "Faint grid ink": ("617F78", .79, 0),
    "Timber face": ("AE835B", .69, 0),
    "Timber edge": ("956E4C", .72, 0),
    "Cork surface": ("B58E5D", .96, 0),
    "Cork dark grain": ("8C673E", .97, 0),
    "Cork light grain": ("CAA575", .95, 0),
    "Cream note": ("ECE5CB", .88, 0),
    "Blue note": ("ACC7C8", .90, 0),
}
PAINT = {
    "Brushed frame": "FF0000",
    "Steel frame edge": "CE0000",
    "Marker rail": "00FF00",
    "Glass board backing": "00FF00",
    "Timber face": "FF0000",
    "Timber edge": "D90000",
}


def frame(group, depth, bottom, top, width, metal_depth, trim):
    rail = .016
    for x in (-width / 2 + rail / 2, width / 2 - rail / 2):
        drafts.box(group, "Side extrusion", (x, depth, (bottom + top) / 2),
                   (rail, metal_depth, top - bottom), trim, .003)
    for z in (bottom + rail / 2, top - rail / 2):
        drafts.box(group, "Horizontal extrusion", (0, depth, z),
                   (width - rail * 2, metal_depth, rail), trim, .003)


def stroke(group, start, end, depth, ink, width=.006):
    first = Vector((start[0], depth, start[1]))
    second = Vector((end[0], depth, end[1]))
    drafts.beam(group, "Dry-erase stroke", first, second, (width, .0008), ink)


def build_slim_rail_whiteboard(group, width=.578):
    extra = width - .578
    drafts.box(group, "Flush wall mounting back", (0, -.106, .009),
               (.562 + extra, .012, .446), "Board backing", .005)
    drafts.box(group, "White dry-erase surface", (0, -.118, .009),
               (.549 + extra, .012, .436), "White enamel", .004)
    frame(group, -.118, -.221, .239, width, .026, "Brushed frame")
    drafts.box(group, "Shallow marker ledge", (0, -.127, -.222),
               (.457 + extra, .036, .013), "Marker rail", .002)
    drafts.box(group, "Raised marker rail edge", (0, -.1405, -.215),
               (.447 + extra, .009, .012), "Steel frame edge", .003)
    for x, z, material in ((-.213 - extra / 2, .163, "Teal magnet"), (.207 + extra / 2, .161, "Ochre magnet")):
        drafts.disc(group, "Round magnet", (x, -.130, z), .014, .010, material, angle=pi / 2)
    drafts.box(group, "Dry-erase marker", (-.127 - extra / 3, -.132, -.2105),
               (.071, .010, .010), "Teal magnet", .003)
    drafts.box(group, "Felt eraser", (.157 + extra / 3, -.128, -.207),
               (.050, .015, .016), "Marker rail", .003)
    for start, end in (((-.192, .035), (-.069, .035)), ((-.192, .005), (-.087, .005)),
                       ((-.192, -.025), (-.125, -.025))):
        stroke(group, (start[0] - extra / 3, start[1]), (end[0] - extra / 3, end[1]), -.1245, "Marker ink")
    for start, end in (((.045, -.038), (.178, -.038)), ((.045, -.038), (.045, .055)),
                       ((.066, -.022), (.102, .010)), ((.102, .010), (.129, .002)),
                       ((.129, .002), (.169, .042))):
        stroke(group, (start[0] + extra / 3, start[1]), (end[0] + extra / 3, end[1]), -.1245, "Teal ink")
    if extra > 0:
        for x, material in ((-.14, "Teal magnet"), (.035, "Cork note"), (.21, "Cork note")):
            drafts.box(group, "Planning card", (x, -.126, .068), (.104, .004, .066), material, .002)
            stroke(group, (x - .026, .075), (x + .021, .075), -.129, "Marker ink", .004)
        for x in (-.052, .123):
            stroke(group, (x - .027, .068), (x + .027, .068), -.1245, "Teal ink")


def build_rolling_team_board(group, width=.750):
    extra = width - .750
    leg = .319 + extra / 2
    for x in (-leg, leg):
        drafts.box(group, "Oval steel upright", (x, .222, .700),
                   (.037, .045, 1.288), "Steel frame edge", .009)
        drafts.box(group, "Short caster rail", (x, .221, .073),
                   (.053, .250, .046), "Marker rail", .010)
        for y in (.127, .312):
            drafts.box(group, "Swivel caster fork", (x, y, .050),
                       (.040, .032, .044), "Fixed hardware", .004)
            wheel = drafts.disc(group, "Rubber caster", (x, y, .028), .028, .033,
                                "Caster rubber", sides=16)
            wheel.rotation_euler.y = pi / 2
    drafts.box(group, "Low strengthening crossbar", (0, .228, .498),
               (.615 + extra, .038, .034), "Steel frame edge", .006)
    drafts.box(group, "Double-sided enamel panel", (0, .208, 1.071),
               (.705 + extra, .027, .672), "White enamel", .008)
    frame(group, .208, .718, 1.431, width, .043, "Brushed frame")
    drafts.box(group, "Clipped marker tray", (0, .157, .734),
               (.617 + extra, .096, .022), "Marker rail", .006)
    drafts.box(group, "Marker tray lip", (0, .111, .747),
               (.599 + extra, .013, .022), "Steel frame edge", .005)
    drafts.box(group, "Dry-erase eraser", (.236, .142, .755),
               (.070, .041, .020), "Board backing", .007)
    drafts.box(group, "Dry-erase marker", (-.234, .132, .755),
               (.082, .014, .014), "Teal magnet", .004)
    for x, z, material in ((-.278 - extra / 2, 1.334, "Ochre magnet"), (.292 + extra / 2, 1.326, "Teal magnet")):
        drafts.disc(group, "Board magnet", (x, .188, z), .019, .015, material, angle=pi / 2)
    stroke(group, (-.256 - extra / 2, 1.244), (.249 + extra / 2, 1.244), .194, "Marker ink", .008)
    dividers = (-.30, .30) if extra > 0 else (.006,)
    for x in dividers:
        stroke(group, (x, 1.222), (x, .854), .194, "Marker ink")
    cards = ((-.61, 1.157, "Teal magnet"), (-.59, 1.045, "Cork note"), (-.03, 1.159, "Cork note"),
             (-.02, 1.045, "Teal magnet"), (.57, 1.159, "Cork note")) if extra > 0 else (
                 (-.168, 1.159, "Teal magnet"), (-.163, 1.045, "Cork note"), (.158, 1.159, "Cork note"))
    for x, z, material in cards:
        drafts.box(group, "Magnetic planning card", (x, .1925, z),
                   (.116, .004, .066), material, .002)
        stroke(group, (x - .037, z + .012), (x + .027, z + .012), .190, "Marker ink", .005)
    drafts.box(group, "Rear writing surface", (0, .223, 1.069),
               (.703 + extra, .003, .667), "Warm enamel", .001)


def build_frameless_glass_board(group):
    drafts.box(group, "Inset writable backing", (0, -.114, .006),
               (.542, .012, .414), "Glass board backing", .008)
    for x in (-.104, 0, .104):
        drafts.box(group, "Printed vertical grid line", (x, -.1205, -.007),
                   (.003, .001, .286), "Faint grid ink")
    for z in (-.104, -.042, .020, .082, .144):
        drafts.box(group, "Printed horizontal grid line", (0, -.1205, z),
                   (.414, .001, .003), "Faint grid ink")

    pane = drafts.box(group, "Beveled glass writing pane", (0, -.129, .006),
                      (.568, .019, .442), "Frosted jade glass", .007)
    pane.modifiers[0].segments = 3
    pane["export_part"] = "glass"
    for x in (-.234, .234):
        for z in (-.163, .175):
            drafts.disc(group, "Recessed wall standoff", (x, -.113, z), .018, .024,
                        "Steel frame edge", angle=pi / 2, sides=16)
            drafts.disc(group, "Brushed mounting cap", (x, -.1395, z), .014, .011,
                        "Brushed frame", angle=pi / 2, sides=20)


def build_timber_a_frame_board(group):
    for x in (-.328, .328):
        drafts.beam(group, "Sloping front timber leg", (x, .124, .023), (x, .211, 1.410),
                    (.046, .046), "Timber face")
        drafts.beam(group, "Splayed rear timber leg", (x, .326, .024), (x, .218, 1.263),
                    (.043, .040), "Timber edge")
        drafts.beam(group, "Side stretcher", (x, .147, .438), (x, .292, .438),
                    (.033, .031), "Timber edge")
        for depth in (.124, .326):
            drafts.box(group, "Recessed foot pad", (x, depth, .013),
                       (.047, .046, .026), "Caster rubber", .004)
        drafts.disc(group, "Flush hinge pin", (x * 1.075, .206, 1.226), .012, .004,
                    "Fixed hardware", sides=12).rotation_euler.y = pi / 2
    drafts.box(group, "Low rear joining rail", (0, .284, .487),
               (.630, .029, .043), "Timber edge", .005)

    board = ((0, .184, 1.072), -.064)
    drafts.framed_box(group, "Inset white enamel face", board, (0, -.019, 0),
                      (.607, .016, .587), "White enamel", .003)
    drafts.framed_box(group, "Wooden rear panel", board, (0, .001, 0),
                      (.642, .028, .623), "Timber edge", .004)
    for x in (-.315, .315):
        drafts.framed_box(group, "Solid wood side trim", board, (x, -.015, 0),
                          (.028, .039, .624), "Timber face", .005)
    for z in (-.300, .300):
        drafts.framed_box(group, "Solid wood end trim", board, (0, -.015, z),
                          (.610, .039, .024), "Timber face", .005)
    drafts.framed_box(group, "Recessed marker ledge", board, (0, -.047, -.311),
                      (.524, .048, .027), "Timber face", .004)
    drafts.framed_box(group, "Inset marker ledge liner", board, (0, -.050, -.296),
                      (.480, .042, .005), "Marker rail", .002)
    drafts.framed_box(group, "Dry-erase marker", board, (-.142, -.056, -.286),
                      (.084, .013, .013), "Teal magnet", .003)
    drafts.framed_box(group, "Pinned task card", board, (.167, -.030, .155),
                      (.137, .007, .092), "Cork note", .002)
    drafts.framed_box(group, "Card magnet", board, (.166, -.037, .197),
                      (.033, .010, .016), "Teal magnet", .003)
    for x, z, width, ink in ((-.134, .170, .204, "Teal ink"), (-.169, .121, .134, "Marker ink"),
                             (-.157, .083, .158, "Marker ink"), (-.194, .045, .084, "Marker ink"),
                             (.165, .153, .089, "Marker ink")):
        drafts.framed_box(group, "Written detail", board, (x, -.035, z),
                          (width, .001, .006), ink, .001)


def add_cork_flecks(group):
    rng = Random(29)
    vertices, faces = [], []
    for _ in range(230):
        x, z = rng.uniform(-.254, .254), rng.uniform(-.195, .206)
        size = rng.uniform(.0014, .0046)
        first = len(vertices)
        vertices.extend((x + size * dx, -.125, z + size * dz)
                        for dx, dz in ((-.9, -.37), (.75, -.65), (.37, .85)))
        faces.append((first, first + 1, first + 2))
    flecks = drafts.mesh_object(group, "Cork grain", vertices, faces, "Cork dark grain")
    flecks.data.materials.append(drafts.MATERIALS["Cork light grain"])
    for polygon in flecks.data.polygons:
        polygon.material_index = polygon.index % 2


def pinned_note(group, x, z, width, height, angle, paper, pin, line_lengths):
    note = ((x, -.128, z), (0, angle, 0))
    drafts.framed_box(group, "Pinned paper", note, (0, 0, 0), (width, .004, height), paper, .002)
    for row, length in enumerate(line_lengths):
        drafts.framed_box(group, "Short written line", note,
                          (-width * .34 + length / 2, -.0027, height * .18 - row * .024),
                          (length, .001, .004), "Marker ink", .001)
    drafts.disc(group, "Drawing pin", (x, -.135, z + height * .32), .009, .011,
                pin, angle=pi / 2, sides=12)


def build_compact_corkboard(group):
    drafts.box(group, "Recessed wall mounting back", (0, -.107, .006),
               (.552, .014, .437), "Board backing", .006)
    drafts.box(group, "Compressed cork inset", (0, -.118, .006),
               (.549, .012, .430), "Cork surface", .004)
    frame(group, -.120, -.223, .235, .575, .029, "Brushed frame")
    frame(group, -.127, -.208, .220, .548, .012, "Marker rail")
    add_cork_flecks(group)
    pinned_note(group, -.138, .033, .155, .190, -.12, "Cream note", "Teal magnet", (.079, .099, .062))
    pinned_note(group, .107, .086, .167, .125, .08, "Blue note", "Ochre magnet", (.095, .064))
    pinned_note(group, .120, -.111, .102, .079, -.09, "Cork note", "Teal magnet", (.055,))


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    drafts.PALETTE = PALETTE
    drafts.create_palette()
    glass = drafts.MATERIALS["Frosted jade glass"]
    glass.node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value = .62
    drafts.write_palette(PACKAGE / "Textures" / "OfficeBoardPalette.png",
                         (PAINT.get(name, values[0]) for name, values in PALETTE.items()))
    drafts.write_palette(PACKAGE / "Textures" / "OfficeBoardExtra.png",
                         (f"{round((1 - values[1]) * 255):02X}00{'FF' if name in PAINT else '00'}"
                          for name, values in PALETTE.items()))
    styles = (
        ("Slim_Rail_Whiteboard", "Slim Rail Whiteboard", build_slim_rail_whiteboard,
         (0, -.12, 0), (1.1, -4.2, .75), .75, -.229),
        ("Rolling_Team_Board", "Rolling Team Board", build_rolling_team_board,
         (0, .22, .71), (1.13, -4.4, 1.38), 1.64, 0),
        ("Frameless_Glass_Board", "Frameless Glass Board", build_frameless_glass_board,
         (0, -.12, 0), (1.1, -4.2, .75), .74, -.201),
        ("Timber_A_Frame_Board", "Timber A-Frame Board", build_timber_a_frame_board,
         (0, .22, .71), (1.5, -4.0, 1.26), 1.63, 0),
        ("Wide_Slim_Rail_Whiteboard", "Wide Slim Rail Whiteboard", partial(build_slim_rail_whiteboard, width=1.95),
         (0, -.12, 0), (1.1, -4.2, .75), 2.15, -.229),
        ("Wide_Rolling_Team_Board", "Wide Rolling Team Board", partial(build_rolling_team_board, width=1.96),
         (0, .22, .71), (1.13, -4.4, 1.38), 2.22, 0),
        ("Compact_Corkboard", "Compact Corkboard", build_compact_corkboard,
         (0, -.12, .005), (1.15, -4.2, .60), .72, -.223),
    )
    with TemporaryDirectory(prefix="siee-office-boards-") as directory:
        drafts.EXPORTS = Path(directory)
        for filename, title, model, center, view, size, bottom in styles:
            scene, group = drafts.create_asset(title, filename, model)
            drafts.export_asset(scene, group, filename, bottom_height=bottom)
            mesh = drafts.EXPORTS / (filename + ".obj")
            (PACKAGE / "Models" / mesh.name).write_text(game_obj(mesh), encoding="utf-8")
            if model is build_frameless_glass_board:
                pane_name = filename + "_Pane"
                drafts.export_asset(scene, group, pane_name, "glass", bottom_height=-.215)
                pane = drafts.EXPORTS / (pane_name + ".obj")
                (PACKAGE / "Models" / pane.name).write_text(game_obj(pane), encoding="utf-8")
            drafts.studio(scene, center, view, size, (128, 128))
            for fixture in scene.collection.children[scene.name + " lighting"].objects:
                if fixture.type == "MESH":
                    fixture.hide_render = True
            scene.render.film_transparent = True
            scene.render.image_settings.color_mode = "RGBA"
            scene.render.filepath = str(PACKAGE / "Icons" / (filename + ".png"))
            bpy.ops.render.render(write_still=True, scene=scene.name)
            scene.render.filepath = "//../Furniture/Enterprise Edition Office/Icons/" + filename + ".png"
    bpy.context.window.scene = bpy.data.scenes["Compact Corkboard"]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Office Board Drafts.blend"))


if __name__ == "__main__":
    build()
