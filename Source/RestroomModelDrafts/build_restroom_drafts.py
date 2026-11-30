"""Generate the editable restroom scenes and Software Inc. furniture assets in Blender 4.2."""

import math
import struct
import zlib
from pathlib import Path

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
PACKAGE = SOURCE.parent / "Furniture" / "Enterprise Edition Restrooms"


# Material preview color, RGB paint mask, and the game's smoothness map value.
SWATCHES = {
    "Porcelain": ("ECE7DD", "FF0000", 78),
    "Seat": ("D9D1C2", "00FF00", 58),
    "Chrome": ("B3BBB9", None, 124),
    "Crevice": ("5F615D", None, 34),
    "Water": ("89AAB1", None, 93),
    "Stainless steel": ("AAB4B8", None, 112),
    "Steel underside": ("79858B", None, 83),
    "Bracket enamel": ("586267", "FF0000", 61),
    "Commercial seat": ("384043", "00FF00", 58),
    "Vanity cabinet": ("66847C", "FF0000", 51),
    "Vanity ceramic": ("E9E6DC", None, 76),
    "Spray droplets": ("C4E0E8", None, 120),
    "Brushed steel": ("BAC4C8", None, 117),
    "Brushed steel light": ("C4CDD0", None, 114),
    "Brushed steel shade": ("ABB7BC", None, 115),
    "Bin collar": ("374347", "FF0000", 62),
    "Molded plastic": ("63847B", "FF0000", 54),
    "Molded plastic rim": ("536F68", "D90000", 58),
    "Discarded paper": ("E0D9C6", None, 27),
    "Discarded wrapper": ("9D7956", None, 47),
    "Tissue paper": ("EFE9DD", None, 26),
    "Paper edge": ("DAD3C6", None, 29),
    "Roll core": ("A0917D", None, 32),
    "Holder chrome": ("B3BBB9", "FF0000", 124),
    "Holder brushed rim": ("BAC4C8", "FF0000", 117),
    "Towel cabinet enamel": ("DBDFD7", "FF0000", 96),
    "Roll dispenser enamel": ("537B79", "FF0000", 109),
    "Dispenser recess": ("39484B", None, 41),
    "Supply window": ("627D81", None, 106),
    "Amber soap bottle": ("9D5B26", "FF0000", 137),
    "Amber heel": ("69401E", None, 98),
    "Ceramic soap bottle": ("E7DFCF", "FF0000", 132),
    "Soap pump graphite": ("343A37", None, 64),
    "Soap label": ("DED0AD", None, 38),
    "Wall soap enamel": ("CAD4D0", "FF0000", 86),
    "Soap push pad": ("5A7676", None, 75),
    "Dryer enamel": ("DDD5BC", "FF0000", 104),
    "Brushed dryer steel": ("BAC4C8", "FF0000", 126),
    "Dryer vent": ("283336", None, 42),
    "Dryer indicator": ("92BBB3", None, 103),
    "Peaked bin enamel": ("434C4D", "FF0000", 67),
    "Dome bin enamel": ("788A74", "FF0000", 89),
    "Galvanized lid": ("AAB5B1", None, 113),
    "Galvanized lip": ("BEC9C7", None, 121),
}
MATERIALS = {}


def linear(channel):
    value = channel / 255
    return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4


def make_materials():
    for name, (color, _, smoothness) in SWATCHES.items():
        material = bpy.data.materials.new(name)
        material.diffuse_color = tuple(map(linear, bytes.fromhex(color))) + (1,)
        material.use_nodes = True
        shader = material.node_tree.nodes["Principled BSDF"]
        shader.inputs["Base Color"].default_value = material.diffuse_color
        shader.inputs["Roughness"].default_value = 1 - smoothness / 255
        metal = name in ("Chrome", "Stainless steel", "Steel underside") or name.startswith(("Brushed ", "Holder ", "Galvanized "))
        shader.inputs["Metallic"].default_value = 0.55 if metal else 0
        MATERIALS[name] = material


def make_mesh(name, vertices, faces, material):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(MATERIALS[material])
    return obj


def rings(name, profile, material, *, closed=False, exponent=1, segments=16, outline=None, front_gap=0):
    """Build a surface from horizontal rings in (height, half-width, half-depth, center depth)."""
    if outline is None:
        start = -math.pi / 2 + front_gap / 2 if front_gap else 0
        sweep = math.tau - front_gap
        div = segments - 1 if front_gap else segments
        outline = []
        for segment in range(segments):
            angle = start + sweep * segment / div
            x, y = math.cos(angle), math.sin(angle)
            outline.append((math.copysign(abs(x) ** exponent, x), math.copysign(abs(y) ** exponent, y)))
    segments = len(outline)
    vertices = []
    for height, width, depth, center in profile:
        vertices.extend((x * width, y * depth - center, height) for x, y in outline)

    faces = []
    for ring in range(len(profile) if closed else len(profile) - 1):
        low = ring * segments
        high = (ring + 1) % len(profile) * segments
        for segment in range(segments - 1 if front_gap else segments):
            next_segment = (segment + 1) % segments
            faces.append((low + segment, low + next_segment, high + next_segment, high + segment))
    if front_gap:
        faces.append(tuple(ring * segments for ring in range(len(profile))))
        faces.append(tuple(ring * segments - 1 for ring in range(len(profile), 0, -1)))
    elif not closed:
        faces.append(tuple(reversed(range(segments))))
        faces.append(tuple(range(len(vertices) - segments, len(vertices))))
    obj = make_mesh(name, vertices, faces, material)
    for face in obj.data.polygons:
        face.use_smooth = len(face.vertices) == 4
    return obj


def box(name, center, dimensions, bevel, material):
    x, y, z = (size / 2 for size in dimensions)
    vertices = [(px, py, pz) for pz in (-z, z) for px, py in ((-x, -y), (x, -y), (x, y), (-x, y))]
    faces = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    obj = make_mesh(name, vertices, faces, material)
    obj.location = (center[0], -center[1], center[2])
    chamfer = obj.modifiers.new("Rounded edges", "BEVEL")
    chamfer.width = bevel
    chamfer.segments = 1
    chamfer.harden_normals = True
    obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return obj


def pipe(name, points, radius, material):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 4
    curve.bevel_resolution = 0
    curve.bevel_depth = radius
    curve.use_fill_caps = True
    path = curve.splines.new("BEZIER")
    path.bezier_points.add(len(points) - 1)
    for point, (x, depth, height) in zip(path.bezier_points, points):
        point.co = (x, -depth, height)
        point.handle_left_type = point.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, curve)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(MATERIALS[material])
    return obj


