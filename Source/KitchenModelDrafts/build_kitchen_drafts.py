"""Build the editable kitchen fixtures, paint maps, and in-game assets in Blender 4.2."""

import math
import struct
import zlib
from pathlib import Path

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
PACKAGE = SOURCE.parent / "Furniture" / "Enterprise Edition Kitchens"
# Preview color, optional game paint mask, and game smoothness.
PALETTE = {
    "Mint enamel": ("86BAA8", "FF0000", 103),
    "Porcelain liner": ("E9E5D9", None, 70),
    "Interior shadow": ("99AAA7", None, 45),
    "Chrome": ("C6D1D3", None, 132),
    "Rubber": ("495250", None, 25),
    "Stainless steel": ("B9C5C9", None, 116),
    "Steel in shadow": ("869298", None, 89),
    "Hotplate": ("465055", None, 40),
    "Dark oven glass": ("313E43", None, 100),
    "Graphite controls": ("414D52", "FF0000", 60),
    "Dial marks": ("E7E5D8", None, 32),
    "Pilot jewel": ("AB5B35", None, 75),
    "Ivory enamel": ("E8DFCC", "FF0000", 97),
    "Coil iron": ("363134", None, 36),
    "Slate enamel": ("637381", "FF0000", 89),
    "Ceramic glass": ("222930", None, 173),
}
MATERIALS = {}
# Blender scene coordinates for the game's (-.33661, 0, .15230) hinge.
HINGE = Vector((.33661, -.15230, 0))
MINI_HINGE = Vector((.210384, -.192938, 0))


def make_materials():
    def linear(channel):
        value = channel / 255
        return value / 12.92 if value <= .04045 else ((value + .055) / 1.055) ** 2.4

    for name, (color, _, smoothness) in PALETTE.items():
        material = bpy.data.materials.new(name)
        material.diffuse_color = tuple(map(linear, bytes.fromhex(color))) + (1,)
        material.use_nodes = True
        shader = material.node_tree.nodes["Principled BSDF"]
        shader.inputs["Base Color"].default_value = material.diffuse_color
        shader.inputs["Roughness"].default_value = 1 - smoothness / 255
        if name in {"Chrome", "Stainless steel", "Steel in shadow"}:
            shader.inputs["Metallic"].default_value = .55
        MATERIALS[name] = material


def box(name, x, depth, height, width, length, tall, radius, finish, segments=1):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, -depth, height))
    part = bpy.context.object
    part.name = name
    part.dimensions = (width, length, tall)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    part.data.materials.append(MATERIALS[finish])
    chamfer = part.modifiers.new("Edge radius", "BEVEL")
    chamfer.width = radius
    chamfer.segments = segments
    chamfer.harden_normals = True
    part.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return part


def rounded_ring(width, height, radius, center, depth):
    points = []
    for start, x, y in ((0, 1, 1), (90, -1, 1), (180, -1, -1), (270, 1, -1)):
        for step in range(4):
            angle = math.radians(start + step * 30)
            points.append((x * (width / 2 - radius) + math.cos(angle) * radius,
                           -depth, center + y * (height / 2 - radius) + math.sin(angle) * radius))
    return points


def lined_cabinet(profiles, finish):
    # Front-facing rings define the shell, reveal, liner, and rear wall.
    vertices = [point for profile in profiles for point in rounded_ring(*profile)]
    count = len(vertices) // len(profiles)
    faces = [tuple(reversed(range(count)))]
    for start in range(0, len(vertices) - count, count):
        for index in range(count):
            a = start + index
            b = start + (index + 1) % count
            faces.append((a, b, b + count, a + count))
    faces.append(tuple(range(len(vertices) - count, len(vertices))))
    mesh = bpy.data.meshes.new("Cabinet and liner")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    cabinet = bpy.data.objects.new(mesh.name, mesh)
    bpy.context.scene.collection.objects.link(cabinet)
    for name in (finish, "Porcelain liner", "Interior shadow"):
        mesh.materials.append(MATERIALS[name])
    for face in mesh.polygons:
        face.material_index = 2 if face.index == len(faces) - 1 else int(face.index > 4 * count)
        face.use_smooth = 0 < face.index <= 3 * count
    cabinet.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")


