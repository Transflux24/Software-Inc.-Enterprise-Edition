"""Build the original staff desk meshes, paint textures, and picker icons."""

import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy

SOURCE = Path(__file__).resolve().parent
PACKAGE = SOURCE.parent / "Furniture" / "Enterprise Edition Staff"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SOURCE.parent / "SecurityModelDrafts"))
sys.path.insert(0, str(SOURCE.parent / "TemperatureModelDrafts"))
from build_security_desks import joined_worktop
from build_temperature_drafts import circle, drafts, elliptical_loft, game_obj

RECEPTION_TOP = .780
RECEPTION_HALF_DEPTH = .248


PALETTE = {
    "Bench case": ("DED6BD", .63, 0),
    "Bench hardware": ("365963", .62, 0),
    "Reception wood": ("765039", .61, 0),
    "Reception trim": ("A5926B", .52, 0),
    "Soft black": ("282C2C", .78, 0),
    "Brushed steel": ("A8AFAB", .39, 0),
    "Cream control": ("C7BC9F", .61, 0),
    "Indicator red": ("903F33", .45, .19),
    "Indicator amber": ("C58840", .45, .24),
    "Indicator green": ("60917E", .46, .18),
    "Monitor glass": ("384D47", .35, 0),
    "Neutral stage": ("A7AFB1", .82, 0),
    "Pod housing": ("D1D7D9", .58, 0),
    "Pod frame": ("536A80", .64, 0),
    "Folded shell": ("E8E6DB", .60, 0),
    "Folded accent": ("4E5B68", .62, 0),
}


def service_instrument(group, x, depth, height, width):
    box = drafts.box
    box(group, "Test instrument shell", (x, depth, height + .052), (width, .170, .104), "Bench case", .011)
    box(group, "Inset instrument face", (x, depth - .087, height + .054),
        (width - .025, .010, .078), "Bench hardware", .007)
    box(group, "Recessed meter", (x - width * .23, depth - .093, height + .061),
        (width * .40, .006, .041), "Soft black", .006)
    for index, finish in enumerate(("Indicator red", "Indicator amber", "Indicator green")):
        box(group, "Meter segment", (x + width * (.084 * index - .316), depth - .097, height + .060),
            (.012, .004, .012), finish, .002)
    for index in range(2):
        elliptical_loft(group, "Ribbed adjuster", circle(.017, (0, .009)), "Cream control",
                        location=(x + width * (.06 + .18 * index), depth - .094, height + .061),
                        rotation=(math.pi / 2, 0, 0), segments=14)


