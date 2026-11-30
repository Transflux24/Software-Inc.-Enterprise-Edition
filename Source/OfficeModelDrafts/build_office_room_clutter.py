"""Build office floor and shelf clutter with Blender 4.2."""

from math import cos, pi, sin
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


def archive_box_stack(group):
    for number, (width, depth, base, height, x, y, angle, label_width) in enumerate((
        (.378, .302, 0, .240, 0, 0, 0, .089),
        (.335, .271, .240, .222, .013, .009, .071, .064),
    )):
        frame = ((x, y, base), (0, 0, angle))
        part = drafts.framed_box
        part(group, "Folded cardboard box", frame, (0, 0, (height - .020) / 2),
             (width, depth, height - .020), "Oak laminate", .005)
        part(group, "Overhanging removable lid", frame, (0, 0, height - .015),
             (width + .016, depth + .016, .030), "Oak face", .005)
        part(group, "Pressed lid seam", frame, (0, -depth / 2 - .002, height - .031),
             (width - .020, .003, .0035), "Oak edge")
        part(group, "Recessed handhold", frame, (0, -depth / 2 - .001, height - .066),
             (.104, .003, .029), "Dark tobacco", .008)
        part(group, "Folded handhold lip", frame, (0, -depth / 2 - .003, height - .054),
             (.090, .004, .008), "Oak face", .003)
        side = -1 if number == 0 else 1
        x_label = side * .100
        part(group, "Card index label", frame, (x_label, -depth / 2 - .0015, height - .133),
             (label_width, .003, .045), "Paper", .003)
        for z in (height - .125, height - .137):
            part(group, "Index rule", frame, (x_label, -depth / 2 - .0034, z),
                 (label_width * .68, .001, .003), "Paper ink")
        part(group, "Side folded corner", frame, (width / 2 + .0005, depth / 2 - .029, height / 2),
             (.0025, .006, height - .067), "Oak edge", .001)


def copy_paper_and_toner(group):
    box = drafts.box
    box(group, "Wrapped lower ream", (-.056, 0, .018), (.170, .133, .036), "Paper", .003)
    box(group, "Lower ream wrapper stripe", (-.056, -.0675, .019), (.167, .003, .019), "Navy plastic", .002)
    box(group, "Lower wrapper paper-size label", (-.102, -.069, .019), (.042, .001, .013), "Paper", .002)
    box(group, "Exposed upper paper stack", (-.053, -.003, .050), (.164, .125, .028),
        "Frosted ivory", .0025, rotation=(0, 0, -.056))
    for z in (.045, .049, .053, .057):
        box(group, "Exposed paper edge", (-.054, -.0665, z), (.148, .001, .0010), "Paper", rotation=(0, 0, -.056))
    box(group, "Open wrapper flap", (-.057, -.074, .037), (.164, .027, .005),
        "Navy plastic", .002, rotation=(.24, 0, 0))
    box(group, "Toner carton", (.095, .004, .037), (.091, .160, .074), "Graphite detail", .004)
    box(group, "Carton lid seam", (.095, .065, .0745), (.087, .003, .002), "Black rubber", .001)
    box(group, "Toner label", (.096, -.024, .0745), (.077, .068, .002), "Paper", .002)
    box(group, "Toner label band", (.096, -.047, .076), (.071, .010, .0015), "Navy plastic", .001)
    for x in (.072, .078, .085, .093, .097):
        box(group, "Printed barcode line", (x, -.013, .076), (.002, .012, .001), "Paper ink")


def paper_tube(group, position, height, radius, material):
    rings = []
    for r, z in ((radius, 0), (radius, height), (radius - .003, height),
                 (radius - .003, height - .041)):
        rings.append([(r * cos(i * 2 * pi / 20), r * sin(i * 2 * pi / 20), z) for i in range(20)])
    tube = drafts.loft(group, "Open drawing tube", rings, material)
    tube.location = position