def two_piece_toilet():
    rings("Glazed pedestal and trapway", [
        (0.000, .110, .159, -.099), (.015, .122, .166, -.099),
        (.043, .120, .161, -.100), (.079, .099, .126, -.108),
        (.160, .082, .093, -.114), (.225, .099, .107, -.091),
        (.291, .126, .129, -.043), (.319, .134, .138, -.030),
    ], "Porcelain", exponent=.78)
    rings("Rounded porcelain bowl", [
        (.230, .077, .094, -.046), (.258, .113, .124, -.031),
        (.313, .140, .156, -.012), (.362, .165, .182, .011),
        (.401, .179, .201, .016), (.422, .179, .205, .020),
        (.433, .169, .195, .021), (.432, .140, .170, .024),
        (.415, .126, .155, .026), (.361, .104, .123, .015),
        (.304, .071, .080, -.007), (.282, .031, .035, -.025),
    ], "Porcelain")
    rings("Recessed bowl water", [
        (.330, .073, .088, .001), (.334, .088, .103, .004),
    ], "Water")
    rings("Rounded seat ring", [
        (.429, .165, .187, .026), (.438, .171, .193, .026),
        (.448, .170, .192, .026), (.451, .164, .184, .027),
        (.451, .141, .166, .038), (.446, .132, .159, .039),
        (.432, .132, .159, .039), (.429, .139, .166, .038),
    ], "Seat", closed=True)
    for x in (-.094, .094):
        box("Seat hinge", (x, -.150, .443), (.037, .035, .018), .005, "Chrome")
    box("Cistern saddle", (0, -.240, .399), (.190, .166, .120), .023, "Porcelain")
    box("Square cistern", (0, -.269, .635), (.342, .169, .364), .028, "Porcelain")
    box("Cistern lid seam", (0, -.269, .815), (.305, .147, .009), .003, "Crevice")
    box("Lift-off cistern lid", (0, -.269, .831), (.361, .187, .033), .012, "Porcelain")
    box("Flush lever mount", (-.113, -.183, .743), (.045, .013, .029), .006, "Chrome")
    box("Flush lever", (-.084, -.173, .744), (.059, .019, .012), .004, "Chrome")


def pedestal_sink():
    rings("Tapered pedestal column", [
        (0.000, .128, .125, .309), (.014, .137, .133, .309),
        (.039, .136, .132, .309), (.065, .111, .114, .307),
        (.130, .085, .091, .302), (.295, .071, .077, .296),
        (.465, .075, .080, .289), (.572, .094, .100, .288),
        (.659, .113, .115, .287), (.694, .104, .110, .289),
    ], "Porcelain", exponent=.78)
    rings("Porcelain basin with rolled lip", [
        (.620, .079, .087, .330), (.644, .121, .132, .337),
        (.684, .163, .164, .344), (.731, .211, .206, .345),
        (.784, .255, .244, .348), (.816, .273, .250, .351),
        (.837, .266, .245, .351), (.849, .250, .227, .350),
        (.849, .209, .168, .389), (.840, .197, .153, .395),
        (.807, .171, .130, .392), (.761, .126, .090, .385),
        (.730, .072, .051, .378), (.718, .027, .025, .377),
    ], "Porcelain", exponent=.86)
    box("Back splash lip", (0, .138, .851), (.384, .073, .032), .013, "Porcelain")
    rings("Drain collar", [(.719, .022, .022, .377), (.725, .022, .022, .377)], "Chrome", segments=12)
    rings("Drain opening", [(.724, .013, .013, .377), (.726, .013, .013, .377)], "Crevice", segments=12)
    rings("Tap escutcheon", [(.846, .031, .031, .207), (.857, .031, .031, .207)], "Chrome", segments=12)
    pipe("Arched spout", [(0, .207, .854), (0, .207, .933), (0, .239, .988),
                         (0, .298, .986), (0, .334, .950)], .014, "Chrome")
    rings("Spout aerator", [(.936, .015, .016, .334), (.951, .016, .017, .333)], "Chrome", segments=12)
    for x in (-.105, .105):
        box("Handle escutcheon", (x, .204, .854), (.052, .046, .015), .010, "Chrome")
        box("Tap stem", (x, .204, .878), (.027, .023, .043), .006, "Chrome")
        box("Cross handle", (x, .204, .895), (.058, .020, .015), .005, "Chrome")
        box("Cross handle", (x, .204, .895), (.020, .053, .016), .005, "Chrome")


def commercial_tankless_toilet():
    rings("Floor-mounted commercial bowl and trapway", [
        (.000, .115, .151, -.102), (.016, .128, .155, -.102),
        (.060, .118, .147, -.104), (.147, .095, .112, -.116),
        (.217, .109, .125, -.098), (.269, .137, .148, -.064),
        (.330, .168, .181, -.014), (.397, .180, .201, .012),
        (.422, .179, .205, .015), (.433, .167, .193, .020),
        (.432, .139, .168, .023), (.410, .128, .153, .026),
        (.357, .104, .122, .017), (.297, .066, .077, -.011),
        (.278, .030, .032, -.029),
    ], "Porcelain")
    rings("Recessed bowl water", [
        (.330, .077, .091, .003), (.334, .086, .101, .005),
    ], "Water")
    rings("Open-front commercial seat", [
        (.431, .163, .185, .026), (.438, .170, .191, .026),
        (.449, .169, .190, .026), (.452, .160, .182, .027),
        (.451, .137, .161, .037), (.446, .131, .156, .039),
        (.433, .133, .157, .038), (.431, .140, .165, .037),
    ], "Commercial seat", closed=True, front_gap=math.radians(41))
    for x in (-.097, .097):
        box("Seat hinge", (x, -.151, .444), (.035, .042, .022), .006, "Chrome")
    box("Flush inlet neck", (0, -.197, .368), (.109, .131, .153), .024, "Porcelain")
    rings("Exposed flush pipe", [
        (.411, .025, .026, -.228), (.440, .024, .024, -.228),
        (.459, .020, .020, -.228), (.679, .020, .020, -.228),
        (.704, .026, .026, -.228),
    ], "Chrome", segments=12)
    rings("Flush valve and top cap", [
        (.687, .028, .028, -.228), (.702, .038, .037, -.228),
        (.754, .038, .037, -.228), (.771, .036, .035, -.228),
        (.780, .027, .027, -.228),
    ], "Chrome", segments=12)
    box("Supply pipe", (0, -.292, .727), (.043, .095, .043), .010, "Chrome")
    box("Wall flange", (0, -.344, .727), (.119, .027, .116), .013, "Chrome")
    box("Manual flush handle", (-.058, -.228, .722), (.066, .027, .024), .007, "Chrome")


