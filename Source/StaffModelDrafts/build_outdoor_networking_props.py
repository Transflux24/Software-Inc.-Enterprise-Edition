"""Build the exterior networking props and their icons with Blender 4.2."""

from math import cos, pi, sin
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_station_clutter import PACKAGES, SOURCE, box, disc, drafts, export_prop, tube


def galvanized_lattice_tower(group):
    angles = (-pi / 2, pi / 6, 5 * pi / 6)
    bays = [[(radius * cos(a), radius * sin(a), height) for a in angles] for radius, height in
            ((.371, .055), (.296, .548), (.222, 1.042), (.148, 1.535), (.074, 2.028))]
    for i in range(3):
        x, y, _ = bays[0][i]
        box(group, "Rubber isolation pad", (x, y, .009), (.116, .116, .018), "Black", .004)
        box(group, "Galvanized foot plate", (x, y, .027), (.121, .121, .025), "Trim", .003)
        for dx, dy in ((-.037, -.037), (.037, .037)):
            disc(group, "Standing anchor bolt", (x + dx, y + dy, .047), .011, .019, "Steel", sides=6)
        tube(group, "Continuous tapered tower leg", [bay[i] for bay in bays], .020, "Body", 2)
    for bay in bays:
        for i in range(3):
            tube(group, "Triangular horizontal tie", [bay[i], bay[(i + 1) % 3]], .011, "Trim", 1)
    for bottom, top in zip(bays, bays[1:]):
        for i in range(3):
            following = (i + 1) % 3
            tube(group, "Galvanized diagonal brace", [bottom[i], top[following]], .010, "Body", 1)
            tube(group, "Reverse diagonal brace", [bottom[following], top[i]], .010, "Trim", 1)

    disc(group, "Upper mast collar", (0, 0, 2.041), .094, .044, "Trim", sides=12)
    tube(group, "Aerial mast", [(0, 0, 2.034), (0, 0, 2.320)], .023, "Body", 2)
    tube(group, "Horizontal aerial boom", [(0, -.369, 2.270), (0, .392, 2.270)], .018, "Trim", 2)
    for y, span in ((-.322, .300), (-.219, .370), (-.113, .436), (.015, .492), (.163, .585), (.321, .817)):
        box(group, "Aerial element saddle", (0, y, 2.276), (.052, .037, .030), "Trim", .004)
        tube(group, "Crosswise aerial element", [(-span / 2, y, 2.282), (span / 2, y, 2.282)],
             .011 if y < .2 else .013, "Body", 2)
    box(group, "Sealed aerial feed box", (.028, .153, 2.243), (.085, .087, .069), "Black", .009)
    cable = [(.040, .185, 2.223), (.072, .153, 2.160), (.078, .074, 2.038)]
    for bay in reversed(bays[:-1]):
        x, y, z = bay[1]
        cable.append((x + .019, y + .019, z + .065))
        box(group, "Cable clip", (x + .012, y + .013, z + .05),
            (.029, .035, .027), "Steel", .003)
    cable.extend(((.377, .184, .084), (.333, .225, .041), (.292, .231, .029)))
    tube(group, "Dark feed cable down the tower leg", cable, .010, "Black", 2)


def panel_antenna_mast(group):
    box(group, "Square isolation pad", (0, 0, .013), (.545, .545, .026), "Black", .015)
    box(group, "Square galvanized mast base", (0, 0, .040), (.535, .535, .039), "Body", .012)
    for x in (-.203, .203):
        for y in (-.203, .203):
            disc(group, "Mast foundation washer", (x, y, .064), .035, .011, "Steel", sides=12)
            disc(group, "Mast foundation bolt", (x, y, .079), .022, .024, "Trim", sides=6)
    disc(group, "Reinforced pole socket", (0, 0, .106), .122, .108, "Body", sides=16)
    angles = tuple(2 * pi * i / 20 for i in range(20))
    pole = drafts.loft(group, "Tapered charcoal pole", [
        [(radius * cos(a), radius * sin(a), z) for a in angles] for radius, z in
        ((.073, .12), (.067, .44), (.050, 1.32), (.044, 2.255), (.045, 2.291))
    ], "Body")
    for face in pole.data.polygons:
        face.use_smooth = len(face.vertices) == 4
    disc(group, "Spun pole cap", (0, 0, 2.304), .053, .032, "Body", sides=16)
    for z in (1.775, 2.106):
        disc(group, "Antenna cluster mounting collar", (0, 0, z), .076, .033, "Steel", sides=12)

    for angle in (-pi / 2, pi / 6, 5 * pi / 6):
        def point(radius, z):
            return (radius * cos(angle), radius * sin(angle), z)

        for z in (1.822, 2.075):
            tube(group, "Galvanized radial mounting arm", [point(.052, z), point(.179, z)], .022, "Steel", 1)
        rotation = (0, 0, angle - pi / 2)
        box(group, "Dark antenna back plate", point(.166, 1.962), (.152, .039, .433), "Body", .006, rotation)
        box(group, "Off-white directional panel", point(.194, 1.966), (.181, .071, .453), "Trim", .020, rotation)
        box(group, "Panel feed gland", point(.187, 1.727), (.047, .032, .043), "Body", .006, rotation)
        tube(group, "Panel antenna cable loop", [point(.187, 1.725), point(.191, 1.64),
             point(.153, 1.595), point(.102, 1.606), point(.060, 1.663)], .011, "Black", 2)
    tube(group, "Bundled feed down the mast", [(.039, -.040, 1.682), (.048, -.042, 1.552),
         (.049, -.043, .957), (.056, -.046, .281), (.074, -.061, .163), (.110, -.087, .110)], .009, "Black", 2)
    for z in (.38, .93, 1.46):
        box(group, "Pole cable strap", (.044, -.036, z), (.036, .035, .026), "Steel", .003)


