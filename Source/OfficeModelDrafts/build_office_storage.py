"""Build the office storage styles with Blender 4.2."""

from functools import partial
from math import pi
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.path.insert(0, str(SOURCE))
sys.dont_write_bytecode = True

import build_office_drafts as drafts
from sync_furniture_meshes import PACKAGE, game_obj


def build_folded_steel_shelf(group):
    steel = "Silver plastic"
    # The mounting origin is in the wall. Both stock snap surfaces are 0.040 above it.
    drafts.box(group, "Pressed steel deck", (0, -.300, .023), (.998, .396, .024), steel, .004)
    drafts.box(group, "Folded front edge", (0, -.489, -.002), (.996, .017, .052), steel, .004)
    drafts.box(group, "Inward return", (0, -.471, -.024), (.980, .037, .008), steel, .002)
    drafts.box(group, "Wall cleat", (0, -.111, -.004), (.960, .020, .060), steel, .003)

    for x in (-.475, .475):
        drafts.box(group, "Folded end flange", (x, -.299, -.003), (.024, .360, .050), steel, .004)

    # Tapered ribs live entirely inside the stock shelf's vertical clearance.
    for x in (-.325, .325):
        w = .022
        profile = ((-.121, -.032), (-.121, .015), (-.454, .015), (-.436, .002), (-.241, -.032))
        vertices = [(x + offset, y, z) for offset in (-w / 2, w / 2) for y, z in profile]
        faces = [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9)]
        faces.extend((i, (i + 1) % 5, (i + 1) % 5 + 5, i + 5) for i in range(5))
        drafts.mesh_object(group, "Pressed support rib", vertices, faces, steel)
        drafts.box(group, "Cleat fastener", (x, -.123, -.013), (.024, .006, .024), "Fixed silver", .003)


def build_timber_bracket_shelf(group):
    drafts.box(group, "Rounded hardwood plank", (0, -.300, .014),
               (.996, .396, .042), "Oak face", .011).modifiers[0].segments = 4
    for x in (-.326, .326):
        # The decorative supports end at the stock shelf's lower clearance plane.
        profile = (
            (-.106, .004), (-.441, .004), (-.435, -.006), (-.403, -.012),
            (-.339, -.014), (-.281, -.018), (-.239, -.026), (-.196, -.033),
            (-.122, -.035), (-.106, -.030),
        )
        count = len(profile)
        vertices = [(x + side, y, z) for side in (-.046, .046) for y, z in profile]
        faces = [tuple(range(count - 1, -1, -1)), tuple(range(count, count * 2))]
        for i in range(count):
            following = (i + 1) % count
            faces.append((i, following, following + count, i + count))
        bracket = drafts.mesh_object(group, "Carved bracket", vertices, faces, "Oak laminate")
        bevel = bracket.modifiers.new("Softened bracket edges", "BEVEL")
        bevel.width = .004
        bevel.segments = 3
        drafts.box(group, "Bracket wall pad", (x, -.114, -.014),
                   (.112, .025, .041), "Oak edge", .004)