def stainless_wall_basin():
    basin_outline = (
        (1, .77), (.86, 1), (-.86, 1), (-1, .77), (-.96, -.10),
        (-.78, -.48), (-.29, -1), (.29, -1), (.78, -.48), (.96, -.10),
    )
    rims = [
        (.668, .135, .145, .335), (.710, .166, .167, .340),
        (.768, .220, .214, .343), (.811, .256, .236, .349),
        (.834, .258, .239, .350), (.846, .248, .229, .349),
        (.846, .220, .179, .388), (.837, .209, .171, .393),
        (.793, .171, .139, .386), (.738, .097, .076, .374),
        (.728, .028, .028, .369),
    ]
    rings("Folded stainless basin with chamfered front corners", rims, "Stainless steel", outline=basin_outline)
    box("Stainless splashback", (0, .129, .885), (.455, .042, .118), .008, "Stainless steel")
    box("Rolled splashback cap", (0, .129, .944), (.466, .047, .016), .007, "Chrome")
    for x in (-.150, .150):
        box("Wall mounting bracket", (x, .148, .651), (.050, .075, .211), .007, "Bracket enamel")
        box("Basin mounting arm", (x, .216, .700), (.048, .177, .035), .006, "Steel underside")
    pipe("Exposed drain trap", [(0, .363, .690), (0, .364, .483), (0, .321, .390),
                                (0, .249, .397), (0, .211, .465), (0, .117, .480)], .022, "Chrome")
    rings("Drain flange", [(.728, .021, .021, .370), (.732, .023, .023, .370)], "Chrome", segments=12)
    rings("Drain opening", [(.731, .012, .012, .370), (.733, .013, .013, .370)], "Crevice", segments=12)
    rings("Tap foot", [(.846, .031, .030, .210), (.866, .031, .030, .210)], "Chrome", segments=12)
    pipe("Low commercial spout", [(0, .210, .854), (0, .211, .931), (0, .245, .967),
                                  (0, .303, .963), (0, .338, .924)], .016, "Chrome")
    box("Single-lever handle", (.040, .210, .902), (.077, .026, .025), .007, "Chrome")


def skirted_one_piece_toilet():
    rings("Continuous skirt and recessed bowl", [
        (.000, .147, .259, -.074), (.014, .156, .265, -.074),
        (.051, .154, .259, -.075), (.178, .151, .253, -.077),
        (.276, .155, .254, -.062), (.348, .167, .254, -.034),
        (.397, .178, .239, -.012), (.423, .177, .235, -.013),
        (.434, .166, .222, -.017), (.432, .136, .173, .027),
        (.411, .126, .154, .029), (.356, .105, .124, .017),
        (.301, .070, .082, -.007), (.282, .031, .035, -.026),
    ], "Porcelain", exponent=.86)
    rings("Integrated low cistern", [
        (.335, .140, .098, -.228), (.404, .149, .102, -.231),
        (.493, .158, .101, -.232), (.610, .159, .091, -.244),
        (.654, .148, .078, -.246), (.679, .117, .057, -.250),
    ], "Porcelain", exponent=.57)
    rings("Recessed bowl water", [
        (.330, .077, .091, .004), (.334, .088, .105, .007),
    ], "Water")
    rings("Low-profile rounded seat", [
        (.430, .163, .196, .030), (.439, .171, .196, .028),
        (.448, .169, .194, .029), (.451, .161, .187, .030),
        (.451, .140, .169, .040), (.446, .132, .161, .042),
        (.432, .134, .161, .041), (.430, .140, .170, .040),
    ], "Seat", closed=True)
    rings("Top flush button", [
        (.678, .036, .023, -.248), (.687, .035, .022, -.247),
        (.691, .029, .019, -.247),
    ], "Chrome", segments=12)
    box("Flush button split", (0, -.247, .692), (.004, .031, .003), .001, "Crevice")


def compact_vanity_sink():
    countertop_outline = (
        (1, .77), (.86, 1), (-.86, 1), (-1, .77), (-.97, -.11),
        (-.79, -.51), (-.35, -1), (.35, -1), (.79, -.51), (.97, -.11),
    )
    box("Recessed vanity toe kick", (0, .251, .065), (.329, .240, .130), .012, "Crevice")
    box("Compact cabinet carcass", (0, .277, .426), (.421, .341, .625), .026, "Vanity cabinet")
    box("Dark door reveal", (0, .447, .412), (.396, .021, .566), .01, "Crevice")
    for x in (-.101, .101):
        box("Inset cabinet door", (x, .461, .410), (.192, .034, .542), .012, "Vanity cabinet")
        box("Door pull", (x * .41, .481, .572), (.015, .019, .106), .005, "Chrome")
    rings("Integrated ceramic counter and basin", [
        (.719, .129, .129, .345), (.743, .191, .172, .350),
        (.766, .237, .215, .350), (.793, .253, .232, .350),
        (.826, .253, .234, .350), (.846, .244, .224, .350),
        (.846, .206, .166, .392), (.837, .197, .155, .395),
        (.806, .177, .131, .389), (.766, .126, .085, .381),
        (.754, .028, .024, .374),
    ], "Vanity ceramic", outline=countertop_outline)
    rings("Drain collar", [(.754, .023, .023, .374), (.761, .023, .023, .374)], "Chrome", segments=12)
    rings("Drain opening", [(.760, .013, .013, .374), (.762, .013, .013, .374)], "Crevice", segments=12)
    box("Mixer base", (0, .213, .858), (.056, .058, .026), .009, "Chrome")
    box("Square mixer riser", (0, .222, .897), (.042, .041, .079), .006, "Chrome")
    box("Horizontal mixer spout", (0, .277, .932), (.035, .127, .031), .007, "Chrome")
    box("Spout outlet", (0, .328, .915), (.027, .023, .012), .004, "Chrome")
    box("Mixer lever", (0, .235, .958), (.029, .067, .012), .004, "Chrome")