def rolled_plan_bin(group):
    rim = "Bench frame"
    drafts.loft(group, "Open powder-coated plan bin",
                [drafts.ring(w, -d / 2, d / 2, corner, h)
                 for w, d, corner, h in ((.242, .226, .016, 0), (.272, .250, .017, .326),
                                         (.255, .233, .016, .326), (.221, .205, .015, .017))],
                "Off-white laminate")
    drafts.loft(group, "Rolled rim",
                [drafts.ring(w, -d / 2, d / 2, .016, h)
                 for w, d, h in ((.273, .251, .316), (.278, .256, .320), (.278, .256, .330),
                                  (.268, .246, .334), (.253, .231, .332), (.252, .230, .320))],
                rim, cap_start=False, cap_end=False)
    drafts.box(group, "File label holder", (0, -.116, .254), (.094, .014, .047), rim, .005)
    drafts.box(group, "Plan bin label", (0, -.124, .254), (.076, .004, .033), "Paper", .003)
    drafts.box(group, "Plan title line", (-.005, -.126, .257), (.050, .001, .003), "Paper ink", .0005)
    for x, y, height, radius, material in (
        (-.066, .054, .602, .038, "Oak face"),
        (.054, .039, .642, .032, "Paper"),
        (-.014, -.050, .511, .042, "Paper"),
        (.068, -.053, .548, .030, "Oak laminate"),
        (-.088, -.043, .474, .024, "Paper"),
    ):
        paper_tube(group, (x, y, .018), height, radius, material)
        drafts.disc(group, "Inner roll shadow", (x, y, height - .020), radius - .005,
                    .003, "Fixed tobacco", sides=20)


def work_bag(group):
    box = drafts.box
    fabric = "Navy plastic"
    trim = "Bench frame"
    drafts.loft(group, "Soft padded laptop bag",
                [drafts.ring(w, f, b, corner, z) for w, f, b, corner, z in (
                    (.307, -.065, .060, .025, 0), (.343, -.079, .071, .028, .024),
                    (.352, -.075, .074, .026, .083), (.341, -.071, .060, .031, .211),
                    (.312, -.058, .050, .028, .249),
                )], fabric)
    box(group, "Front gusset patch", (0, -.073, .108), (.282, .019, .142), fabric, .009)
    box(group, "Front pocket zipper", (0, -.083, .157), (.253, .006, .014), "Graphite detail", .004)
    box(group, "Metal zipper pull", (.084, -.089, .145), (.027, .007, .009), "Fixed silver", .003)
    box(group, "Top zipper seam", (0, -.007, .248), (.279, .015, .007), "Black rubber", .003)
    for y in (-.030, .027):
        drafts.tube(group, "Padded carry handle",
                    [(-.066, y, .234), (-.052, y, .282), (-.029, y, .294),
                     (.032, y, .294), (.052, y, .280), (.064, y, .234)], .007, trim, 1)
    shoulder = [(-.154, .046, .202), (-.136, .064, .113), (-.059, .080, .046),
                (.022, .083, .044), (.106, .076, .114), (.150, .049, .201)]
    for start, end in zip(shoulder, shoulder[1:]):
        drafts.beam(group, "Folded shoulder strap", Vector(start), Vector(end), (.009, .020), trim)
    box(group, "Shoulder strap adjuster", (.027, .088, .047), (.041, .010, .020), "Fixed silver", .004)