def electronics_service_bench(group):
    case, frame = "Bench case", "Bench hardware"
    box = drafts.box
    for x in (-.591, .591):
        box(group, "Low bench-end foot", (x, .009, .017), (.167, .492, .034), "Soft black", .009)
        box(group, "Slotted upright", (x, .225, .269), (.071, .090, .492), frame, .010)
        for z in (.130, .239, .348, .457):
            box(group, "Upright slot", (x, .177, z), (.021, .009, .037), "Soft black", .003)
    box(group, "Rear rail", (0, .257, .083), (1.251, .078, .118), frame, .008)
    box(group, "Instrument shelf", (0, .153, .485), (1.286, .268, .052), case, .014)
    box(group, "Folded shelf lip", (0, .023, .483), (1.251, .033, .062), frame, .007)
    for x in (-.386, .386):
        box(group, "Pegboard panel", (x, .261, .316), (.346, .035, .290), case, .006)
        for col in range(8):
            for row in range(6):
                box(group, "Pegboard hole", (x + (col - 3.5) * .036, .242, .214 + row * .040),
                    (.011, .005, .011), "Soft black", .002)
    for x in (-.483, -.367, .350):
        box(group, "Tool hanger", (x, .222, .378), (.019, .053, .025), "Brushed steel", .004)
        box(group, "Probe handle", (x, .205, .331), (.026, .030, .093), frame, .007)
        box(group, "Probe shaft", (x, .205, .261), (.009, .012, .059), "Brushed steel", .003)
    service_instrument(group, -.409, .154, .509, .263)
    service_instrument(group, .377, .154, .509, .307)
    box(group, "Parts drawer", (.386, .031, .069), (.311, .247, .111), case, .010)
    box(group, "Parts drawer pull", (.386, -.099, .077), (.124, .018, .021), frame, .004)
    box(group, "Antistatic service tray", (-.380, -.069, .032), (.313, .254, .064), frame, .013)
    box(group, "Tray pad", (-.380, -.086, .065), (.246, .173, .010), "Soft black", .006)
    for x in (-.440, -.368, -.302):
        box(group, "Padded small parts cup", (x, -.091, .086), (.055, .076, .041), case, .008)
    box(group, "Low service keyboard", (0, -.231, .027), (.381, .170, .054), case, .010)
    for row in range(4):
        for col in range(12):
            box(group, "Key", ((col - 5.5) * .027, -.281 + row * .032, .057),
                (.021, .023, .010), "Cream control", .002)

    # An original placeholder shows the proportions of the retained native CRT in Blender and the icon.
    for name, position, dimensions, finish, bevel in (
        ("Preview CRT plinth", (0, .021, .023), (.254, .267, .046), case, .012),
        ("Preview CRT cabinet", (0, .051, .219), (.356, .303, .284), case, .029),
        ("Preview CRT bezel", (0, -.101, .220), (.335, .033, .263), case, .019),
        ("Preview CRT glass", (0, -.121, .222), (.281, .014, .209), "Monitor glass", .018),
    ):
        box(group, name, position, dimensions, finish, bevel)["export_part"] = "preview"


def bow(width, back, shoulder, curve, height):
    front = []
    for index in range(25):
        u = (index - 12) / 12
        front.append((u * width, shoulder - curve * (1 - u * u), height))
    return front + [(width, back - .037, height), (width - .046, back, height),
                    (-width + .046, back, height), (-width, back - .037, height)]


def walnut_worktop_outline(inset):
    depth = RECEPTION_HALF_DEPTH - inset
    front = [(x / 12, -depth - .132 * (1 - (x / 12) ** 2)) for x in range(-12, 13)]
    return front + [(1, depth), (-1, depth)]


def folded_worktop_outline(inset):
    depth = RECEPTION_HALF_DEPTH - inset
    front = [(-1, -depth), (-.820, -depth - .090), (.150, -depth - .129),
             (.355, -depth - .123), (.562, -depth - .065), (.861, -depth - .026), (1, -depth)]
    return front + [(1, depth), (-1, depth)]