def build_steel_filing_cabinet(group):
    steel, trim = "Off-white laminate", "Bench frame"
    # The bookshelf's stock floor bounds sit behind its placement origin.
    drafts.box(group, "Welded case", (0, .238, .734), (.778, .232, 1.416), steel, .016)
    drafts.box(group, "Formed top cap", (0, .225, 1.410), (.781, .257, .067), steel, .010)
    drafts.box(group, "Recessed plinth", (0, .234, .049), (.719, .219, .098), trim, .010)
    drafts.box(group, "Drawer well", (0, .133, .717), (.720, .037, 1.308), trim, .007)
    for x in (-.366, .366):
        drafts.box(group, "Front case upright", (x, .113, .733), (.046, .041, 1.342), steel, .006)

    for row in range(4):
        z = .103 + row * .316
        # Four nested edge loops form a continuous pressed face and pull recess.
        rings = []
        for half_width, bottom, top, depth in (
            (.338, 0, .304, .121),
            (.332, .006, .298, .090),
            (.118, .220, .281, .090),
            (.113, .224, .277, .104),
        ):
            rings.append([
                (x, depth, z + height)
                for x, height in ((-half_width, bottom), (half_width, bottom),
                                  (half_width, top), (-half_width, top))
            ])
        drafts.loft(group, "Pressed drawer front", rings, steel, cap_start=False, cap_end=False)
        drafts.box(group, "Shadow inside pull", (0, .112, z + .252), (.228, .016, .061),
                   "Graphite detail", .004)
        drafts.box(group, "Stamped pull lip", (0, .099, z + .268), (.218, .023, .019), trim, .005)

        drafts.box(group, "Label holder", (.238, .094, z + .251), (.114, .010, .050), "Fixed silver", .003)
        drafts.box(group, "Label card", (.238, .0885, z + .251), (.093, .002, .032), "Paper", .001)
        drafts.box(group, "Label rule", (.231, .0872, z + .248), (.039 + row * .009, .001, .004),
                   "Paper ink")

    drafts.box(group, "Lock escutcheon", (-.247, .094, 1.304), (.039, .012, .035), "Fixed silver", .007)
    drafts.box(group, "Lock slot", (-.247, .087, 1.304), (.005, .003, .015), "Graphite detail", .001)


def build_modular_filing_cabinet(group, drawers):
    enamel, lining, hardware = "Off-white laminate", "Bench frame", "Fixed silver"
    drawer_pitch = .320
    plinth_height, top_height = .042, .038
    drawer_stack = drawers * drawer_pitch
    height = plinth_height + drawer_stack + top_height
    center_z = plinth_height + drawer_stack / 2

    # All three heights use the same cabinet depth and front datum.
    drafts.box(group, "Folded steel top", (0, .321, height - top_height / 2),
               (.492, .414, top_height), enamel, .005)
    drafts.box(group, "Recessed toe kick", (0, .332, plinth_height / 2),
               (.476, .392, plinth_height), enamel, .004)
    for x in (-.232, .232):
        drafts.box(group, "Welded steel side", (x, .321, center_z),
                   (.027, .414, drawer_stack), enamel, .004)
    drafts.box(group, "Folded rear panel", (0, .516, center_z),
               (.449, .023, drawer_stack), enamel, .004)
    drafts.box(group, "Shadow behind seams", (0, .159, center_z),
               (.456, .036, drawer_stack), lining, .003)

    for row in range(drawers):
        bottom = plinth_height + row * drawer_pitch
        drafts.box(group, "Flush drawer face", (0, .130, bottom + drawer_pitch / 2),
                   (.444, .026, .311), enamel, .004)
        label = bottom + .218
        drafts.box(group, "Stamped label frame", (0, .111, label),
                   (.089, .011, .046), hardware, .004)
        drafts.box(group, "Paper index card", (0, .1047, label),
                   (.072, .002, .031), "Paper", .001)
        drafts.box(group, "Index rule", (-.006, .1033, label - .004),
                   (.045, .001, .003), "Paper ink")

        pull = bottom + .113
        drafts.tube(group, "Curved brushed steel pull",
                    [(-.076, .118, pull), (-.075, .106, pull), (-.061, .095, pull),
                     (.061, .095, pull), (.075, .106, pull), (.076, .118, pull)],
                    .0065, hardware, bevel_resolution=2)
        drafts.box(group, "Square drawer catch", (-.115, .112, pull),
                   (.021, .012, .016), hardware, .004)

    drafts.disc(group, "Flush cabinet lock", (.195, .111, height - .019),
                .009, .008, hardware, angle=pi / 2, sides=16)
    drafts.box(group, "Key slot", (.195, .1061, height - .019),
               (.0024, .0014, .009), "Graphite detail", .0006)