def shower_drain(width, depth, bars):
    box("Flush floor drain plate", (0, .620, .013), (width, depth, .025), .009, "Steel underside")
    box("Recess behind drain grate", (0, .620, .025), (width * .80, depth * .77, .004), .002, "Crevice")
    for index in range(bars):
        x = width * .69 * (index / (bars - 1) - .5)
        box("Drain grille bar", (x, .620, .030), (.011, depth * .77, .006), .001, "Chrome")


def exposed_riser_shower():
    for height in (.855, 1.530):
        box("Wall mounting plate", (0, .122, height), (.135, .043, .095), .012, "Bracket enamel")
        box("Riser wall standoff", (0, .169, height), (.037, .082, .038), .006, "Chrome")
    box("Exposed mixer bar", (0, .190, .940), (.247, .077, .058), .014, "Chrome")
    for x in (-.111, .111):
        box("Mixer end control", (x, .195, .940), (.048, .086, .065), .014, "Steel underside")
        box("Mixer handle", (x, .243, .941), (.019, .042, .020), .005, "Chrome")
    pipe("Curved chrome riser and shower arm", [
        (0, .190, .953), (0, .190, 1.615), (0, .208, 1.762), (0, .278, 1.804),
        (0, .307, 1.765),
    ], .022, "Chrome")
    head = rings("Round spray head", [
        (-.023, .101, .101, 0), (-.012, .108, .108, 0),
        (.009, .099, .099, 0), (.024, .074, .074, 0),
    ], "Chrome")
    head.location = (0, -.307, 1.736)
    head.rotation_euler.x = -.51
    face = rings("Round dark nozzle face", [
        (-.027, .088, .088, 0), (-.021, .094, .094, 0),
    ], "Steel underside")
    face.location = head.location
    face.rotation_euler.x = head.rotation_euler.x
    shower_drain(.229, .220, 6)


def slim_shower_panel():
    box("Slim rectangular panel", (0, .150, 1.294), (.203, .102, 1.086), .019, "Bracket enamel")
    box("Stainless inset control face", (0, .203, 1.087), (.140, .018, .308), .008, "Stainless steel")
    for height in (1.004, 1.156):
        box("Inset control surround", (0, .216, height), (.083, .020, .079), .010, "Steel underside")
        box("Square mixer control", (0, .235, height), (.062, .036, .057), .008, "Chrome")
    box("Integrated head support", (0, .246, 1.786), (.190, .230, .077), .014, "Bracket enamel")
    head = box("Flat square spray head", (0, .307, 1.742), (.223, .222, .054), .012, "Stainless steel")
    head.rotation_euler.x = -.51
    face = box("Recessed graphite nozzle plate", (0, .320, 1.718), (.189, .184, .018), .009, "Steel underside")
    face.rotation_euler.x = head.rotation_euler.x
    shower_drain(.268, .138, 8)


def shower_spray():
    vertices, faces = [], []
    for stream in range(20):
        angle = stream * math.tau / 20
        radial = .56 if stream % 3 == 0 else 1
        for drop in range(6):
            fall = (drop + .025 + (stream % 5) * .13) / 5.9
            spread = radial * (.041 + .176 * fall)
            x = math.cos(angle) * spread
            z = .309 + .325 * fall + math.sin(angle) * spread
            y = 1.710 - 1.661 * fall
            length = .105 + .043 * fall
            radius = .0058 - .0016 * fall
            start = len(vertices)
            # A triangular cross-section keeps each fine streak visible from any room angle.
            for scale, down in ((.5, length), (1, 0)):
                for edge in range(3):
                    section = edge * math.tau / 3
                    vertices.append((x + radius * scale * math.cos(section),
                                     -z - .19 * down + radius * scale * math.sin(section), y - down))
            for edge in range(3):
                next_edge = (edge + 1) % 3
                faces.append((start + edge, start + next_edge, start + 3 + next_edge, start + 3 + edge))
            faces.append((start + 2, start + 1, start))
            faces.append((start + 3, start + 4, start + 5))
    make_mesh("Falling shower spray", vertices, faces, "Spray droplets")


def brushed_steel_trash_can():
    body = rings("Satin steel can with deep open interior", [
        (.004, .108, .108, 0), (.015, .117, .117, 0),
        (.047, .122, .122, 0), (.287, .122, .122, 0),
        (.311, .123, .123, 0), (.329, .124, .124, 0),
        (.336, .113, .113, 0), (.320, .106, .106, 0),
        (.026, .099, .099, 0),
    ], "Brushed steel", segments=24)
    for material in ("Brushed steel light", "Brushed steel shade", "Steel underside"):
        body.data.materials.append(MATERIALS[material])
    for face in body.data.polygons:
        ring, sector = divmod(face.index, 24)
        if ring in (2, 3, 4) and sector in (1, 4, 7, 11, 16, 20):
            face.material_index = 1
        elif ring in (2, 3, 4) and sector in (2, 6, 9, 15, 19, 21):
            face.material_index = 2
        elif ring >= 6:
            face.material_index = 3
    rings("Rounded collar", [
        (.313, .124, .124, 0), (.324, .129, .129, 0),
        (.340, .128, .128, 0), (.347, .122, .122, 0),
        (.347, .113, .113, 0), (.336, .106, .106, 0),
        (.318, .107, .107, 0),
    ], "Bin collar", closed=True, segments=24)
    rings("Recessed rubber foot", [
        (.000, .104, .104, 0), (.006, .113, .113, 0),
        (.025, .117, .117, 0), (.032, .114, .114, 0),
    ], "Crevice", segments=20)


def molded_plastic_trash_can():
    rings("Tapered molded plastic shell", [
        (.004, .091, .084, 0), (.018, .100, .092, 0),
        (.074, .106, .097, 0), (.273, .117, .108, 0),
        (.314, .121, .113, 0), (.334, .120, .114, 0),
        (.336, .111, .102, 0), (.320, .105, .097, 0),
        (.028, .084, .076, 0),
    ], "Molded plastic", exponent=.43, segments=16)
    rings("Rolled plastic rim", [
        (.309, .120, .113, 0), (.316, .128, .123, 0),
        (.333, .129, .124, 0), (.345, .121, .117, 0),
        (.345, .111, .104, 0), (.335, .105, .098, 0),
        (.317, .105, .097, 0),
    ], "Molded plastic rim", exponent=.43, closed=True)
    for depth in (-.108, .108):
        box("Molded grip recess", (0, depth, .279), (.094, .012, .024), .006, "Crevice")
        box("Rounded grip lip", (0, depth * 1.05, .286), (.103, .012, .012), .004, "Molded plastic rim")