def curved_walnut_reception(group):
    wood, trim = "Reception wood", "Reception trim"
    box = drafts.box
    drafts.loft(group, "Inset curved plinth", [
        bow(.895, .223, -.147, .134, .000), bow(.924, .226, -.150, .136, .016),
        bow(.924, .226, -.150, .136, .111), bow(.942, .229, -.151, .136, .122),
    ], trim)
    drafts.loft(group, "Bow-front walnut apron", [
        bow(.933, .057, -.174, .166, .104), bow(.960, .066, -.191, .183, .139),
        bow(.963, .073, -.198, .184, .686),
        bow(.954, .070, -.198, .181, .744),
    ], wood)
    for h in (.170, .669):
        drafts.loft(group, "Curved brass-colored inlay", [
            bow(.963, .072, -.199, .187, h - .006),
            bow(.964, .073, -.201, .189, h - .003),
            bow(.964, .073, -.201, .189, h + .004),
            bow(.963, .072, -.199, .187, h + .006),
        ], trim)
    for x in (-.774, .774):
        box(group, "Rounded side drawer case", (x, .055, .386), (.317, .333, .560), wood, .031)
        box(group, "Recessed floor support", (x, .116, .062), (.292, .227, .124), trim, .014)
        for h in (.256, .446):
            box(group, "Inset drawer face", (x, .224, h), (.259, .018, .140), wood, .011)
            box(group, "Concave drawer pull", (x, .239, h + .025), (.114, .016, .020), trim, .004)
    joined_worktop(group, wood, RECEPTION_TOP, walnut_worktop_outline)
    box(group, "Recessed paper tray", (-.365, .126, .790), (.291, .168, .020), trim, .006)
    box(group, "Paper stack", (-.364, .129, .804), (.247, .131, .014), "Cream control", .004)
    drafts.loft(group, "Visitor ledge riser", [
        bow(.756, -.058, -.188, .141, .768), bow(.770, -.058, -.189, .145, .860),
    ], wood)
    drafts.loft(group, "Raised curved visitor ledge", [
        bow(.773, -.056, -.187, .147, .843), bow(.804, -.044, -.204, .166, .863),
        bow(.804, -.044, -.204, .166, .906), bow(.789, -.050, -.198, .160, .920),
    ], wood)
    box(group, "Brass service bell base", (.505, -.207, .924), (.091, .087, .010), "Soft black", .008)
    elliptical_loft(group, "Brass service bell", [(.035, .035, .000), (.036, .036, .007),
                    (.028, .028, .027), (.013, .013, .040), (.008, .008, .046)], trim,
                    location=(.505, -.207, .927), segments=24)


def slim_operations_pod(group):
    shell, trim = "Pod housing", "Pod frame"
    box = drafts.box
    for x in (-.546, .532):
        box(group, "Inset rubber rail", (x, .024, .015), (.127, .431, .030), "Soft black", .009)
        box(group, "Slim aluminum foot", (x, .012, .045), (.112, .424, .040), trim, .009)
        box(group, "Open frame upright", (x, .159, .107), (.043, .058, .108), trim, .008)
    box(group, "Low rear cable spine", (-.015, .159, .157), (1.181, .072, .053), trim, .010)
    box(group, "Central spine cover", (-.033, .164, .184), (.382, .062, .013), shell, .004)
    box(group, "Dock housing", (-.382, .006, .081), (.284, .283, .069), shell, .011)
    box(group, "Dock face recess", (-.382, -.138, .088), (.225, .007, .031), "Soft black", .006)
    for index in range(3):
        box(group, "Dock port", (-.442 + index * .045, -.143, .089),
            (.025, .006, .011), "Brushed steel", .002)
    box(group, "Dock status lens", (-.285, -.145, .087), (.015, .007, .010), "Indicator green", .002)
    box(group, "Low-profile keyboard", (-.020, -.217, .031), (.455, .172, .037), shell, .012)
    for row in range(4):
        for col in range(13):
            if row == 3 and 3 <= col <= 8:
                continue
            box(group, "Low-profile keycap", (-.209 + col * .0315, -.267 + row * .029, .053),
                (.025, .023, .009), trim, .003)
    box(group, "Space bar", (-.039, -.180, .053), (.182, .023, .009), trim, .003)
    box(group, "Wrist rest", (-.02, -.300, .039), (.309, .035, .014), "Soft black", .005)
    box(group, "Trackball pad", (.401, -.197, .025), (.151, .144, .032), trim, .012)
    elliptical_loft(group, "Trackball", [(.033, .033, .000), (.037, .037, .012), (.030, .030, .031),
                    (.012, .012, .040)], shell, location=(.402, -.195, .039), segments=22)
    box(group, "Cantilever arm foot", (-.124, .158, .205), (.129, .087, .049), shell, .010)
    drafts.tube(group, "Cantilever display arm", [(-.124, .158, .215), (-.124, .159, .309),
                (-.035, .150, .362), (.093, .139, .381), (.221, .083, .381)], .023, trim, bevel_resolution=2)
    box(group, "Rear monitor mounting plate", (.221, .073, .381), (.141, .056, .094), trim, .009)

    def point(u, v, inset):
        return (.221 + u, .006 + inset + .120 * v, .394 + v)

    def contour(width, height, inset):
        w, h, edge = width / 2, height / 2, .013
        return [point(u, v, inset) for u, v in ((-w + edge, -h), (w - edge, -h), (w, -h + edge),
                (w, h - edge), (w - edge, h), (-w + edge, h), (-w, h - edge), (-w, -h + edge))]

    drafts.loft(group, "Thin monitor back", [
        contour(.547, .306, .054), contour(.594, .350, .038), contour(.604, .357, .001),
    ], shell, cap_end=False)
    drafts.loft(group, "Open inset display bezel", [
        contour(.604, .357, .002), contour(.600, .352, -.008),
        contour(.555, .307, -.009), contour(.545, .298, .004),
    ], "Soft black", cap_start=False, cap_end=False)
    panel = drafts.mesh_object(group, "Native display surface",
                              [point(u, v, .001) for u, v in ((-.279, -.156), (.279, -.156),
                               (.279, .156), (-.279, .156))],
                              [(0, 1, 2, 3)], "Monitor glass")
    panel["export_part"] = "screen"
    # The IT Station's native monitor uses one tile of ScreenAtlas, with a border inset.
    atlas = ((.25125, .75125), (.49875, .75125), (.49875, .99875), (.25125, .99875))
    for loop, uv in zip(panel.data.uv_layers.new().data, atlas):
        loop.uv = uv
    box(group, "Monitor power lens", point(.261, -.164, -.011), (.015, .006, .009), "Indicator green", .002)


