"""Build the wall and freestanding chalkboards for Enterprise Edition Office."""

from functools import partial
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy


SOURCE = Path(__file__).resolve().parent
sys.path.insert(0, str(SOURCE))
sys.dont_write_bytecode = True

import build_office_drafts as drafts
from build_office_boards import frame, stroke
from sync_furniture_meshes import PACKAGE, game_obj


PALETTE = {
    "Honey oak": ("A87548", .71, 0),
    "Shaded timber": ("8A5F3C", .77, 0),
    "Dark chalk tray": ("5F4837", .78, 0),
    "Green charcoal slate": ("303F3C", .92, 0),
    "Slate backing": ("3D403A", .89, 0),
    "Cream chalk": ("DDD6BD", .96, 0),
    "Mint chalk": ("9CBCAC", .96, 0),
    "Golden chalk": ("D8BA78", .96, 0),
    "Felt eraser": ("544C41", .95, 0),
    "Rubber foot": ("2E3332", .91, 0),
    "Neutral stage": ("A7AFB1", .82, 0),
}
PAINT = {"Honey oak": "FF0000", "Shaded timber": "D40000", "Dark chalk tray": "00FF00"}


def chalk_rules(group, x, z, depth, lengths, spacing=.041):
    for index, length in enumerate(lengths):
        height = z - spacing * index
        stroke(group, (x, height), (x + length, height), depth,
               "Cream chalk" if index else "Golden chalk", .008 if index else .010)


def chalk_graph(group, x, z, depth, scale=1):
    lines = (
        ((0, .15), (0, 0)), ((0, 0), (.20, 0)),
        ((.018, .026), (.057, .078)), ((.057, .078), (.108, .061)),
        ((.108, .061), (.176, .120)),
    )
    for index, (start, end) in enumerate(lines):
        stroke(group, (x + start[0] * scale, z + start[1] * scale),
               (x + end[0] * scale, z + end[1] * scale), depth,
               "Cream chalk" if index < 2 else "Mint chalk", .007)


def build_wall_board(group, width):
    drafts.box(group, "Shallow slate backing", (0, -.106, .006),
               (width - .021, .012, .443), "Slate backing", .005)
    drafts.box(group, "Honed slate face", (0, -.117, .006),
               (width - .030, .013, .433), "Green charcoal slate", .005)
    frame(group, -.119, -.220, .239, width, .029, "Honey oak")
    drafts.box(group, "Wooden chalk ledge", (0, -.127, -.223),
               (width - .106, .036, .012), "Dark chalk tray", .002)
    drafts.box(group, "Raised tray lip", (0, -.140, -.216),
               (width - .118, .010, .014), "Shaded timber", .003)
    drafts.box(group, "Short chalk stick", (-width * .24, -.134, -.210),
               (.045, .010, .010), "Cream chalk", .002)
    drafts.box(group, "Block eraser", (width * .22, -.130, -.208),
               (.062, .014, .021), "Felt eraser", .003)
    if width > 1:
        chalk_rules(group, -.766, .125, -.1241, (.228, .202, .170, .218))
        chalk_rules(group, -.173, .105, -.1241, (.260, .210, .182))
        for x in (-.350, .360):
            stroke(group, (x, -.108), (x, .152), -.1241, "Mint chalk")
        chalk_graph(group, .474, -.135, -.1241, 1.35)
    else:
        chalk_rules(group, -.208, .112, -.1241, (.177, .151, .112))
        chalk_graph(group, .021, -.113, -.1241)


def build_wide_wood_frame(group):
    for x in (-.916, .916):
        drafts.box(group, "Solid timber upright", (x, .222, .702),
                   (.059, .051, 1.350), "Honey oak", .007)
        drafts.box(group, "Splayed timber foot", (x, .222, .047),
                   (.073, .247, .069), "Shaded timber", .009)
        for depth in (.133, .309):
            drafts.box(group, "Inset rubber pad", (x, depth, .010),
                       (.058, .045, .020), "Rubber foot", .003)
    drafts.box(group, "Mortised wooden crossbar", (0, .231, .389),
               (1.789, .045, .071), "Shaded timber", .005)
    frame(group, .208, .664, 1.422, 1.960, .048, "Honey oak")
    drafts.box(group, "Large slate panel", (0, .208, 1.042),
               (1.930, .033, .727), "Green charcoal slate", .009)
    drafts.box(group, "Timber chalk tray", (0, .156, .675),
               (1.804, .092, .024), "Dark chalk tray", .004)
    drafts.box(group, "Wooden tray lip", (0, .113, .686),
               (1.779, .018, .023), "Honey oak", .004)
    drafts.box(group, "Chalk eraser", (.677, .147, .699),
               (.092, .034, .022), "Felt eraser", .006)
    for x, color in ((-.732, "Cream chalk"), (-.655, "Mint chalk")):
        drafts.box(group, "Chalk stick", (x, .142, .695), (.058, .012, .013), color, .003)
    for x in (-.313, .325):
        stroke(group, (x, .813), (x, 1.291), .191, "Mint chalk")
    chalk_rules(group, -.810, 1.263, .191, (.332, .228, .262, .190), .066)
    chalk_rules(group, -.208, 1.263, .191, (.346, .268, .215), .066)
    chalk_graph(group, .460, .830, .191, 1.65)