def peaked_lid_trash_can():
    rings("Square steel body with open interior", [
        (0, .102, .100, 0), (.009, .110, .108, 0),
        (.051, .114, .112, 0), (.352, .119, .117, 0),
        (.370, .123, .121, 0), (.379, .121, .119, 0),
        (.379, .107, .105, 0), (.360, .105, .103, 0),
        (.021, .096, .094, 0),
    ], "Peaked bin enamel", segments=24, exponent=.39)
    box("Dark front kick plate", (0, .111, .027), (.208, .018, .048), .004, "Dryer vent")
    for x in (-.065, .065):
        box("Pressed front rib", (x, .116, .207), (.013, .008, .236), .003, "Peaked bin enamel")
    box("Galvanized mouth sill", (0, .118, .374), (.243, .016, .017), .004, "Galvanized lip")
    box("Rear hood panel", (0, -.119, .407), (.232, .015, .067), .004, "Galvanized lid")
    for x in (-.114, .114):
        box("Side hood cheek", (x, 0, .409), (.020, .234, .070), .004, "Galvanized lid")
        box("Front opening jamb", (x * .92, .114, .407), (.031, .017, .064), .004, "Galvanized lip")
        end = [(side, depth, height) for side in (x - .006, x + .006)
               for depth, height in ((.118, .435), (0, .514), (-.118, .435))]
        make_mesh("Galvanized gable end", end,
                  [(2, 1, 0), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], "Galvanized lid")

    profile = ((-.124, .444), (0, .526), (.124, .444),
               (.124, .431), (0, .513), (-.124, .431))
    vertices = [(x, -depth, height) for x in (-.128, .128) for depth, height in profile]
    size = len(profile)
    faces = [tuple(reversed(range(size))), tuple(range(size, size * 2))]
    for i in range(size):
        j = (i + 1) % size
        faces.append((i, j, j + size, i + size))
    roof = make_mesh("Folded galvanized roof", vertices, faces, "Galvanized lid")
    bevel = roof.modifiers.new("Folded sheet edges", "BEVEL")
    bevel.width = .002
    bevel.segments = 1
    bevel.harden_normals = True


def domed_lid_trash_can():
    rings("Sage enamel barrel with open interior", [
        (0, .100, .100, 0), (.008, .110, .110, 0),
        (.041, .116, .116, 0), (.326, .122, .122, 0),
        (.365, .125, .125, 0), (.378, .122, .122, 0),
        (.378, .110, .110, 0), (.351, .106, .106, 0),
        (.028, .099, .099, 0),
    ], "Dome bin enamel", segments=20)
    rings("Brushed rolled rim", [
        (.354, .121, .121, 0), (.362, .127, .127, 0),
        (.371, .129, .129, 0), (.381, .125, .125, 0),
        (.384, .116, .116, 0), (.375, .112, .112, 0),
        (.362, .114, .114, 0),
    ], "Brushed steel", closed=True, segments=20)
    dome = rings("Enamel dome with rolled aperture", [
        (.377, .123, .123, 0), (.393, .128, .128, 0),
        (.420, .124, .124, 0), (.451, .111, .111, 0),
        (.479, .087, .087, 0), (.501, .054, .054, 0),
        (.511, .020, .020, 0), (.512, .0001, .0001, 0),
        (.502, .0001, .0001, 0), (.501, .020, .020, 0),
        (.492, .052, .052, 0), (.471, .081, .081, 0),
        (.446, .101, .101, 0), (.417, .114, .114, 0),
        (.391, .116, .116, 0), (.377, .113, .113, 0),
    ], "Dome bin enamel", closed=True, segments=24)

    sides = 32
    vertices = [
        (.079 * math.cos(math.tau * i / sides), -depth, .437 + .039 * math.sin(math.tau * i / sides))
        for depth in (.012, .155) for i in range(sides)
    ]
    faces = [tuple(reversed(range(sides))), tuple(range(sides, sides * 2))]
    for i in range(sides):
        j = (i + 1) % sides
        faces.append((i, j, j + sides, i + sides))
    slot = make_mesh("Oval drop opening cutter", vertices, faces, "Dome bin enamel")
    modifier = dome.modifiers.new("Oval drop opening", "BOOLEAN")
    modifier.operation = "DIFFERENCE"
    modifier.solver = "EXACT"
    modifier.object = slot
    bpy.context.view_layer.objects.active = dome
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    bpy.data.objects.remove(slot, do_unlink=True)


def trash_can_contents():
    rings("Waste beneath the papers", [
        (.005, .071, .062, 0), (.113, .081, .069, 0),
        (.218, .089, .077, 0), (.263, .079, .069, 0),
    ], "Crevice", segments=12)
    scraps = [
        ((-.038, .026, .271), (.068, .062, .018), (.23, -.14, -.58), "Discarded paper"),
        ((.040, -.029, .274), (.071, .054, .025), (-.15, .19, .73), "Discarded wrapper"),
        ((.038, .040, .275), (.064, .048, .015), (.19, .27, -.22), "Discarded paper"),
        ((-.022, -.043, .281), (.064, .048, .024), (-.42, -.12, -.23), "Discarded paper"),
        ((.006, .013, .301), (.075, .052, .015), (.22, .15, .60), "Discarded wrapper"),
    ]
    for center, dimensions, rotation, material in scraps:
        scrap = box("Crumpled scrap", center, dimensions, .006, material)
        scrap.rotation_euler = rotation


def tissue_roll(depth, height, radius, half_width, loose_end):
    sides = 20
    sections = [(-half_width, radius), (half_width, radius),
                (half_width, .014), (-half_width, .014)]
    vertices = [
        (x, -depth + size * math.cos(math.tau * i / sides), height + size * math.sin(math.tau * i / sides))
        for x, size in sections for i in range(sides)
    ]
    faces = []
    for band in range(len(sections)):
        for i in range(sides):
            a, b = band * sides, (band + 1) % len(sections) * sides
            j = (i + 1) % sides
            faces.append((a + i, a + j, b + j, b + i))
    roll = make_mesh("Paper roll with hollow core", vertices, faces, "Tissue paper")
    for name in ("Paper edge", "Roll core"):
        roll.data.materials.append(MATERIALS[name])
    for face in roll.data.polygons:
        band = face.index // sides
        face.material_index = (0, 1, 2, 1)[band]
        face.use_smooth = band in (0, 2)
    box("Loose sheet", (0, depth + radius - .003, height - loose_end / 2),
        (half_width * 1.89, .003, loose_end), .001, "Tissue paper")


