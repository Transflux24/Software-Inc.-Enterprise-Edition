"""Build the timber courtyard furniture, planted trough, and enamel BBQ."""

from math import cos, pi, radians, sin
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_station_clutter import PACKAGES, SOURCE, box, disc, drafts, export_prop, tube


def slatted_seat(group, bench):
    width = 1.48 if bench else .412
    half_frame = .682 if bench else .177
    seat_top = .443 if bench else .390
    back = .277 if bench else .191
    front = -.191 if bench else -.181
    back_top = .830 if bench else .680
    for x in (-half_frame, half_frame):
        box(group, "Galvanized foot", (x, front + .030, .014), (.076 if bench else .057, .085, .028), "Trim", .006)
        box(group, "Galvanized foot", (x, back - .037, .014), (.076 if bench else .057, .085, .028), "Trim", .006)
        tube(group, "Galvanized side frame", [
            (x, front + .030, .022), (x, front + .058, seat_top - .063),
            (x, back - .054, seat_top - .063), (x, back - .037, .022),
        ], .022 if bench else .017, "Trim", 1)
        tube(group, "Raked back support", [
            (x, back - .054, seat_top - .070), (x, back - .015, back_top - .064),
            (x, back + .014, back_top - .035),
        ], .024 if bench else .018, "Trim", 1)
        arm = seat_top + (.190 if bench else .143)
        tube(group, "Rounded galvanized arm", [
            (x, front + .080, seat_top - .048), (x, front + .048, arm - .039),
            (x, front + .069, arm - .015), (x, back - .062, arm - .015),
            (x, back - .031, arm - .038),
        ], .017 if bench else .013, "Trim", 1)
        box(group, "Timber arm cap", (x, (front + back) * .47, arm),
            (.066 if bench else .046, .224 if bench else .184, .024), "Body", .009)

    for index in range(5):
        y = front + .030 + index * (.081 if bench else .069)
        box(group, "Rounded timber seat slat", (0, y, seat_top - .017),
            (width, .069 if bench else .058, .034), "Body", .008)
        for x in (-half_frame, half_frame):
            disc(group, "Recessed slat fastener", (x, y, seat_top + .0003), .006, .0014, "Steel", sides=8)
    for index in range(4):
        z = back_top - .033 - index * (.083 if bench else .055)
        y = back - .020 - (back_top - z) * .14
        box(group, "Timber back slat", (0, y, z), (width, .033, .070 if bench else .046),
            "Body", .007, (-.14, 0, 0))
    box(group, "Galvanized cross rail", (0, back - .074, seat_top - .088),
        (2 * half_frame, .047, .047), "Trim", .006)


def courtyard_lunch_table(group):
    for x in (-.633, .633):
        for side in (-1, 1):
            y = side * .308
            box(group, "Trestle foot", (x, y, .015), (.091, .090, .030), "Trim", .008)
            tube(group, "Galvanized trestle leg", [(x, y, .026), (x, side * .239, .590)], .026, "Trim", 1)
            box(group, "Apron mounting plate", (x, side * .240, .606), (.144, .104, .026), "Trim", .006)
        box(group, "Trestle crossbar", (x, 0, .595), (.068, .555, .063), "Trim", .008)
    box(group, "Low central stretcher", (0, 0, .300), (1.298, .050, .044), "Trim", .006)
    for index in range(7):
        y = (index - 3) * .113
        box(group, "Rounded timber tabletop board", (0, y, .640), (1.772, .103, .046), "Body", .009)
        for x in (-.706, .706):
            disc(group, "Flush carriage bolt", (x, y, .6633), .008, .002, "Steel", sides=10)


def concrete_trough(group):
    def ring(x, y, chamfer, z):
        return [
            (-x + chamfer, -y, z), (x - chamfer, -y, z), (x, -y + chamfer, z), (x, y - chamfer, z),
            (x - chamfer, y, z), (-x + chamfer, y, z), (-x, y - chamfer, z), (-x, -y + chamfer, z),
        ]

    drafts.loft(group, "Tapered cast-concrete trough and rim", [
        ring(.750, .238, .081, .027), ring(.786, .258, .075, .056), ring(.855, .294, .077, .423),
        ring(.849, .288, .069, .456), ring(.782, .232, .054, .456), ring(.762, .219, .052, .369),
    ], "Body", cap_end=False)
    drafts.loft(group, "Visible soil bed", [
        ring(.768, .225, .051, .364), ring(.766, .223, .052, .384),
    ], "Black")
    for x in (-.506, .506):
        box(group, "Recessed foot", (x, 0, .018), (.280, .424, .036), "Trim", .012)
    for x in (-.823, .823):
        box(group, "Cast seam", (x, 0, .285), (.006, .356, .010), "Trim", .002)

    rng = Random(196)
    for cx, cy, spread, height in (
        (-.600, .013, .206, .445), (-.306, -.025, .227, .540), (0, .050, .237, .505),
        (.315, -.041, .215, .534), (.596, .039, .195, .427),
    ):
        for index in range(21):
            angle = rng.uniform(0, 2 * pi)
            dx, dy = cos(angle), sin(angle)
            reach = rng.uniform(.25, 1) * spread
            rise = rng.uniform(.40, 1) * height
            width = rng.uniform(.010, .030)
            vertices = []
            for progress, width_factor in ((0, .66), (.44, 1), (.79, .43), (1, .035)):
                x = cx + dx * reach * progress ** 1.44
                y = cy + dy * reach * progress ** 1.44
                z = .381 + rise * (progress ** .80 - .13 * progress ** 3)
                y = max(-.294, min(.294, y))
                for side in (-1, 1):
                    vertices.append((x - dy * width * width_factor * side / 2,
                                     y + dx * width * width_factor * side / 2, z))
            faces = [(i, i + 1, i + 3, i + 2) for i in range(0, 6, 2)]
            blade = drafts.mesh_object(group, "Arching grass blade", vertices, faces, "Board" if index % 3 else "Green")
            thickness = blade.modifiers.new("Blade thickness", "SOLIDIFY")
            thickness.thickness = .0016
        for index in range(3):
            x = cx + rng.uniform(-.09, .09)
            y = cy + rng.uniform(-.08, .08)
            tip = .405 + height * rng.uniform(.85, 1.07)
            tube(group, "Dry seed stalk", [(x, y, .382), (x + .013, y, tip - .052), (x + .030, y, tip)], .0028, "Amber")
            tube(group, "Dry seed head", [(x + .012, y, tip - .050), (x + .030, y, tip)], .0075, "Paper", 1)