def open_equipment_tote(group):
    box = drafts.box
    shell, trim = "Off-white laminate", "Bench frame"
    drafts.loft(group, "Tapered plastic tote", [
        drafts.ring(w, -d / 2, d / 2, corner, z)
        for w, d, corner, z in ((.348, .228, .022, 0), (.400, .274, .024, .162),
                                (.380, .254, .022, .162), (.326, .206, .020, .020))
    ], shell)
    drafts.loft(group, "Molded carry rim", [
        drafts.ring(w, -d / 2, d / 2, .024, z)
        for w, d, z in ((.397, .271, .149), (.409, .283, .156), (.409, .283, .173),
                        (.380, .254, .173), (.376, .250, .157))
    ], trim, cap_start=False, cap_end=False)
    for x in (-.201, .201):
        box(group, "Recessed side grip", (x, 0, .142), (.006, .085, .030), "Graphite detail", .008)
    for x in (-.151, -.103, .103, .151):
        box(group, "Molded front rib", (x, -.124, .084), (.015, .013, .109), shell, .004,
            rotation=(.14, 0, 0))
    box(group, "Inventory label", (.006, -.128, .112), (.089, .005, .035), "Paper", .002)
    box(group, "Printed label rule", (.002, -.131, .115), (.059, .001, .003), "Paper ink")
    box(group, "Protective foam insert", (0, -.019, .043), (.306, .158, .044), "Graphite detail", .008)
    box(group, "Raised keyboard rest", (0, .073, .098), (.258, .046, .079), "Graphite detail", .007)

    keyboard = ((0, .075, .179), .98)
    part = drafts.framed_box
    part(group, "Spare keyboard case", keyboard, (0, 0, 0), (.330, .105, .021), "Frosted ivory", .006)
    part(group, "Inset keywell", keyboard, (0, .003, .011), (.314, .082, .005), "90s dark detail", .003)
    for row in range(4):
        columns = range(12) if row < 3 else (0, 1, 2, 9, 10, 11)
        for column in columns:
            part(group, "Keyboard key", keyboard, (-.144 + column * .018, .029 - row * .017, .015),
                 (.014, .012, .005), "90s keys", .0018)
        for x in (.095, .118, .141):
            part(group, "Number pad key", keyboard, (x, .029 - row * .017, .015),
                 (.016, .012, .005), "90s keys", .0018)
    part(group, "Space bar", keyboard, (-.041, -.022, .015), (.098, .012, .005), "90s keys", .0018)

    for level in range(3):
        points = [(-.105 + .046 * cos(i * 2 * pi / 24), -.023 + .032 * sin(i * 2 * pi / 24),
                   .071 + level * .008) for i in range(25)]
        drafts.tube(group, "Coiled cable loop", points, .0043, "Black rubber", 1)
    drafts.tube(group, "Loose cable end", [(-.061, -.023, .087), (-.048, -.041, .085),
                                          (-.060, -.064, .076), (-.082, -.075, .073)],
                .004, "Black rubber", 1)
    box(group, "Cable connector", (-.085, -.077, .072), (.019, .012, .010), "Fixed silver", .002)

    box(group, "Spare power strip", (.071, -.020, .083), (.155, .046, .036), "Frosted ivory", .004)
    for x in (.023, .062, .101):
        box(group, "Socket recess", (x, -.020, .101), (.030, .031, .002), "90s dark detail", .005)
        for dx in (-.005, .005):
            box(group, "Socket slot", (x + dx, -.019, .1025), (.003, .010, .002), "Black rubber")
    box(group, "Power-strip switch", (.133, -.020, .102), (.013, .017, .004), "Muted red control", .002)