def exposed_spindle_holder():
    for x in (-.095, .095):
        box("Chrome wall plate", (x, .087, .010), (.043, .018, .065), .005, "Holder chrome")
        box("Spindle bracket", (x, .120, .010), (.018, .068, .024), .004, "Holder chrome")
        box("Spindle end", (x, .151, .010), (.021, .022, .029), .004, "Stainless steel")
    box("Spindle", (0, .149, .010), (.196, .016, .016), .004, "Steel underside")
    tissue_roll(.149, .010, .048, .061, .064)


def recessed_insert_holder():
    box("Inset back", (0, .085, 0), (.211, .015, .159), .004, "Crevice")
    for x in (-.111, .111):
        box("Brushed bezel side", (x, .100, 0), (.023, .044, .176), .004, "Holder brushed rim")
        box("Core socket", (x * .68, .133, .009), (.038, .026, .023), .004, "Steel underside")
    for height in (-.079, .079):
        box("Brushed bezel lip", (0, .112, height), (.220, .059, .021), .005, "Holder brushed rim")
    tissue_roll(.132, .009, .040, .059, .057)


def folded_towel_cabinet():
    box("Mounting plate", (0, .087, .008), (.272, .023, .342), .008, "Steel underside")
    box("Squared cabinet", (0, .146, .019), (.308, .138, .350), .015, "Towel cabinet enamel")
    box("Service door seam", (0, .214, .029), (.285, .010, .310), .010, "Dispenser recess")
    box("Folded towel access door", (0, .222, .031), (.274, .024, .301), .011, "Towel cabinet enamel")
    box("Key latch", (.103, .236, .142), (.020, .006, .014), .003, "Brushed steel")
    box("Key slot", (.103, .240, .142), (.003, .002, .008), .001, "Dispenser recess")
    box("Supply inspection slit", (0, .236, .022), (.016, .007, .086), .003, "Dispenser recess")
    box("Visible towel level", (0, .241, .004), (.008, .004, .039), .001, "Paper edge")
    box("Recessed pull mouth", (0, .198, -.148), (.222, .065, .039), .004, "Dispenser recess")
    box("Folded towel", (0, .221, -.179), (.163, .005, .075), .002, "Tissue paper").rotation_euler.x = .10
    box("Folded lower edge", (0, .225, -.213), (.161, .004, .006), .001, "Paper edge")


def rounded_roll_dispenser():
    box("Back mount", (0, .086, .005), (.272, .022, .304), .008, "Steel underside")
    rings("Rounded roll cover", [
        (-.154, .128, .055, .141),
        (-.126, .156, .073, .150),
        (.036, .158, .086, .163),
        (.111, .149, .078, .156),
        (.154, .132, .064, .145),
        (.181, .098, .047, .132),
        (.193, .059, .029, .122),
    ], "Roll dispenser enamel", segments=28, exponent=.72)
    box("Window frame", (0, .247, .025), (.094, .009, .049), .007, "Dispenser recess")
    box("Tinted supply window", (0, .252, .025), (.081, .006, .036), .006, "Supply window")
    box("Roll level stripe", (0, .256, .022), (.065, .003, .006), .001, "Paper edge")
    box("Tear slot", (0, .194, -.144), (.235, .062, .032), .004, "Dispenser recess")
    box("Paper tail", (0, .214, -.177), (.165, .004, .073), .002, "Tissue paper").rotation_euler.x = -.09
    box("Tear lip", (0, .226, -.149), (.215, .008, .011), .002, "Brushed steel")
    for x in (-.076, -.038, 0, .038, .076):
        box("Tear lip notch", (x, .231, -.155), (.006, .003, .005), .001, "Dispenser recess")


def amber_pump_bottle():
    sections = 24
    bottle = rings("Amber bottle and shoulders", [
        (0, .033, .031, 0),
        (.006, .039, .037, 0),
        (.014, .040, .038, 0),
        (.022, .043, .037, 0),
        (.101, .043, .037, 0),
        (.114, .037, .031, 0),
        (.129, .022, .019, 0),
        (.138, .017, .017, 0),
    ], "Amber soap bottle", segments=sections, exponent=.72)
    bottle.data.materials.append(MATERIALS["Amber heel"])
    for face in bottle.data.polygons[:2 * sections]:
        face.material_index = 1
    bottle.data.polygons[-2].material_index = 1
    rings("Ribbed dark pump collar", [
        (.132, .019, .019, 0),
        (.137, .023, .023, 0),
        (.149, .023, .023, 0),
        (.152, .020, .020, 0),
    ], "Soap pump graphite", segments=20)
    box("Pump stem", (0, 0, .159), (.013, .013, .017), .003, "Soap pump graphite")
    box("Dark pump head", (0, .014, .171), (.025, .046, .012), .004, "Soap pump graphite")
    box("Pump outlet", (0, .034, .165), (.014, .010, .010), .002, "Soap pump graphite")
    box("Paper label", (0, .037, .063), (.047, .003, .044), .003, "Soap label")
    box("Label graphic", (0, .039, .070), (.024, .002, .004), .001, "Amber heel")
    box("Label fine rule", (0, .039, .060), (.015, .002, .003), .001, "Amber heel")


def ceramic_pump_dispenser():
    rings("Rounded glazed ceramic bottle", [
        (0, .034, .033, 0),
        (.005, .045, .043, 0),
        (.013, .049, .047, 0),
        (.043, .051, .047, 0),
        (.088, .045, .042, 0),
        (.107, .034, .032, 0),
        (.118, .022, .021, 0),
        (.126, .019, .019, 0),
    ], "Ceramic soap bottle", segments=28)
    rings("Brushed pump collar", [
        (.121, .018, .018, 0),
        (.125, .023, .023, 0),
        (.139, .023, .023, 0),
        (.143, .020, .020, 0),
    ], "Brushed steel", segments=20)
    rings("Round steel stem", [
        (.142, .008, .008, 0),
        (.157, .008, .008, 0),
    ], "Brushed steel light", segments=12)
    box("Flat steel pump head", (0, .017, .159), (.029, .055, .010), .004, "Brushed steel light")
    box("Downturned outlet", (0, .041, .153), (.018, .013, .008), .003, "Brushed steel")