def fridge_cabinet():
    profiles = [
        (.620, 1.410, .055, .776, -.432),
        (.652, 1.455, .060, .780, -.403),
        (.652, 1.455, .060, .780, .108),
        (.626, 1.425, .052, .780, .135),
        (.568, 1.334, .038, .780, .135),
        (.538, 1.301, .032, .780, .111),
        (.522, 1.280, .029, .780, -.349),
    ]
    lined_cabinet(profiles, "Mint enamel")
    box("Recessed plinth", 0, -.138, .037, .555, .454, .074, .016, "Rubber")
    box("Lower chrome apron", 0, .138, .094, .530, .024, .032, .008, "Chrome", 2)
    for height in (.473, .782, 1.092):
        box("Liner shelf", 0, -.120, height, .505, .443, .022, .004, "Porcelain liner")
        box("Shelf trim", 0, .102, height, .488, .018, .023, .004, "Chrome")


def fridge_door():
    box("Soft enamel face", 0, .161, .799, .636, .106, 1.376, .046, "Mint enamel", 4)
    box("Door gasket", 0, .109, .799, .563, .026, 1.307, .012, "Rubber", 2)
    box("Inner door liner", 0, .090, .799, .519, .042, 1.242, .016, "Porcelain liner", 2)
    for height in (.46, .709):
        box("Inner door rack", 0, .062, height, .461, .061, .056, .010, "Porcelain liner")
    for height in (.983, 1.175):
        box("Chrome pull mount", -.209, .217, height, .065, .046, .052, .009, "Chrome", 2)
    box("Vertical chrome pull", -.209, .241, 1.079, .045, .033, .257, .014, "Chrome", 3)
    box("Enamel badge back", 0, .215, 1.336, .145, .013, .043, .006, "Chrome")
    box("Enamel badge inset", 0, .222, 1.336, .107, .008, .022, .003, "Rubber")


def cylinder(name, x, depth, height, radius, thickness, finish, *, forward=False, sides=20):
    rotation = (math.pi / 2, 0, 0) if forward else (0, 0, 0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=sides, radius=radius, depth=thickness,
                                        location=(x, -depth, height), rotation=rotation)
    part = bpy.context.object
    part.name = name
    part.data.materials.append(MATERIALS[finish])
    for face in part.data.polygons:
        face.use_smooth = len(face.vertices) == 4


def commercial_range():
    box("Heavy steel chassis", 0, -.113, .499, .769, .742, .775, .017, "Stainless steel", 2)
    box("Toe kick", 0, -.126, .089, .667, .659, .151, .014, "Steel in shadow")
    box("Cooktop rim", 0, -.107, .918, .786, .779, .056, .011, "Stainless steel", 2)
    box("Recessed cooktop", 0, -.111, .947, .727, .714, .010, .003, "Steel in shadow")
    box("Low backsplash", 0, -.464, .970, .745, .057, .052, .009, "Stainless steel")
    for depth in (.100, -.300):
        for x in (-.2, .2):
            cylinder("Burner bezel", x, depth, .950, .144, .007, "Stainless steel")
            cylinder("Cast electric hotplate", x, depth, .955, .131, .008, "Hotplate")
    box("Control fascia", 0, .253, .828, .745, .039, .118, .006, "Steel in shadow")
    for x in (-.268, -.136, -.004, .128, .260):
        cylinder("Control dial", x, .276, .830, .031, .029, "Graphite controls", forward=True, sides=12)
        box("Dial index", x, .291, .846, .008, .003, .020, .001, "Dial marks")
    cylinder("Pilot jewel", .334, .282, .829, .012, .009, "Pilot jewel", forward=True, sides=10)
    box("Oven door seal", 0, .260, .437, .711, .024, .550, .013, "Hotplate")
    box("Oven door", 0, .275, .437, .688, .020, .529, .014, "Stainless steel", 2)
    box("Oven window", 0, .286, .417, .449, .013, .247, .021, "Dark oven glass", 2)
    box("Window reflection", 0, .293, .502, .369, .003, .026, .004, "Hotplate")
    for x in (-.223, .223):
        box("Oven handle bracket", x, .278, .646, .046, .030, .051, .005, "Steel in shadow")
    box("Wide oven handle", 0, .286, .646, .523, .025, .038, .009, "Stainless steel", 2)