def build_small_a_frame(group):
    for x in (-.328, .328):
        drafts.beam(group, "Angled timber front leg", (x, .122, .021), (x, .212, 1.168),
                    (.050, .047), "Honey oak")
        drafts.beam(group, "Folding rear leg", (x, .326, .021), (x, .215, 1.089),
                    (.043, .041), "Shaded timber")
        drafts.beam(group, "Short side brace", (x, .162, .385), (x, .281, .385),
                    (.029, .029), "Shaded timber")
        for depth in (.122, .326):
            drafts.box(group, "Rubber shoe", (x, depth, .0125),
                       (.047, .041, .025), "Rubber foot", .003)
    drafts.box(group, "Rear frame brace", (0, .284, .362),
               (.637, .038, .046), "Shaded timber", .006)

    board = ((0, .186, .849), -.088)
    drafts.framed_box(group, "Compact slate surface", board, (0, -.013, 0),
                      (.612, .027, .516), "Green charcoal slate", .005)
    for x in (-.317, .317):
        drafts.framed_box(group, "Oak side trim", board, (x, -.015, 0),
                          (.029, .041, .553), "Honey oak", .005)
    for z in (-.265, .265):
        drafts.framed_box(group, "Oak top and bottom trim", board, (0, -.015, z),
                          (.606, .041, .025), "Honey oak", .006)
    drafts.framed_box(group, "Chalk tray", board, (0, -.045, -.277),
                      (.518, .049, .023), "Dark chalk tray", .004)
    drafts.framed_box(group, "Short chalk stick", board, (-.133, -.048, -.259),
                      (.061, .013, .013), "Mint chalk", .003)
    drafts.framed_box(group, "Compact eraser", board, (.149, -.043, -.248),
                      (.059, .022, .019), "Felt eraser", .005)
    for x, z, length, ink in ((-.067, .145, .348, "Golden chalk"), (-.136, .064, .218, "Cream chalk"),
                              (-.159, .015, .170, "Cream chalk"), (.066, -.085, .280, "Mint chalk")):
        drafts.framed_box(group, "Chalk marking", board, (x, -.0273, z),
                          (length, .0017, .008), ink, .001)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    drafts.PALETTE = PALETTE
    drafts.create_palette()
    drafts.write_palette(PACKAGE / "Textures" / "OfficeChalkboardPalette.png",
                         (PAINT.get(name, values[0]) for name, values in PALETTE.items()))
    drafts.write_palette(PACKAGE / "Textures" / "OfficeChalkboardExtra.png",
                         (f"{round((1 - values[1]) * 255):02X}00{'FF' if name in PAINT else '00'}"
                          for name, values in PALETTE.items()))

    styles = (
        ("Compact_Wall_Chalkboard", "Compact Wall Chalkboard", partial(build_wall_board, width=.576),
         (0, -.12, 0), .72, -.229),
        ("Wide_Wall_Chalkboard", "Wide Wall Chalkboard", partial(build_wall_board, width=1.95),
         (0, -.12, 0), 2.17, -.229),
        ("Wide_Wood_Frame_Chalkboard", "Wide Wood-Frame Chalkboard", build_wide_wood_frame,
         (0, .22, .71), 2.19, 0),
        ("Small_A_Frame_Chalkboard", "Small A-Frame Chalkboard", build_small_a_frame,
         (0, .21, .58), 1.31, 0),
    )
    with TemporaryDirectory(prefix="siee-office-chalkboards-") as directory:
        drafts.EXPORTS = Path(directory)
        for filename, title, model, center, width, bottom in styles:
            scene, group = drafts.create_asset(title, filename, model)
            drafts.export_asset(scene, group, filename, bottom_height=bottom)
            mesh = drafts.EXPORTS / (filename + ".obj")
            (PACKAGE / "Models" / mesh.name).write_text(game_obj(mesh), encoding="utf-8")
            drafts.studio(scene, center, (1.3, -4.8, 1.02), width, (128, 128))
            for fixture in scene.collection.children[scene.name + " lighting"].objects:
                if fixture.type == "MESH":
                    fixture.hide_render = True
            scene.render.film_transparent = True
            scene.render.image_settings.color_mode = "RGBA"
            scene.render.filepath = str(PACKAGE / "Icons" / (filename + ".png"))
            bpy.ops.render.render(write_still=True, scene=scene.name)
            scene.render.filepath = "//../Furniture/Enterprise Edition Office/Icons/" + filename + ".png"
    bpy.context.window.scene = bpy.data.scenes["Wide Wood-Frame Chalkboard"]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Office Chalkboard Drafts.blend"))


if __name__ == "__main__":
    build()