def wall_push_soap_dispenser():
    box("Wall mount", (0, .089, .005), (.133, .026, .216), .006, "Steel underside")
    box("Curved soap cartridge housing", (0, .137, .011), (.166, .106, .231), .017, "Wall soap enamel")
    box("Service gap", (0, .188, .024), (.139, .009, .183), .010, "Dispenser recess")
    box("Lift-off cover", (0, .195, .036), (.133, .019, .150), .009, "Wall soap enamel")
    box("Soap level window", (0, .205, .056), (.016, .006, .058), .004, "Supply window")
    box("Visible soap level", (0, .209, .042), (.007, .003, .021), .001, "Soap label")
    box("Push paddle", (0, .203, -.056), (.104, .031, .052), .011, "Soap push pad").rotation_euler.x = -.13
    box("Outlet recess", (0, .167, -.104), (.080, .054, .023), .005, "Dispenser recess")
    box("Soap nozzle", (0, .179, -.116), (.025, .019, .018), .004, "Soap pump graphite")


def enamel_push_button_dryer():
    box("Wall plate", (0, .088, .007), (.248, .026, .222), .007, "Steel underside")
    rings("Rounded enamel cover", [
        (-.093, .104, .069, .151),
        (-.069, .134, .078, .157),
        (-.017, .144, .087, .164),
        (.067, .144, .086, .162),
        (.110, .128, .070, .151),
        (.134, .099, .053, .135),
        (.145, .067, .035, .120),
    ], "Dryer enamel", segments=28, exponent=.72)
    for name, depth, profile, material in (
        ("Chrome button bezel", .247, [(0, .030, .030, 0), (.009, .028, .028, 0)], "Chrome"),
        ("Enamel push button", .254, [(0, .021, .021, 0), (.010, .019, .019, 0)], "Dryer enamel"),
    ):
        button = rings(name, profile, material, segments=24)
        button.rotation_euler.x = math.pi / 2
        button.location = (0, -depth, .030)
    box("Dryer outlet collar", (0, .190, -.103), (.127, .087, .039), .011, "Brushed steel")
    box("Downward enamel dryer outlet", (0, .192, -.124), (.100, .064, .026), .007, "Steel underside")
    box("Dryer outlet opening", (0, .193, -.138), (.078, .039, .007), .002, "Dryer vent")
    for x in (-.025, 0, .025):
        box("Outlet grille rib", (x, .193, -.143), (.005, .045, .006), .002, "Chrome")


def brushed_steel_sensor_dryer():
    box("Slim mounting plate", (0, .089, .014), (.260, .027, .193), .005, "Steel underside")
    box("Brushed steel housing", (0, .152, .015), (.284, .126, .220), .019, "Brushed dryer steel")
    box("Panel seam", (0, .213, .026), (.254, .014, .182), .010, "Steel underside")
    box("Steel faceplate", (0, .220, .029), (.250, .019, .172), .012, "Brushed dryer steel")
    box("Sensor recess", (0, .231, -.017), (.076, .008, .026), .006, "Dryer vent")
    for x in (-.016, .016):
        box("Infrared lens", (x, .236, -.017), (.012, .004, .010), .002, "Supply window")
    box("Power jewel", (.086, .232, .077), (.010, .005, .006), .002, "Dryer indicator")
    box("Short nozzle body", (0, .193, -.098), (.180, .089, .040), .008, "Dryer vent")
    box("Nozzle lip", (0, .201, -.121), (.170, .075, .016), .005, "Brushed steel")
    box("Downward sensor dryer slot", (0, .203, -.129), (.146, .035, .007), .002, "Dryer vent")
    for x in (-.049, 0, .049):
        box("Nozzle rib", (x, .203, -.133), (.006, .035, .005), .002, "Steel underside")