def office_supply_trolley(group):
    box = drafts.box
    paint, frame = "Off-white laminate", "Bench frame"
    for x in (-.187, .187):
        for y in (-.109, .109):
            box(group, "Tubular upright", (x, y, .335), (.022, .022, .519), frame, .004)
            box(group, "Swivel fork", (x, y, .056), (.028, .038, .043), "Fixed silver", .005)
            drafts.disc(group, "Rubber caster", (x, y, .031), .031, .019, "Black rubber",
                         angle=pi / 2, sides=18)
            drafts.disc(group, "Caster hub", (x, y - .010, .031), .012, .004, "Fixed silver",
                         angle=pi / 2, sides=14)
    for base in (.136, .555):
        box(group, "Shelf pan", (0, 0, base), (.447, .274, .028), paint, .007)
        for x in (-.219, .219):
            box(group, "Shelf side lip", (x, 0, base + .022), (.014, .272, .032), paint, .003)
        for y in (-.132, .132):
            box(group, "Shelf end lip", (0, y, base + .022), (.429, .014, .032), paint, .003)
    drafts.tube(group, "Loop push handle", [(.194, -.104, .568), (.227, -.104, .655),
                                            (.247, -.089, .685), (.247, .089, .685),
                                            (.227, .104, .655), (.194, .104, .568)],
                .012, frame, 2)
    drafts.tube(group, "Rubber handle sleeve", [(.247, -.068, .685), (.247, .068, .685)],
                .015, "Black rubber", 2)

    for index, z in enumerate((.169, .206)):
        box(group, "Paper pack on lower tier", (-.103, .002, z), (.151, .113, .037), "Paper", .003)
        box(group, "Paper wrapper band", (-.103, -.055, z), (.146, .003, .022),
            "Navy plastic" if index == 0 else "Sage shadow", .002)
    box(group, "Box of supplies", (.090, .037, .195), (.137, .105, .085), "Fixed tobacco", .003)
    box(group, "Box inventory label", (.091, -.0165, .193), (.075, .0025, .033), "Paper", .002)

    box(group, "Shallow organizer tray", (-.068, -.007, .580), (.220, .159, .025), "Sage plastic", .004)
    for y in (-.081, .067):
        box(group, "Organizer long lip", (-.068, y, .600), (.212, .011, .036), "Sage plastic", .003)
    for x in (-.173, -.062, .037):
        box(group, "Organizer divider", (x, -.007, .600), (.009, .146, .036), "Sage plastic", .003)
    box(group, "Index-card pack", (-.114, -.006, .603), (.070, .086, .025), "Paper", .002)
    box(group, "Index-card wrapper", (-.114, -.020, .616), (.071, .026, .003), "Muted ochre", .001)
    for x in (-.031, -.008, .013):
        drafts.tube(group, "Marker in organizer", [(x, -.056, .600), (x, .038, .600)],
                    .0054, "Workstation keys", 1)
        drafts.tube(group, "Marker cap", [(x, .026, .600), (x, .047, .600)],
                    .0062, "Graphite detail", 1)
    box(group, "Small stationery carton", (.107, .025, .609), (.096, .105, .062), "Paper", .003)
    box(group, "Stationery label band", (.107, -.028, .607), (.084, .003, .020), "Sage shadow", .002)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    drafts.create_palette()
    models = (
        ("Archive Box Stack", archive_box_stack, (0, 0, .230), (.9, -2.2, 1.75), .655),
        ("Copy Paper and Toner", copy_paper_and_toner, (0, 0, .030), (.62, -1.75, 1.9), .347),
        ("Rolled Plan Bin", rolled_plan_bin, (0, 0, .325), (.86, -2.2, 1.6), .750),
        ("Work Bag", work_bag, (0, 0, .145), (.7, -2.05, 1.65), .465),
        ("Open Equipment Tote", open_equipment_tote, (0, 0, .115), (.70, -1.55, 2.7), .530),
        ("Office Supply Trolley", office_supply_trolley, (0, 0, .335), (.86, -2.15, 1.48), .925),
    )
    with TemporaryDirectory(prefix="siee-office-room-clutter-") as directory:
        drafts.EXPORTS = Path(directory)
        for title, model, center, view, width in models:
            filename = title.replace(" ", "_")
            scene, group = drafts.create_asset(title, filename, model)
            drafts.export_asset(scene, group, filename)
            mesh = drafts.EXPORTS / (filename + ".obj")
            (PACKAGE / "Models" / mesh.name).write_text(game_obj(mesh), encoding="utf-8")

            drafts.studio(scene, center, view, width, (128, 128))
            scene.render.film_transparent = True
            scene.render.image_settings.color_mode = "RGBA"
            for fixture in scene.collection.children[scene.name + " lighting"].objects:
                if fixture.type == "MESH":
                    fixture.hide_render = True
            icon = filename + ".png"
            scene.render.filepath = str(PACKAGE / "Icons" / icon)
            bpy.ops.render.render(write_still=True, scene=scene.name)
            scene.render.filepath = "//../Furniture/Enterprise Edition Office/Icons/" + icon

        bpy.context.window.scene = bpy.data.scenes["Open Equipment Tote"]
        bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Office Room Clutter Drafts.blend"))


if __name__ == "__main__":
    build()