def enamel_cart_bbq(group):
    for x in (-.407, .407):
        for y in (-.211, .222):
            box(group, "Cart upright", (x, y, .450), (.051, .051, .676), "Trim", .009)
            if x < 0:
                wheel = disc(group, "Rubber cart wheel", (x - .032, y, .105), .105, .062, "Black", sides=20)
                wheel.rotation_euler = (0, pi / 2, 0)
                tube(group, "Wheel hub", [(x - .070, y, .105), (x - .060, y, .105)], .041, "Steel", 1)
            else:
                box(group, "Rubber floor pad", (x, y, .018), (.088, .085, .036), "Black", .010)
                box(group, "Cart foot post", (x, y, .094), (.049, .049, .141), "Trim", .005)
        box(group, "Lower frame crossmember", (x, 0, .272), (.055, .469, .064), "Trim", .007)
    for index in range(6):
        box(group, "Lower cart rack bar", (0, (index - 2.5) * .068, .274), (.823, .036, .026), "Trim", .005)

    box(group, "Rounded enamel firebox", (0, .009, .838), (.863, .568, .196), "Body", .073)
    box(group, "Brushed control fascia", (0, -.272, .833), (.813, .072, .128), "Trim", .018, (radians(-7), 0, 0))
    for x in (-.273, -.092, .092, .273):
        disc(group, "Knob bezel", (x, -.312, .845), .033, .010, "Steel", angle=pi / 2, sides=16)
        disc(group, "Burner control knob", (x, -.328, .845), .028, .024, "Black", angle=pi / 2, sides=16)
        box(group, "Knob indicator", (x, -.341, .854), (.006, .003, .018), "Paper", .001)
    box(group, "Dark grate recess", (0, .002, .937), (.779, .501, .024), "Black", .023)
    for index in range(19):
        x = (index - 9) * .039
        tube(group, "Steel cooking grate bar", [(x, -.229, .956), (x, .230, .956)], .007, "Trim")
    for y in (-.214, .209):
        box(group, "Grate edge rail", (0, y, .953), (.751, .020, .019), "Steel", .003)

    for x in (-.599, .599):
        box(group, "Folded side shelf", (x, .003, .902), (.316, .492, .039), "Trim", .014)
        for side in (-1, 1):
            box(group, "Shelf reinforcement", (x, side * .193, .875), (.311, .024, .043), "Steel", .005)
        for y in (-.154, -.077, 0, .077, .154):
            box(group, "Pressed shelf rib", (x, y, .922), (.223, .012, .006), "Steel", .003)
    for x in (-.326, .326):
        box(group, "Visible lid hinge", (x, .265, .980), (.082, .059, .088), "Trim", .016)
    box(group, "Raised curved enamel lid", (0, .298, 1.156), (.867, .155, .363),
        "Body", .074, (radians(13), 0, 0))
    box(group, "Pressed inner lid panel", (0, .235, 1.148), (.750, .027, .283),
        "Black", .052, (radians(13), 0, 0))
    tube(group, "Brushed lid pull", [(-.206, .337, 1.326), (-.197, .364, 1.391),
         (.197, .364, 1.391), (.206, .337, 1.326)], .018, "Steel", 2)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    finishes = ("B48754", "859499")
    with TemporaryDirectory(prefix="siee-courtyard-") as scratch:
        drafts.EXPORTS = Path(scratch)
        for title, model, colors, size, bounds in (
            ("Slatted Courtyard Bench", lambda group: slatted_seat(group, True), finishes, 1.72,
             (.784, 0, .884, -.380, .221)),
            ("Slatted Courtyard Chair", lambda group: slatted_seat(group, False), finishes, .99,
             (.219, 0, .712, -.250, .208)),
            ("Rectangular Lunch Table", courtyard_lunch_table, finishes, 1.99, (.902, 0, .675, -.403, .403)),
            ("Concrete Trough Planter", concrete_trough, ("AEA99A", "7B7669"), 1.99, (.876, 0, 1.05, -.325, .325)),
            ("Enamel Cart BBQ", enamel_cart_bbq, ("313A3C", "899799"), 1.79, (.777, 0, 1.43, -.455, .367)),
        ):
            _, vertices = export_prop(PACKAGES["Staff"], title, model, *colors, size)
            half_width, floor, top, rear, front = bounds
            assert all(abs(x) <= half_width and floor <= y <= top and rear <= z <= front
                       for x, y, z in vertices), title
    bpy.context.window.scene = bpy.data.scenes["Slatted Courtyard Bench"]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Courtyard Props Drafts.blend"))


if __name__ == "__main__":
    build()