def build_tambour_cabinet(group):
    wood, trim = "Oak face", "Dull bronze"
    drafts.box(group, "Back and interior", (0, .245, .726), (.733, .208, 1.318), "Oak edge", .009)
    drafts.box(group, "Rounded top", (0, .219, 1.402), (.781, .266, .081),
               wood, .017).modifiers[0].segments = 4
    drafts.box(group, "Recessed toe kick", (0, .229, .045), (.719, .219, .090), trim, .009)
    drafts.box(group, "Wooden base rail", (0, .219, .118), (.777, .262, .073), wood, .010)
    for x in (-.366, .366):
        drafts.box(group, "Rounded case stile", (x, .222, .759), (.047, .267, 1.253),
                   wood, .011).modifiers[0].segments = 4
    for z in (.167, 1.350):
        drafts.box(group, "Roll-front guide track", (0, .110, z),
                   (.696, .037, .032), trim, .005)

    slat_profile = ((-.0145, .116), (-.011, .109), (-.005, .1045), (.005, .1045),
                    (.011, .109), (.0145, .116), (.0145, .1415), (-.0145, .1415))
    for i in range(18):
        x = -.229 + i * .0325
        rings = [[(x + offset, depth, height) for offset, depth in slat_profile]
                 for height in (.1825, 1.3335)]
        drafts.loft(group, "Rounded tambour slat", rings, wood)

    # The end stile has a real pocket with a dark back and warm metal trim.
    rings = []
    for half_width, half_height, depth in ((.047, .5755, .140), (.041, .568, .099),
                                          (.021, .090, .099), (.015, .081, .126)):
        rings.append([
            (x - .301, depth, z + .758)
            for x, z in ((-half_width, -half_height), (half_width, -half_height),
                         (half_width, half_height), (-half_width, half_height))
        ])
    drafts.loft(group, "Pull stile and recess", rings, wood, cap_start=False, cap_end=False)
    drafts.box(group, "Recessed finger pocket", (-.301, .132, .758),
               (.035, .012, .169), "Graphite detail", .004)
    drafts.box(group, "Inset pull lip", (-.314, .107, .758),
               (.009, .027, .150), "Fixed tobacco", .003)


def add_ring_binder(group, x, base, width, height, cover):
    spine = .126
    drafts.box(group, "Rounded binder spine", (x, spine, base + height / 2),
               (width, .018, height), cover, .004)
    drafts.box(group, "Paper block", (x, .211, base + height / 2),
               (width - .010, .149, height - .026), "Paper")
    for side in (-1, 1):
        drafts.box(group, "Binder cover", (x + side * (width / 2 - .003), .211, base + height / 2),
                   (.006, .152, height), cover)
    label_z = base + height * .69
    drafts.box(group, "Spine label", (x, .116, label_z),
               (width * .65, .003, .061), "Paper")
    for offset, line_width in ((.007, .40), (-.008, .30)):
        drafts.box(group, "Spine label rule", (x, .1139, label_z + offset),
                   (width * line_width, .001, .004), "Paper ink")
    finger_hole = (x, .116, base + .040)
    drafts.disc(group, "Dark binder finger hole", finger_hole, .012, .003,
                "Black rubber", angle=pi / 2, sides=10)
    drafts.front_ring(group, "Finger hole rim", (x, .1142, base + .040),
                      .014, .004, "Fixed silver")