def reach_in_cabinet():
    profiles = [
        (.631, 1.389, .015, .795, -.434),
        (.652, 1.412, .017, .795, -.413),
        (.652, 1.412, .017, .795, .113),
        (.638, 1.398, .014, .795, .137),
        (.555, 1.166, .013, .748, .137),
        (.536, 1.147, .012, .748, .112),
        (.518, 1.128, .012, .748, -.357),
    ]
    lined_cabinet(profiles, "Stainless steel")
    box("Steel toe kick", 0, -.136, .051, .559, .520, .102, .009, "Steel in shadow")
    box("Compressor grille frame", 0, .153, 1.415, .614, .033, .130, .005, "Graphite controls")
    box("Recessed compressor vent", -.039, .171, 1.415, .477, .009, .084, .004, "Rubber")
    for height in (1.389, 1.414, 1.439):
        box("Horizontal grille slat", -.040, .179, height, .462, .010, .007, .002, "Steel in shadow")
    box("Temperature indicator", .250, .174, 1.416, .055, .009, .033, .004, "Dark oven glass")
    box("Indicator jewel", .250, .180, 1.416, .018, .004, .009, .001, "Pilot jewel")
    for height in (.244, 1.258):
        box("Exposed hinge plate", .299, .144, height, .057, .046, .069, .007, "Steel in shadow")
    for height in (.399, .705, 1.009):
        box("Shelf rail", 0, .098, height, .517, .018, .023, .004, "Stainless steel")
        for depth in (-.296, -.198, -.100, -.002):
            box("Refrigerator shelf bar", 0, depth, height, .501, .012, .011, .002, "Porcelain liner")


def reach_in_door():
    box("Squared stainless door", 0, .163, .750, .617, .085, 1.202, .014, "Stainless steel", 2)
    box("Door seal", 0, .117, .750, .568, .024, 1.153, .008, "Rubber")
    box("Metal inner panel", 0, .099, .750, .523, .025, 1.111, .012, "Porcelain liner")
    box("Recessed pull backing", -.222, .207, .961, .083, .015, .333, .012, "Graphite controls", 2)
    box("Commercial pull", -.229, .227, .961, .042, .040, .281, .009, "Chrome", 2)
    for height in (.244, 1.258):
        box("Door hinge knuckle", .307, .175, height, .040, .056, .044, .008, "Chrome", 2)