def png(path, swatches):
    """Write an 8 by 8 atlas of solid RGBA swatches matching the mesh UVs."""
    size = 64
    pixels = swatches + [bytes((0, 0, 0, 255))] * (64 - len(swatches))
    rows = bytearray()
    for y in range(size):
        rows.append(0)
        for x in range(size):
            rows += pixels[(7 - y // 8) * 8 + x // 8]

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    path.write_bytes(b"\x89PNG\r\n\x1a\n" +
                     chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)) +
                     chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


def export(objects, asset):
    vertices, normals, faces = [], [], []
    swatches = list(SWATCHES)
    texture_coordinates = [f"vt {(index % 8 + .5) / 8:.6f} {(index // 8 + .5) / 8:.6f}"
                           for index in range(len(swatches))]
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for model in objects:
        evaluated = model.evaluated_get(depsgraph)
        mesh = evaluated.to_mesh()
        offset = len(vertices) + 1
        matrix = evaluated.matrix_world
        normal_matrix = matrix.to_3x3().inverted().transposed()
        try:
            for vertex in mesh.vertices:
                x, y, z = matrix @ vertex.co
                vertices.append(f"v {-x:.6f} {z:.6f} {-y:.6f}")
                nx, ny, nz = (normal_matrix @ vertex.normal).normalized()
                normals.append(f"vn {-nx:.6f} {nz:.6f} {-ny:.6f}")
            mesh.calc_loop_triangles()
            for triangle in mesh.loop_triangles:
                material = mesh.materials[triangle.material_index].name
                swatch = swatches.index(material) + 1
                # The X reflection changes handedness, so keep the faces outward by reversing the winding.
                indices = [offset + index for index in reversed(triangle.vertices)]
                faces.append("f " + " ".join(f"{index}/{swatch}/{index}" for index in indices))
        finally:
            evaluated.to_mesh_clear()
    if len(vertices) > 800:
        raise ValueError(f"{asset} has {len(vertices)} game vertices. The furniture loader expects up to 800.")
    data = "\n".join([f"o {asset}", *vertices, *normals, *texture_coordinates, *faces, ""])
    (PACKAGE / "Models" / (asset + ".obj")).write_text(data, encoding="utf-8")


def build_bathroom_mirror():
    asset = "Small_Bathroom_Mirror"
    scene = bpy.data.scenes.new("Small Bathroom Mirror")
    bpy.context.window.scene = scene
    frame = [box("Slim painted backing", (0, .092, 0), (.556, .022, .512), .007, "Bracket enamel")]
    for side in (-1, 1):
        frame.append(box("Vertical frame rail", (side * .268, .108, 0),
                         (.023, .018, .510), .003, "Bracket enamel"))
        frame.append(box("Horizontal frame rail", (0, .108, side * .245),
                         (.519, .018, .022), .003, "Bracket enamel"))
    # The even grid keeps the reflection aligned at an oblique viewing angle.
    segments = 12
    stride = segments + 1
    vertices = [(.518 * (col / segments - .5), -.113, .470 * (row / segments - .5))
                for row in range(stride) for col in range(stride)]
    faces = []
    for row in range(segments):
        for col in range(segments):
            i = row * stride + col
            faces.append((i, i + 1, i + stride + 1, i + stride))
    face = make_mesh("Mirror surface", vertices, faces, "Brushed steel light")
    export(frame, asset)
    export([face], asset + "_Surface")
    icon(scene, asset, (0, -.100, 0), .69)
    scene.render.filepath = "//../Furniture/Enterprise Edition Restrooms/Icons/" + asset + ".png"


def point_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def icon(scene, asset, target, size):
    aim = Vector(target)
    camera = bpy.data.objects.new("Icon camera", bpy.data.cameras.new("Icon camera"))
    scene.collection.objects.link(camera)
    camera.location = aim + Vector((1.9, -3.2, 1.8))
    point_at(camera, aim)
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = size
    scene.camera = camera
    for name, position, power, light_size in [
        ("Key", (2, -3, 4), 270, 3), ("Fill", (-2, -1, 2), 150, 3), ("Rim", (1, 3, 3), 200, 2),
    ]:
        light = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA"))
        scene.collection.objects.link(light)
        light.location = position
        light.data.energy = power
        light.data.shape = "DISK"
        light.data.size = light_size
        point_at(light, aim)
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.render.resolution_x = scene.render.resolution_y = 128
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.filepath = str(PACKAGE / "Icons" / (asset + ".png"))
    bpy.ops.render.render(write_still=True)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    make_materials()
    for name in ("Models", "Textures", "Icons"):
        (PACKAGE / name).mkdir(parents=True, exist_ok=True)
    png(PACKAGE / "Textures" / "RestroomPaint.png",
        [bytes.fromhex(paint or color) + b"\xff" for color, paint, _ in SWATCHES.values()])
    png(PACKAGE / "Textures" / "RestroomPaintExtra.png",
        [bytes((smoothness, 0, 255 if paint else 0, 255)) for _, paint, smoothness in SWATCHES.values()])

    scenes = [
        ("Two-Piece Toilet", "Two_Piece_Toilet", two_piece_toilet, (0, .09, .42), 1.05),
        ("Pedestal Sink", "Pedestal_Sink", pedestal_sink, (0, -.35, .51), 1.18),
        ("Commercial Tankless Toilet", "Commercial_Tankless_Toilet", commercial_tankless_toilet, (0, .09, .39), 1.0),
        ("Stainless Wall Basin", "Stainless_Wall_Basin", stainless_wall_basin, (0, -.34, .66), .90),
        ("Skirted One-Piece Toilet", "Skirted_One_Piece_Toilet", skirted_one_piece_toilet, (0, .07, .34), .87),
        ("Compact Vanity Sink", "Compact_Vanity_Sink", compact_vanity_sink, (0, -.34, .48), 1.12),
        ("Exposed Riser Shower", "Exposed_Riser_Shower", exposed_riser_shower, (0, -.31, .92), 2.08),
        ("Slim Shower Panel", "Slim_Shower_Panel", slim_shower_panel, (0, -.29, .92), 2.08),
        ("Brushed Steel Trash Can", "Brushed_Steel_Trash_Can", brushed_steel_trash_can, (0, 0, .17), .44),
        ("Molded Plastic Trash Can", "Molded_Plastic_Trash_Can", molded_plastic_trash_can, (0, 0, .17), .44),
        ("Peaked-Lid Trash Can", "Peaked_Lid_Trash_Can", peaked_lid_trash_can, (0, 0, .256), .628),
        ("Domed-Lid Trash Can", "Domed_Lid_Trash_Can", domed_lid_trash_can, (0, 0, .252), .625),
        ("Exposed Spindle Toilet Paper Holder", "Exposed_Spindle_Holder", exposed_spindle_holder, (0, -.137, .002), .276),
        ("Recessed Toilet Paper Holder", "Recessed_Insert_Holder", recessed_insert_holder, (0, -.122, 0), .298),
        ("Folded-Towel Cabinet", "Folded_Towel_Cabinet", folded_towel_cabinet, (0, -.150, -.005), .486),
        ("Rounded Roll Dispenser", "Rounded_Roll_Dispenser", rounded_roll_dispenser, (0, -.161, -.009), .475),
        ("Amber Pump Bottle", "Amber_Pump_Bottle", amber_pump_bottle, (0, -.004, .084), .205),
        ("Ceramic Pump Dispenser", "Ceramic_Pump_Dispenser", ceramic_pump_dispenser, (0, -.004, .080), .196),
        ("Wall Push Soap Dispenser", "Wall_Push_Soap_Dispenser", wall_push_soap_dispenser, (0, -.147, .001), .306),
        ("Rounded Enamel Hand Dryer", "Rounded_Enamel_Hand_Dryer", enamel_push_button_dryer, (0, -.16, .002), .386),
        ("Brushed Steel Sensor Hand Dryer", "Brushed_Steel_Sensor_Hand_Dryer", brushed_steel_sensor_dryer, (0, -.15, .002), .367),
    ]
    for index, (name, asset, model, target, size) in enumerate(scenes):
        scene = bpy.context.scene if index == 0 else bpy.data.scenes.new(name)
        scene.name = name
        bpy.context.window.scene = scene
        model()
        export(list(scene.objects), asset)
        icon(scene, asset, target, size)
    for name, asset, model in [
        ("Shower Spray", "Shower_Spray", shower_spray),
        ("Trash Can Contents", "Trash_Can_Contents", trash_can_contents),
    ]:
        scene = bpy.data.scenes.new(name)
        bpy.context.window.scene = scene
        model()
        export(list(scene.objects), asset)
    build_bathroom_mirror()
    bpy.context.window.scene = bpy.data.scenes[scenes[0][0]]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Restroom Model Drafts.blend"))


if __name__ == "__main__":
    build()