def build_binder_bookcase(group):
    case, trim = "Off-white laminate", "Bench frame"
    drafts.box(group, "Inset backboard", (0, .339, .710), (.724, .027, 1.394),
               "Laminate edge", .005)
    drafts.box(group, "Recessed plinth", (0, .229, .044), (.719, .223, .088), trim, .008)
    for x in (-.3675, .3675):
        drafts.box(group, "Cabinet side panel", (x, .220, .725), (.046, .261, 1.328), case, .007)
    drafts.box(group, "Top cap", (0, .220, 1.416), (.781, .266, .054), case, .008)

    shelves = (.104, .426, .749, 1.072)
    for z in shelves:
        drafts.box(group, "Beveled shelf board", (0, .218, z),
                   (.695, .251, .032), "Laminate edge", .004)
    for x, z in ((.113, .588), (-.112, 1.235)):
        drafts.box(group, "Inset bay divider", (x, .233, z), (.019, .205, .295), trim, .004)

    drafts.box(group, "Archive carton", (-.184, .206, .209), (.250, .174, .178), "Fixed tobacco", .007)
    drafts.box(group, "Archive carton lid", (-.184, .206, .299), (.259, .182, .025), "Muted ochre", .005)
    drafts.box(group, "Archive carton label", (-.184, .117, .233), (.112, .006, .046), "Paper", .002)
    drafts.box(group, "Archive carton label rule", (-.184, .1135, .231), (.067, .002, .005), "Paper ink")

    blue, red, ochre, grey = "Workstation keys", "Trackball burgundy", "Muted ochre", "Charcoal key well"
    rows = (
        ((.033, .053, .234, grey), (.097, .060, .245, blue), (.169, .065, .236, blue)),
        ((-.286, .067, .264, red), (-.210, .072, .270, red), (-.132, .070, .266, ochre),
         (-.054, .063, .251, grey), (.238, .077, .270, blue)),
        ((-.238, .074, .270, blue), (-.151, .077, .272, blue),
         (.059, .058, .225, grey), (.129, .065, .243, red), (.204, .068, .253, ochre)),
        ((-.274, .070, .266, ochre), (-.190, .074, .249, grey),
         (-.008, .066, .284, blue), (.065, .064, .278, blue), (.138, .065, .269, red)),
    )
    for shelf, row in zip(shelves, rows):
        for x, width, height, cover in row:
            add_ring_binder(group, x, shelf + .016, width, height, cover)


def build_sliding_door_credenza(group):
    steel, charcoal, wood = "Silver plastic", "Graphite detail", "Fixed tobacco"
    plinth = drafts.box(group, "Inset plinth", (0, .013, .042), (.898, .360, .084), charcoal)
    shell = drafts.box(group, "Painted sheet steel cabinet", (0, 0, .332), (.964, .437, .526), steel, .010)
    drafts.box(group, "Dark track recess", (0, -.219, .339), (.922, .014, .470), charcoal)
    plinth["export_part"] = "Plinth"
    shell["export_part"] = "Shell"
    for y, height in ((-.223, .105), (-.225, .574)):
        track = drafts.box(group, "Slotted track channel", (0, y, height), (.926, .032, .016), steel)
        track["export_part"] = "Shell"
    for x, y in ((-.229, -.241), (.217, -.228)):
        drafts.box(group, "Flush sliding door", (x, y, .340), (.450, .025, .444), steel)
        pull_x = x * .39
        drafts.box(group, "Recessed finger pull", (pull_x, y - .014, .454),
                   (.091, .008, .031), charcoal)
        drafts.box(group, "Finger-pull metal lip", (pull_x, y - .019, .462),
                   (.069, .005, .007), "Fixed silver")
    drafts.box(group, "Sliding door overlap seam", (-.005, -.255, .340),
               (.005, .003, .439), charcoal)
    for x in (-.420, .420):
        drafts.box(group, "Squared metal stile", (x * 1.12, -.226, .336), (.021, .025, .480), steel)
    edge = drafts.box(group, "Laminate edge", (0, -.001, .606), (.989, .464, .032), charcoal)
    top = drafts.box(group, "Wood laminate top", (0, -.001, .635), (.994, .470, .034), wood, .008)
    edge["export_part"] = top["export_part"] = "Top"