def low_profile_receiver_dish(group):
    box(group, "Pedestal isolation pad", (0, .023, .010), (.495, .444, .020), "Black", .010)
    box(group, "Galvanized dish pedestal base", (0, .023, .032), (.507, .456, .028), "Trim", .010)
    for x in (-.193, .193):
        for y in (-.140, .186):
            disc(group, "Pedestal bolt", (x, y, .051), .025, .018, "Steel", sides=8)
    disc(group, "Short steel pedestal", (0, .023, .150), .073, .212, "Trim", sides=16)
    box(group, "Adjustable tilt bracket", (0, .025, .248), (.182, .105, .078), "Trim", .010)
    for x in (-.059, .059):
        tube(group, "Braced dish mount", [(x, .029, .247), (x, .037, .302),
             (x, .052, .388)], .020, "Trim", 1)

    center = Vector((0, .030, .411))
    normal = Vector((0, -.80, .60))
    upright = Vector((0, .60, .80))
    radius = .320

    def point(r, angle, thickness=0):
        height = .100 * (r / radius) ** 2 + thickness
        return center + Vector((r * cos(angle), 0, 0)) + upright * (r * sin(angle)) + normal * height

    angles = tuple(2 * pi * i / 32 for i in range(32))
    fractions = (.04, .32, .59, .82, 1)
    back = [[point(radius * fraction, a, -.022) for a in angles] for fraction in fractions]
    front = [[point(radius * fraction, a) for a in angles] for fraction in reversed(fractions)]
    reflector = drafts.loft(group, "Concave receiver dish", back + front, "Body")
    for face in reflector.data.polygons:
        face.use_smooth = len(face.vertices) == 4
    tube(group, "Rolled reflector rim", [point(radius, a, -.005) for a in (*angles, angles[0])], .009, "Body", 1)
    for angle in (-pi / 2, pi / 6, 5 * pi / 6):
        tube(group, "Rear reflector brace", [point(radius * f, angle, -.027) for f in (.12, .41, .71, .91)],
             .014, "Trim", 1)

    focus = center + normal * .254
    tube(group, "Receiver support arm", [point(.245, -pi / 2, -.011), (.0, -.270, .256),
         (.0, -.298, .395), focus + normal * .030], .023, "Trim", 2)
    tube(group, "Receiver head", [focus - normal * .025, focus + normal * .052], .035, "Steel", 2)
    tube(group, "Dark signal cable", [focus + Vector((.023, 0, -.021)), (.022, -.285, .386),
         (.022, -.264, .249), (.022, -.104, .144), (.022, -.041, .060)], .008, "Black", 2)


def weatherproof_junction_box(group):
    for x in (-.177, .177):
        box(group, "Wall mounting strip", (x, -.085, .021), (.041, .018, .371), "Trim", .004)
        for z in (-.143, .181):
            box(group, "Exposed mounting bolt", (x, -.096, z), (.013, .010, .014), "Steel", .002)
    box(group, "Weatherproof enclosure", (0, -.120, .020), (.329, .068, .318), "Body", .013)
    box(group, "Dark weather gasket", (0, -.157, .020), (.307, .012, .295), "Black", .010)
    box(group, "Chamfered enclosure door", (0, -.173, .020), (.288, .026, .275), "Body", .011)
    box(group, "Folded rain lip", (0, -.136, .183), (.366, .111, .031), "Trim", .006)
    for z in (-.054, .092):
        box(group, "Recessed over-center latch", (.123, -.190, z), (.039, .016, .043), "Trim", .005)
        box(group, "Latch lever", (.124, -.200, z + .003), (.025, .010, .021), "Steel", .003)
        box(group, "Hinge knuckle", (-.147, -.174, z), (.021, .027, .037), "Trim", .006)
    box(group, "Small enclosure label", (-.050, -.189, .069), (.081, .004, .039), "Paper", .003)
    box(group, "Label marking", (-.050, -.192, .073), (.056, .003, .010), "Ink", .001)

    disc(group, "Conduit gland", (-.057, -.130, -.145), .029, .029, "Trim", sides=14)
    tube(group, "Short conduit drop", [(-.057, -.130, -.147), (-.057, -.130, -.212),
         (-.061, -.112, -.252), (-.061, -.110, -.330)], .017, "Trim", 2)
    box(group, "Conduit wall clip backing", (-.061, -.088, -.294), (.068, .018, .029), "Body", .003)
    box(group, "Conduit saddle", (-.061, -.115, -.294), (.063, .028, .026), "Steel", .006)