def heating_coil(x, depth):
    segments = 34
    vertices = []
    for index in range(segments + 1):
        progress = index / segments
        angle = math.tau * 2.7 * progress
        radius = .024 + .098 * progress
        for edge in range(4):
            radial = radius + (.009 if edge in (0, 3) else -.009)
            height = .959 if edge < 2 else .940
            vertices.append((x + radial * math.cos(angle), -depth + radial * math.sin(angle), height))
    faces = [(0, 1, 2, 3)]
    for segment in range(segments):
        for edge in range(4):
            current = 4 * segment + edge
            following = 4 * segment + (edge + 1) % 4
            faces.append((current, current + 4, following + 4, following))
    faces.append(tuple(reversed(range(4 * segments, 4 * (segments + 1)))))
    mesh = bpy.data.meshes.new("Spiral heating element")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(mesh.name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    mesh.materials.append(MATERIALS["Coil iron"])


def enamel_range():
    box("Ivory cabinet", 0, -.113, .470, .758, .746, .864, .024, "Ivory enamel", 2)
    box("Recessed toe kick", 0, -.129, .043, .657, .664, .086, .010, "Rubber")
    box("Porcelain cooktop", 0, -.107, .921, .787, .775, .041, .016, "Ivory enamel", 2)
    box("Cooktop backguard", 0, -.469, .967, .749, .054, .066, .010, "Ivory enamel", 2)
    box("Front control panel", 0, .265, .820, .728, .025, .114, .009, "Ivory enamel", 2)
    for x in (-.279, -.177, -.075, .177, .279):
        cylinder("Bakelite knob", x, .283, .818, .027, .025, "Coil iron", forward=True, sides=12)
    box("Oven clock bezel", .053, .279, .822, .113, .012, .052, .004, "Chrome")
    box("Oven clock face", .053, .287, .822, .085, .006, .031, .003, "Dark oven glass")
    box("Clock marking", .053, .292, .822, .041, .003, .006, .001, "Dial marks")
    box("Oven door seam", 0, .264, .454, .712, .024, .480, .014, "Rubber")
    box("Enamel oven door", 0, .277, .454, .689, .020, .453, .017, "Ivory enamel", 2)
    box("Horizontal oven glass", 0, .289, .439, .440, .012, .124, .021, "Dark oven glass", 2)
    box("Oven pull", 0, .287, .618, .535, .024, .036, .009, "Chrome", 2)
    box("Drawer seam", 0, .263, .154, .699, .019, .110, .006, "Rubber")
    box("Enamel drawer", 0, .277, .151, .686, .019, .090, .009, "Ivory enamel", 2)
    box("Recessed drawer pull", 0, .288, .166, .226, .010, .022, .005, "Steel in shadow")
    for depth in (.100, -.300):
        for x in (-.2, .2):
            cylinder("Chrome drip pan", x, depth, .940, .144, .010, "Chrome", sides=18)
            heating_coil(x, depth)


def bottom_freezer_cabinet():
    profiles = [
        (.627, 1.414, .024, .780, -.432),
        (.651, 1.442, .028, .779, -.415),
        (.651, 1.442, .028, .779, .113),
        (.636, 1.421, .023, .779, .139),
        (.550, .886, .021, 1.011, .139),
        (.535, .863, .019, 1.011, .110),
        (.521, .844, .017, 1.011, -.353),
    ]
    lined_cabinet(profiles, "Slate enamel")
    box("Recessed plinth", 0, -.117, .039, .554, .503, .078, .013, "Rubber")
    box("Freezer reveal", 0, .140, .304, .623, .012, .469, .011, "Rubber")
    box("Freezer drawer front", 0, .169, .297, .610, .072, .438, .018, "Slate enamel", 2)
    box("Freezer pull recess", 0, .203, .492, .349, .010, .039, .004, "Dark oven glass")
    box("Freezer pull lip", 0, .209, .506, .334, .010, .008, .003, "Steel in shadow")
    for height in (.787, 1.049, 1.280):
        box("Interior shelf", 0, -.117, height, .506, .432, .018, .004, "Porcelain liner")
        box("Shelf edge", 0, .100, height, .502, .015, .021, .004, "Steel in shadow")
    box("Refrigerator drawer front", 0, .098, .646, .492, .017, .111, .008, "Porcelain liner")
    box("Interior drawer pull", 0, .109, .670, .182, .007, .018, .004, "Interior shadow")


def bottom_freezer_door():
    # This is the only moving panel. The freezer drawer is part of the cabinet mesh.
    box("Slab refrigerator door", 0, .170, 1.018, .625, .078, .927, .018, "Slate enamel", 3)
    box("Refrigerator gasket", 0, .128, 1.018, .568, .024, .890, .008, "Rubber")
    box("Refrigerator door liner", 0, .111, 1.018, .532, .020, .861, .011, "Porcelain liner")
    for height in (.786, 1.116):
        box("Inner door shelf", 0, .086, height, .453, .064, .034, .007, "Porcelain liner")
        box("Inner door rail", 0, .052, height + .025, .435, .014, .054, .006, "Interior shadow")
    box("Refrigerator pull recess", 0, .208, .585, .349, .009, .040, .005, "Dark oven glass")
    box("Refrigerator pull lip", 0, .215, .570, .334, .009, .009, .003, "Steel in shadow")


def cooktop_ring(x, depth, radius, width, finish):
    segments = 24
    vertices = []
    for index in range(segments):
        angle = math.tau * index / segments
        for r in (radius, radius - width):
            vertices.append((x + math.cos(angle) * r, -depth + math.sin(angle) * r, .9586))
    faces = []
    for index in range(segments):
        outer = 2 * index
        following = 2 * ((index + 1) % segments)
        faces.append((outer, following, following + 1, outer + 1))
    mesh = bpy.data.meshes.new("Printed cooking ring")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    ring = bpy.data.objects.new(mesh.name, mesh)
    bpy.context.scene.collection.objects.link(ring)
    mesh.materials.append(MATERIALS[finish])


def glass_top_range():
    box("Slate oven chassis", 0, -.111, .497, .763, .745, .830, .018, "Slate enamel", 2)
    box("Recessed base", 0, -.125, .052, .664, .653, .104, .009, "Rubber")
    box("Cooktop edge", 0, -.107, .923, .782, .776, .042, .010, "Steel in shadow", 2)
    box("Ceramic glass slab", 0, -.107, .947, .776, .766, .021, .010, "Ceramic glass", 2)
    box("Control glass", 0, .269, .832, .739, .033, .105, .010, "Ceramic glass", 2)
    box("Timer readout", 0, .287, .831, .106, .005, .038, .003, "Dark oven glass")
    for x in (-.032, -.010, .012, .034):
        box("Timer mark", x, .290, .831, .011, .003, .006, .001, "Chrome")
    for x in (-.294, -.213, -.133, .133, .213, .294):
        box("Touch key marking", x, .287, .831, .028, .005, .006, .001, "Steel in shadow")
    box("Oven door surround", 0, .260, .447, .722, .033, .587, .014, "Rubber", 2)
    box("Full-width oven glass", 0, .276, .445, .687, .023, .543, .021, "Ceramic glass", 2)
    box("Inset oven window", 0, .288, .434, .531, .008, .304, .018, "Dark oven glass", 2)
    box("Oven window upper edge", 0, .294, .574, .489, .004, .014, .002, "Hotplate")
    box("Brushed oven pull", 0, .290, .680, .572, .022, .029, .007, "Stainless steel", 2)
    box("Lower kick strip", 0, .266, .119, .706, .023, .025, .004, "Steel in shadow")
    for depth in (.100, -.300):
        for x in (-.2, .2):
            cooktop_ring(x, depth, .137, .006, "Steel in shadow")
            cooktop_ring(x, depth, .085, .004, "Hotplate")


def hotel_mini_cabinet():
    profiles = [
        (.395, .394, .033, .217, -.153),
        (.427, .411, .040, .215, -.135),
        (.427, .411, .040, .215, .143),
        (.412, .400, .035, .215, .168),
        (.364, .344, .024, .214, .168),
        (.342, .328, .020, .214, .147),
        (.328, .311, .018, .214, -.112),
    ]
    lined_cabinet(profiles, "Ivory enamel")
    box("Recessed rubber feet", 0, .008, .015, .359, .280, .030, .010, "Rubber")
    box("Liner shelf", 0, .008, .206, .319, .234, .012, .003, "Porcelain liner")
    box("Chrome shelf edge", 0, .124, .208, .313, .014, .012, .003, "Chrome")
    box("Chiller compartment", 0, -.024, .308, .301, .170, .060, .009, "Interior shadow")
    box("Chiller door", 0, .066, .307, .283, .014, .050, .005, "Porcelain liner")


def hotel_mini_door():
    box("Rounded ivory door", 0, .185, .217, .414, .065, .367, .028, "Ivory enamel", 3)
    box("Flexible door seal", 0, .152, .217, .372, .018, .328, .008, "Rubber")
    box("Cream interior liner", 0, .138, .217, .340, .021, .298, .008, "Porcelain liner", 2)
    box("Door pocket", 0, .113, .127, .294, .050, .030, .007, "Porcelain liner")
    box("Chrome latch base", -.107, .213, .291, .117, .020, .036, .007, "Chrome", 2)
    box("Inset latch lever", -.109, .227, .293, .080, .013, .022, .004, "Rubber")
    box("Chrome latch lip", -.110, .233, .282, .073, .012, .007, .002, "Chrome")


def bar_mini_cabinet():
    profiles = [
        (.410, .404, .010, .219, -.155),
        (.427, .416, .012, .217, -.145),
        (.427, .416, .012, .217, .154),
        (.412, .403, .010, .217, .174),
        (.361, .298, .009, .249, .174),
        (.344, .281, .008, .249, .152),
        (.331, .267, .007, .249, -.119),
    ]
    lined_cabinet(profiles, "Stainless steel")
    box("Dark recessed base", 0, .005, .014, .366, .298, .028, .008, "Rubber")
    box("Paintable bottom grille frame", 0, .174, .062, .402, .046, .076, .005, "Graphite controls")
    box("Lower compressor vent", .020, .200, .063, .314, .010, .054, .003, "Rubber")
    for height in (.045, .057, .069, .081):
        box("Horizontal steel slat", .020, .206, height, .302, .009, .004, .001, "Steel in shadow")
    box("Indicator housing", -.165, .201, .063, .034, .011, .026, .004, "Dark oven glass")
    box("Indicator dot", -.165, .208, .063, .012, .006, .008, .002, "Pilot jewel")
    for span in (-.076, -.014, .048, .110):
        box("Shelf wire", 0, span, .245, .320, .008, .008, .002, "Stainless steel")
    box("Shelf edge", 0, .130, .244, .328, .015, .016, .003, "Steel in shadow")


def bar_mini_door():
    box("Square brushed steel door", 0, .187, .253, .406, .054, .294, .010, "Stainless steel", 2)
    box("Dark door gasket", 0, .155, .253, .371, .020, .274, .007, "Rubber")
    box("Liner panel", 0, .143, .252, .334, .019, .252, .006, "Porcelain liner")
    box("Vertical pull recess", -.135, .212, .276, .057, .013, .168, .005, "Graphite controls")
    for height in (.223, .329):
        box("Brushed pull mount", -.135, .223, height, .030, .023, .028, .004, "Steel in shadow")
    box("Brushed vertical pull", -.135, .234, .276, .025, .021, .139, .005, "Chrome", 2)


def write_png(path, swatches):
    size = 32
    pixels = swatches + [bytes((0, 0, 0, 255))] * (16 - len(swatches))
    rows = bytearray()
    for y in range(size):
        rows.append(0)
        for x in range(size):
            rows += pixels[(3 - y // 8) * 4 + x // 8]

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    path.write_bytes(b"\x89PNG\r\n\x1a\n" +
                     chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)) +
                     chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


def export(parts, asset, origin=Vector((0, 0, 0))):
    vertices, normals, faces = [], [], []
    colors = list(PALETTE)
    uv = [f"vt {(index % 4 + .5) / 4:.6f} {(index // 4 + .5) / 4:.6f}" for index in range(len(colors))]
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for part in parts:
        evaluated = part.evaluated_get(depsgraph)
        mesh = evaluated.to_mesh()
        matrix = evaluated.matrix_world
        normal_matrix = matrix.to_3x3().inverted().transposed()
        offset = len(vertices) + 1
        try:
            for vertex in mesh.vertices:
                x, y, z = matrix @ vertex.co - origin
                vertices.append(f"v {-x:.6f} {z:.6f} {-y:.6f}")
                nx, ny, nz = (normal_matrix @ vertex.normal).normalized()
                normals.append(f"vn {-nx:.6f} {nz:.6f} {-ny:.6f}")
            mesh.calc_loop_triangles()
            for face in mesh.loop_triangles:
                swatch = colors.index(mesh.materials[face.material_index].name) + 1
                indices = [offset + i for i in reversed(face.vertices)]
                faces.append("f " + " ".join(f"{i}/{swatch}/{i}" for i in indices))
        finally:
            evaluated.to_mesh_clear()
    if len(vertices) > 800:
        raise ValueError(f"{asset} has {len(vertices)} vertices. The game expects up to 800 per mesh.")
    data = "\n".join([f"o {asset}", *vertices, *normals, *uv, *faces, ""])
    (PACKAGE / "Models" / (asset + ".obj")).write_text(data, encoding="utf-8")


def render_icon(scene, asset, target, size):
    def look_at(obj, aim):
        obj.rotation_euler = (Vector(aim) - obj.location).to_track_quat("-Z", "Y").to_euler()

    camera = bpy.data.objects.new("Icon camera", bpy.data.cameras.new("Icon camera"))
    scene.collection.objects.link(camera)
    camera.location = Vector(target) + Vector((1.7, -3.4, 1.58))
    look_at(camera, target)
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = size
    scene.camera = camera
    for name, position, energy in (("Key", (2, -3, 4), 320), ("Fill", (-2, -1, 2), 180), ("Rim", (1, 3, 3), 240)):
        light = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA"))
        scene.collection.objects.link(light)
        light.location = position
        light.data.energy = energy
        light.data.size = 2.6
        look_at(light, target)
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
    write_png(PACKAGE / "Textures" / "KitchenPaint.png",
              [bytes.fromhex(paint or color) + b"\xff" for color, paint, _ in PALETTE.values()])
    write_png(PACKAGE / "Textures" / "KitchenPaintExtra.png",
              [bytes((smoothness, 0, 255 if paint else 0, 255)) for _, paint, smoothness in PALETTE.values()])
    fridge_styles = (
        ("Rounded Enamel Fridge", "Rounded_Enamel_Fridge", fridge_cabinet, fridge_door, HINGE, (0, .095, .76), 1.77),
        ("Stainless Commercial Reach-In Fridge", "Stainless_Reach_In_Fridge",
         reach_in_cabinet, reach_in_door, HINGE, (0, .095, .76), 1.77),
        ("Modern Bottom-Freezer Fridge", "Modern_Bottom_Freezer_Fridge",
         bottom_freezer_cabinet, bottom_freezer_door, HINGE, (0, .095, .76), 1.77),
        ("Rounded Hotel Mini Fridge", "Rounded_Hotel_Mini_Fridge",
         hotel_mini_cabinet, hotel_mini_door, MINI_HINGE, (0, -.02, .21), .68),
        ("Vented Steel Bar Fridge", "Vented_Steel_Bar_Fridge",
         bar_mini_cabinet, bar_mini_door, MINI_HINGE, (0, -.02, .21), .68),
    )
    for index, (name, asset, cabinet, door, hinge, target, size) in enumerate(fridge_styles):
        scene = bpy.context.scene if index == 0 else bpy.data.scenes.new(name)
        scene.name = name
        bpy.context.window.scene = scene
        cabinet()
        body_parts = list(scene.objects)
        export(body_parts, asset + "_Cabinet")
        door()
        export([obj for obj in scene.objects if obj not in body_parts], asset + "_Door", hinge)
        render_icon(scene, asset, target, size)

    range_styles = (
        ("Stainless Commercial Electric Range", "Stainless_Commercial_Electric_Range",
         "Stainless_Range", commercial_range, ("Burner bezel", "Cast electric hotplate")),
        ("Enamel Coil Range", "Enamel_Coil_Range",
         "Enamel_Coil_Range", enamel_range, ("Chrome drip pan", "Spiral heating element")),
        ("Flush Glass-Top Range", "Flush_Glass_Top_Range",
         "Flush_Glass_Top_Range", glass_top_range, ("Printed cooking ring",)),
    )
    for name, icon, asset, model, burner_names in range_styles:
        scene = bpy.data.scenes.new(name)
        bpy.context.window.scene = scene
        model()
        burners = [obj for obj in scene.objects if obj.name.startswith(burner_names)]
        export(burners, asset + "_Burners")
        export([obj for obj in scene.objects if obj not in burners], asset + "_Body")
        render_icon(scene, icon, (0, .1, .49), 1.38)

    bpy.context.window.scene = bpy.data.scenes[fridge_styles[0][0]]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Kitchen Model Drafts.blend"))


if __name__ == "__main__":
    build()