def export_storage(scene, group, filename, bottom, parts=()):
    for part in (None, *parts):
        asset = filename if part is None else f"{filename}_{part}"
        drafts.export_asset(scene, group, asset, part=part, bottom_height=bottom)
        mesh = drafts.EXPORTS / (asset + ".obj")
        (PACKAGE / "Models" / mesh.name).write_text(game_obj(mesh), encoding="utf-8")


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    drafts.create_palette()
    styles = (
        ("Folded_Steel_Shelf", "Folded Steel Shelf", build_folded_steel_shelf,
         (0, -.30, 0), (1.15, -2.9, 1.85), 1.19, -.034),
        ("Timber_Bracket_Shelf", "Timber Bracket Shelf", build_timber_bracket_shelf,
         (0, -.30, 0), (2.25, -2.9, -.87), 1.19, -.035),
        ("Steel_Filing_Cabinet", "Steel Filing Cabinet", build_steel_filing_cabinet,
         (0, .21, .72), (1.25, -3.8, 1.65), 1.68, 0),
        ("Tambour_Cabinet", "Tambour Cabinet", build_tambour_cabinet,
         (0, .21, .72), (1.25, -3.8, 1.65), 1.68, 0),
        ("Binder_Bookcase", "Binder Bookcase", build_binder_bookcase,
         (0, .21, .72), (1.25, -3.8, 1.45), 1.68, 0),
        ("One_Drawer_Filing_Cabinet", "One-Drawer Filing Cabinet", partial(build_modular_filing_cabinet, drawers=1),
         (0, .31, .20), (1.48, -3.8, 1.62), .72, 0),
        ("Two_Drawer_Filing_Cabinet", "Two-Drawer Filing Cabinet", partial(build_modular_filing_cabinet, drawers=2),
         (0, .31, .36), (1.48, -3.8, 1.62), .98, 0),
        ("Three_Drawer_Filing_Cabinet", "Three-Drawer Filing Cabinet", partial(build_modular_filing_cabinet, drawers=3),
         (0, .31, .52), (1.48, -3.8, 1.62), 1.27, 0),
        ("Four_Drawer_Filing_Cabinet", "Four-Drawer Filing Cabinet", partial(build_modular_filing_cabinet, drawers=4),
         (0, .31, .68), (1.48, -3.8, 1.62), 1.60, 0),
        ("Sliding_Door_Credenza", "Sliding-Door Credenza", build_sliding_door_credenza,
         (0, 0, .326), (1.48, -3.8, 1.62), 1.20, .096),
    )

    with TemporaryDirectory(prefix="siee-storage-") as directory:
        drafts.EXPORTS = Path(directory)
        for filename, title, model, center, view, width, bottom in styles:
            scene, group = drafts.create_asset(title, filename, model)
            parts = ("Top", "Plinth", "Shell") if model is build_sliding_door_credenza else ()
            export_storage(scene, group, filename, bottom, parts)

            drafts.studio(scene, center, view, width, (128, 128))
            fixtures = scene.collection.children[scene.name + " lighting"].objects
            if model is build_timber_bracket_shelf:
                fill = next(obj for obj in fixtures if obj.type == "LIGHT" and obj.name.split(".")[0] == "Fill")
                fill.location = (1.4, -2.0, -1.8)
                fill.rotation_euler = (Vector(center) - fill.location).to_track_quat("-Z", "Y").to_euler()
            scene.render.film_transparent = True
            scene.render.image_settings.color_mode = "RGBA"
            scene.render.filepath = str(PACKAGE / "Icons" / (filename + ".png"))
            for fixture in fixtures:
                if fixture.type == "MESH":
                    fixture.hide_render = True
            bpy.ops.render.render(write_still=True, scene=scene.name)
            scene.render.filepath = "//../Furniture/Enterprise Edition Office/Icons/" + filename + ".png"

        bpy.context.window.scene = bpy.data.scenes["Four-Drawer Filing Cabinet"]
        bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Office Storage Drafts.blend"))


if __name__ == "__main__":
    build()