def pad_mounted_telecom_cabinet(group):
    box(group, "Cast concrete equipment plinth", (0, .013, .047), (.896, .574, .094), "Neutral stage", .015)
    box(group, "Recessed mounting curb", (0, -.011, .107), (.748, .437, .036), "Trim", .009)
    box(group, "Molded base joint", (0, -.013, .130), (.762, .444, .021), "Black", .004)
    box(group, "Muted green steel cabinet", (0, -.014, .469), (.755, .442, .684), "Body", .015)
    drafts.loft(group, "Folded rain cap", [
        drafts.ring(.791, -.251, .218, .022, .797),
        drafts.ring(.792, -.251, .218, .022, .826),
        drafts.ring(.761, -.235, .201, .021, .849),
    ], "Body")
    box(group, "Recess beneath the rain lip", (0, -.241, .794), (.751, .009, .015), "Trim", .003)

    box(group, "Double-door gasket recess", (0, -.237, .466), (.703, .015, .611), "Black", .012)
    for side in (-1, 1):
        x = side * .174
        box(group, "Recessed steel access door", (x, -.247, .464), (.331, .025, .580), "Body", .010)
        for z in (.291, .639):
            box(group, "Outer hinge barrel", (side * .340, -.257, z), (.027, .021, .064), "Trim", .006)
        box(group, "Recessed pull pocket", (side * .063, -.262, .471), (.062, .009, .106), "Trim", .010)
        box(group, "Inset pull grip", (side * .063, -.269, .471), (.023, .010, .069), "Steel", .004)
        for z in (.671, .694, .717):
            box(group, "Dark inset vent slot", (x, -.261, z), (.208, .005, .011), "Black", .002)
            box(group, "Pressed louver edge", (x, -.265, z + .006), (.216, .007, .006), "Trim", .002)
    box(group, "Small equipment placard", (-.190, -.261, .574), (.094, .006, .042), "Paper", .003)
    box(group, "Placard identification stripe", (-.190, -.265, .576), (.065, .004, .009), "Ink", .001)

    disc(group, "Service conduit sleeve", (.339, .240, .107), .046, .033, "Steel", sides=14)
    tube(group, "Rear conduit elbow", [(.287, .208, .298), (.320, .242, .285),
         (.339, .249, .251), (.339, .249, .189), (.339, .246, .100)], .024, "Trim", 2)
    box(group, "Rear conduit knockout collar", (.279, .208, .298), (.062, .035, .065), "Steel", .008)
    for x in (-.404, .404):
        disc(group, "Plinth anchor head", (x, -.244, .098), .019, .010, "Steel", sides=8)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    with TemporaryDirectory(prefix="siee-outdoor-networking-") as scratch:
        drafts.EXPORTS = Path(scratch)
        _, tower = export_prop(PACKAGES["Staff"], "Galvanized Lattice Tower", galvanized_lattice_tower,
                               "A2B1B8", "5F747E", 2.64, (.85, -3.15, 1.28), (0, 0, 1.15))
        assert all(abs(x) <= .475 and 0 <= y <= 2.35 and abs(z) <= .475 for x, y, z in tower)
        _, mast = export_prop(PACKAGES["Staff"], "Panel Antenna Mast", panel_antenna_mast,
                              "465158", "DADDD9", 2.64, (.79, -3.10, 1.08), (0, 0, 1.15))
        assert all(abs(x) <= .475 and 0 <= y <= 2.35 and abs(z) <= .475 for x, y, z in mast)
        _, dish = export_prop(PACKAGES["Staff"], "Low-Profile Receiver Dish", low_profile_receiver_dish,
                              "DEDCD2", "66757D", .95, (.68, -2.85, 1.54), (0, 0, .365))
        assert all(abs(x) <= .375 and 0 <= y <= .77 and abs(z) <= .375 for x, y, z in dish)
        _, box_verts = export_prop(PACKAGES["Staff"], "Weatherproof Junction Box", weatherproof_junction_box,
                                   "B7B9A9", "586467", .70, (.56, -2.95, .96), (0, -.127, -.062),
                                   bottom_height=-.330)
        assert all(abs(x) <= .202 and -.349 <= y <= .210 and .075 <= z <= .212 for x, y, z in box_verts)
        _, cabinet = export_prop(PACKAGES["Staff"], "Pad-Mounted Telecom Cabinet", pad_mounted_telecom_cabinet,
                                 "697A69", "49595B", 1.36, (1.43, -2.84, 1.29), (0, 0, .416))
        assert all(abs(x) <= .465 and 0 <= y <= .87 and abs(z) <= .325 for x, y, z in cabinet)
    bpy.context.window.scene = bpy.data.scenes["Galvanized Lattice Tower"]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Outdoor Networking Props Drafts.blend"))


if __name__ == "__main__":
    build()