def folded_profile(width, front, back, height, drop):
    # The diagonal shift leaves a lower visitor shelf at one end.
    edge = ((-1, .032, 0), (-.931, 0, 0), (.185, 0, 0), (.402, .038, .23),
            (.582, .082, 1), (.935, .083, 1), (1, .127, 1))
    return ([(width * x, front + inset, height - drop * step) for x, inset, step in edge] +
            [(width * x, back - inset * .23, height - drop * step) for x, inset, step in reversed(edge)])


def folded_shell_reception(group):
    body, trim = "Folded shell", "Folded accent"
    box = drafts.box
    box(group, "Recessed continuous plinth", (0, -.039, .040), (1.736, .519, .080), trim, .020)
    box(group, "Shadow gap below shell", (0, -.056, .101), (1.720, .472, .042), "Soft black", .018)
    drafts.loft(group, "Faceted front shell", [
        folded_profile(.914, -.237, -.135, .121, 0),
        folded_profile(.944, -.285, -.123, .305, .025),
        folded_profile(.961, -.366, -.184, .572, .077),
        folded_profile(.958, -.340, -.162, .742, .039),
    ], body)
    drafts.loft(group, "Folded contrasting face", [
        folded_profile(.896, -.262, -.233, .159, 0),
        folded_profile(.923, -.291, -.253, .281, .025),
        folded_profile(.938, -.337, -.270, .413, .048),
        folded_profile(.942, -.354, -.287, .474, .073),
    ], trim)
    joined_worktop(group, body, RECEPTION_TOP, folded_worktop_outline)
    drafts.loft(group, "Raised writing ledge riser", [
        folded_profile(.798, -.338, -.081, .772, 0),
        folded_profile(.804, -.343, -.077, .875, .096),
    ], body)
    drafts.loft(group, "Stepped visitor worktop", [
        folded_profile(.807, -.343, -.070, .856, .081),
        folded_profile(.843, -.372, -.049, .889, .105),
        folded_profile(.843, -.371, -.047, .919, .137),
        folded_profile(.831, -.360, -.058, .929, .132),
    ], body)
    box(group, "Under-counter cable channel", (0, -.105, .617), (1.614, .082, .086), trim, .011)
    box(group, "Single recessed storage case", (-.679, -.032, .348), (.405, .390, .537), body, .022)
    box(group, "Storage toe recess", (-.679, -.021, .057), (.352, .339, .114), trim, .012)
    for height in (.270, .438):
        box(group, "Flush drawer front", (-.679, .171, height), (.342, .024, .147), body, .009)
        box(group, "Inset line pull", (-.679, .185, height + .032), (.133, .013, .016), trim, .005)
    box(group, "Opposite folded blade support", (.787, .016, .341), (.090, .367, .618), body, .013)
    box(group, "Blade shoe", (.787, .010, .017), (.102, .349, .034), trim, .009)
    box(group, "Visitor document pad", (-.157, -.209, .934), (.293, .147, .010), trim, .008)
    box(group, "Document on low counter", (.715, -.184, .803), (.165, .114, .009), "Cream control", .006)
    box(group, "Desk intercom", (-.408, .080, .799), (.152, .110, .038), "Soft black", .009)
    box(group, "Intercom call button", (-.450, .098, .820), (.027, .026, .009), trim, .004)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    drafts.PALETTE = PALETTE
    drafts.create_palette()
    for folder in ("Icons", "Models", "Textures"):
        (PACKAGE / folder).mkdir(parents=True, exist_ok=True)
    paints = {"Bench case": "FF0000", "Bench hardware": "00FF00",
              "Reception wood": "FF0000", "Reception trim": "00FF00",
              "Pod housing": "FF0000", "Pod frame": "00FF00",
              "Folded shell": "FF0000", "Folded accent": "00FF00"}
    drafts.write_palette(PACKAGE / "Textures/StaffDeskPaint.png",
                         (paints.get(name, swatch[0]) for name, swatch in PALETTE.items()))
    drafts.write_palette(PACKAGE / "Textures/StaffDeskExtra.png",
                         ("1EBA00" if name.startswith("Indicator") else "3700FF" if name in paints else "1E0000"
                          for name in PALETTE))
    styles = (
        ("Electronics Service Bench", electronics_service_bench, .30, (1.6, -3.8, 2.25), 1.74),
        ("Curved Walnut Reception", curved_walnut_reception, .48, (2.2, -4.0, 2.45), 2.42),
        ("Slim Operations Pod", slim_operations_pod, .28, (1.25, -3.5, 2.3), 1.68),
        ("Folded-Shell Reception", folded_shell_reception, .47, (2.0, -3.7, 2.45), 2.42),
    )
    with TemporaryDirectory(prefix="siee-staff-desks-") as scratch:
        drafts.EXPORTS = Path(scratch)
        for title, model, height, view, width in styles:
            asset = title.replace(" ", "_")
            scene, group = drafts.create_asset(title, asset, model)
            drafts.export_asset(scene, group, asset)
            mesh = drafts.EXPORTS / f"{asset}.obj"
            (PACKAGE / "Models" / mesh.name).write_text(game_obj(mesh), encoding="utf-8")
            if model is slim_operations_pod:
                screen = asset + "_Display"
                drafts.export_asset(scene, group, screen, part="screen")
                mesh = drafts.EXPORTS / f"{screen}.obj"
                (PACKAGE / "Models" / mesh.name).write_text(game_obj(mesh, palette=False), encoding="utf-8")
            drafts.studio(scene, (0, 0, height), view, width, (256, 256))
            scene.render.film_transparent = True
            scene.render.image_settings.color_mode = "RGBA"
            for item in scene.collection.children[scene.name + " lighting"].objects:
                if item.type == "MESH":
                    item.hide_render = True
            icon = f"Icons/{asset}.png"
            scene.render.filepath = str(PACKAGE / icon)
            bpy.ops.render.render(write_still=True, scene=scene.name)
            scene.render.filepath = f"//../Furniture/Enterprise Edition Staff/{icon}"
    bpy.context.window.scene = bpy.data.scenes[styles[0][0]]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Staff Desk Drafts.blend"))


if __name__ == "__main__":
    build()
