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
COUNTER_PALETTE = {
    "Counter worktop": ("677C73", "FF0000", 54),
    "Counter edge": ("49554E", None, 44),
    "Counter toe kick": ("373C38", None, 31),
    "Recessed oak": ("795537", None, 37),
    "Honey oak": ("AF7D4F", None, 45),
    "Natural oak": ("A4754B", None, 43),
    "Shaded oak": ("996B47", None, 40),
    "Golden oak": ("B78A5C", None, 44),
}
COOKER_PALETTE = {
    "Cooker enamel": ("DAD6C9", "FF0000", 100),
    "Cooker slate": ("43575A", "FF0000", 83),
    "Cooker trim": ("B9C7CA", None, 136),
    "Cooker cavity": ("6F7C7A", None, 70),
    "Cooker window": ("253C42", None, 151),
    "Cooker mesh": ("46595D", None, 52),
    "Cooker black": ("293231", None, 34),
    "Cooker display": ("A5D9BD", None, 85),
    "Toaster enamel": ("A96E48", "FF0000", 100),
}
CLUTTER_PALETTE = {
    "Maple": ("C69E69", None, 53),
    "Light maple": ("D8B780", None, 58),
    "Shaded maple": ("AC8154", None, 48),
    "Knife grip": ("313836", None, 36),
    "Rack chrome": ("CCD7DA", None, 154),
    "Rack tray": ("536665", "FF0000", 59),
    "Rack recess": ("394C4C", None, 48),
    "Rack porcelain": ("EAE4D6", None, 107),
    "Rack blue stoneware": ("739CA9", None, 101),
    "Timber holder": ("B7895C", "FF0000", 61),
    "Brushed holder steel": ("BDC8CB", "FF0000", 119),
    "Towel paper": ("F2EEE3", None, 30),
    "Towel edge": ("DCD4C5", None, 31),
    "Towel core": ("A79476", None, 37),
}
CABINET_PALETTE = {
    "Sage cabinet enamel": ("748C77", "FF0000", 63),
    "Shaker panel enamel": ("687D6B", "E00000", 49),
    "Warm worktop": ("D5CCB9", None, 74),
    "Rounded worktop edge": ("BFB29D", None, 66),
    "Cabinet toe kick": ("3B4742", None, 34),
    "Cabinet shadow gap": ("3F4B42", None, 39),
    "Cabinet satin hardware": ("AEBABB", None, 124),
    "Upper cabinet oak": ("B48A5D", "FF0000", 63),
    "Upper recessed oak": ("9C754C", "DB0000", 56),
    "Oak door highlight": ("BA976C", None, 51),
}
MATERIALS = {}
# Blender scene coordinates for the game's (-.33661, 0, .15230) hinge.
HINGE = Vector((.33661, -.15230, 0))
MINI_HINGE = Vector((.210384, -.192938, 0))


def make_materials():
    def linear(channel):
        value = channel / 255
        return value / 12.92 if value <= .04045 else ((value + .055) / 1.055) ** 2.4

    palettes = PALETTE | COUNTER_PALETTE | COOKER_PALETTE | CLUTTER_PALETTE | CABINET_PALETTE
    for name, (color, _, smoothness) in palettes.items():
        material = bpy.data.materials.new(name)
        material.diffuse_color = tuple(map(linear, bytes.fromhex(color))) + (1,)
        material.use_nodes = True
        shader = material.node_tree.nodes["Principled BSDF"]
        shader.inputs["Base Color"].default_value = material.diffuse_color
        shader.inputs["Roughness"].default_value = 1 - smoothness / 255
        if name in {"Chrome", "Stainless steel", "Steel in shadow", "Rack chrome",
                    "Brushed holder steel", "Cabinet satin hardware"}:
            shader.inputs["Metallic"].default_value = .55
        MATERIALS[name] = material

    # The thumbnail uses faint reflections. The game uses the stock Glass material.
    glass = bpy.data.materials.new("Cooler glazing")
    glass.use_nodes = True
    nodes = glass.node_tree.nodes
    links = glass.node_tree.links
    clear = nodes.new("ShaderNodeBsdfTransparent")
    clear.inputs["Color"].default_value = (.90, .96, .99, 1)
    reflection = nodes.new("ShaderNodeBsdfGlossy")
    reflection.inputs["Roughness"].default_value = .12
    blend = nodes.new("ShaderNodeMixShader")
    blend.inputs[0].default_value = .16
    links.new(clear.outputs[0], blend.inputs[1])
    links.new(reflection.outputs[0], blend.inputs[2])
    links.new(blend.outputs[0], nodes["Material Output"].inputs["Surface"])
    MATERIALS["Cooler glazing"] = glass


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
    return part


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


def lunch_cooler_cabinet():
    profiles = [
        (.411, .395, .016, .220, -.153),
        (.429, .415, .018, .216, -.144),
        (.429, .415, .018, .216, .146),
        (.415, .400, .016, .216, .169),
        (.365, .353, .012, .222, .169),
        (.346, .336, .010, .222, .148),
        (.330, .322, .009, .222, -.117),
    ]
    lined_cabinet(profiles, "Slate enamel")
    box("Recessed base", 0, .005, .017, .361, .303, .034, .008, "Rubber")
    for height in (.141, .248):
        for depth in (-.073, -.010, .053, .114):
            box("Cooler shelf wire", 0, depth, height, .321, .009, .008, .002, "Porcelain liner")
        box("Shelf edge", 0, .132, height, .324, .016, .012, .003, "Chrome")
    box("Recessed upper liner", 0, .057, .373, .290, .168, .018, .005, "Porcelain liner")


def lunch_cooler_door():
    for x in (-.190, .190):
        box("Paintable door stile", x, .185, .219, .036, .065, .367, .006, "Slate enamel", 2)
    for height in (.052, .388):
        box("Paintable cross rail", 0, .185, height, .388, .065, .039, .007, "Slate enamel", 2)
    for x in (-.171, .171):
        box("Dark glass seal", x, .196, .222, .014, .023, .307, .003, "Rubber")
    for height in (.070, .369):
        box("Horizontal glass seal", 0, .196, height, .348, .023, .014, .003, "Rubber")
    for height in (.175, .284):
        box("Pull mount", -.187, .219, height, .027, .025, .024, .004, "Steel in shadow")
    box("Slim chrome pull", -.187, .236, .230, .022, .021, .141, .006, "Chrome", 2)
    box("Cooler nameplate", .096, .218, .388, .106, .006, .011, .002, "Steel in shadow")


def lunch_cooler_glazing():
    corners = [(-.171, -.208, .069), (.171, -.208, .069), (.171, -.208, .372), (-.171, -.208, .372)]
    mesh = bpy.data.meshes.new("Cooler glass pane")
    mesh.from_pydata(corners * 2, [], [(0, 1, 2, 3), (7, 6, 5, 4)])
    mesh.update()
    obj = bpy.data.objects.new(mesh.name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(MATERIALS["Cooler glazing"])
    return obj


def tray_surface(name, outline, profile):
    # A continuous section from the underside, around the lip, and back across the serving surface.
    count = len(outline)
    vertices = [(x * radius, y * radius, height)
                for radius, height, _ in profile for x, y in outline]
    faces = [tuple(reversed(range(count)))]
    finishes = [profile[0][2]]
    for ring, (_, _, finish) in enumerate(profile[1:]):
        start = ring * count
        for index in range(count):
            a = start + index
            b = start + (index + 1) % count
            faces.append((a, b, b + count, a + count))
            finishes.append(finish)
    faces.append(tuple(range(len(vertices) - count, len(vertices))))
    finishes.append(profile[-1][2])

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    tray = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(tray)
    slots = {finish: index for index, finish in enumerate(dict.fromkeys(finishes))}
    for finish in slots:
        mesh.materials.append(MATERIALS[finish])
    for face, finish in zip(mesh.polygons, finishes):
        face.material_index = slots[finish]
        face.use_smooth = len(face.vertices) == 4
    tray.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return tray


def stainless_serving_pan():
    outline = [(x, y) for x, _, y in rounded_ring(2, 2, .250, 0, 0)]
    tray_surface("Pressed one-piece steel pan", outline, [
        (.407, .0008, "Steel in shadow"),
        (.430, .004, "Steel in shadow"),
        (.455, .021, "Stainless steel"),
        (.486, .023, "Stainless steel"),
        (.494, .029, "Stainless steel"),
        (.487, .035, "Chrome"),
        (.448, .035, "Stainless steel"),
        (.438, .028, "Stainless steel"),
        (.415, .006, "Steel in shadow"),
        (.391, .004, "Stainless steel"),
    ])
    for x in (-.469, .469):
        box("Flush grip insert", x, 0, .035, .025, .231, .004, .001, "Graphite controls")


def ceramic_serving_platter():
    outline = [(math.cos(math.tau * step / 40), .960 * math.sin(math.tau * step / 40))
               for step in range(40)]
    tray_surface("Shallow glazed ceramic platter", outline, [
        (.405, .0006, "Porcelain liner"),
        (.425, .002, "Porcelain liner"),
        (.461, .010, "Porcelain liner"),
        (.488, .024, "Ivory enamel"),
        (.495, .032, "Ivory enamel"),
        (.483, .035, "Ivory enamel"),
        (.461, .032, "Ivory enamel"),
        (.443, .025, "Interior shadow"),
        (.433, .020, "Ivory enamel"),
        (.405, .008, "Porcelain liner"),
        (.383, .004, "Porcelain liner"),
    ])


def molded_cafeteria_tray():
    outline = [(x, y) for x, _, y in rounded_ring(2, 1.94, .385, 0, 0)]
    molded = "Graphite controls"
    tray_surface("Molded cafeteria tray", outline, [
        (.407, .001, molded),
        (.430, .004, molded),
        (.454, .018, molded),
        (.486, .027, molded),
        (.496, .033, molded),
        (.483, .039, molded),
        (.443, .039, molded),
        (.430, .032, molded),
        (.413, .009, molded),
        (.391, .004, molded),
    ])
    for x in (-.462, .462):
        for depth in (-.089, -.045, 0, .045, .089):
            box("Molded grip rib", x, depth, .0395, .028, .009, .004, .0015, molded)


def open_leg_serving_station():
    box("Stainless serving surface", 0, 0, .708, 1.980, .984, .040, .015, "Stainless steel", 2)
    box("Shallow steel apron", 0, 0, .657, 1.909, .911, .071, .007, "Steel in shadow")
    for x in (-.859, .859):
        for depth in (-.373, .373):
            box("Square stainless tube leg", x, depth, .327, .060, .060, .605, .008, "Stainless steel")
            box("Leveling foot", x, depth, .022, .072, .072, .044, .007, "Graphite controls")
        box("End stretcher", x, 0, .197, .049, .692, .044, .006, "Steel in shadow")
    box("Clearance stretcher", 0, -.373, .197, 1.697, .044, .044, .006, "Steel in shadow")


def laminate_buffet_table():
    box("Laminate worktop", 0, 0, .716, 1.970, .974, .024, .009, "Ivory enamel", 2)
    box("Dark edge band", 0, 0, .693, 1.982, .986, .028, .012, "Hotplate", 2)
    box("Recessed top reinforcement", 0, 0, .663, 1.892, .880, .035, .006, "Steel in shadow")
    for x in (-.800, .800):
        box("Slab end support", x, 0, .339, .090, .746, .638, .012, "Hotplate", 2)
        box("Recessed toe rail", x, 0, .019, .104, .720, .038, .005, "Rubber")
        for depth in (-.335, .335):
            box("Satin edge insert", x, depth, .339, .095, .021, .612, .004, "Steel in shadow")
    box("Central modesty panel", 0, 0, .454, 1.524, .051, .392, .009, "Hotplate")
    box("Modesty panel lower edge", 0, 0, .259, 1.526, .056, .018, .004, "Steel in shadow")


def wood_front_cafeteria_counter():
    box("Paintable worktop", 0, 0, .705, 1.983, .984, .046, .010, "Counter worktop", 2)
    box("Shadow line below top", 0, 0, .670, 1.894, .885, .035, .006, "Counter edge")
    box("Recessed toe kick", 0, 0, .047, 1.680, .708, .094, .009, "Counter toe kick")
    box("Wood cabinet", 0, 0, .372, 1.731, .790, .573, .012, "Recessed oak")
    oak = ("Natural oak", "Honey oak", "Shaded oak", "Golden oak", "Natural oak",
           "Honey oak", "Natural oak", "Golden oak", "Shaded oak")
    for side in (-1, 1):
        box("Solid oak end", side * .876, 0, .372, .059, .836, .572, .009, "Natural oak", 2)
        box("Oak bottom rail", 0, side * .409, .108, 1.695, .027, .032, .004, "Shaded oak")
        box("Oak upper rail", 0, side * .409, .632, 1.695, .027, .041, .004, "Natural oak")
        for index, finish in enumerate(oak):
            box("Vertical oak stave", (index - 4) * .184, side * .408, .368,
                .180, .039, .487, .004, finish)


def appliance_outline(segments, width=1, depth=1):
    return [(width * math.cos(math.tau * step / segments), depth * math.sin(math.tau * step / segments))
            for step in range(segments)]


def shaped_tube(name, path, radius, finish):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 5
    curve.bevel_depth = radius
    curve.bevel_resolution = 1
    curve.use_fill_caps = True
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(len(path) - 1)
    for point, (x, depth, height, taper) in zip(spline.bezier_points, path):
        point.co = (x, -depth, height)
        point.radius = taper
        point.handle_left_type = point.handle_right_type = "AUTO"
    part = bpy.data.objects.new(name, curve)
    bpy.context.scene.collection.objects.link(part)
    part.data.materials.append(MATERIALS[finish])


def enamel_kettle_and_tin():
    kettle = tray_surface("Rounded enamel kettle", appliance_outline(18), [
        (.091, .004, "Steel in shadow"),
        (.109, .012, "Chrome"),
        (.119, .024, "Ivory enamel"),
        (.133, .066, "Ivory enamel"),
        (.133, .120, "Ivory enamel"),
        (.124, .170, "Ivory enamel"),
        (.100, .218, "Ivory enamel"),
        (.086, .228, "Chrome"),
        (.082, .246, "Ivory enamel"),
        (.048, .256, "Ivory enamel"),
    ])
    kettle.location.x = .086
    shaped_tube("Tapered enamel spout", [
        (.174, .038, .082, 1.3), (.236, .062, .118, .94),
        (.285, .080, .213, .69), (.320, .085, .232, .60),
    ], .027, "Ivory enamel")
    shaped_tube("Arched kettle handle", [
        (-.014, -.007, .181, .80), (-.020, -.007, .268, .94), (.033, -.007, .319, 1.20),
        (.111, -.007, .326, 1.20), (.179, -.007, .285, .94), (.179, -.007, .204, .80),
    ], .014, "Coil iron")
    cylinder("Lid knob", .086, 0, .267, .022, .021, "Coil iron", sides=12)

    tin = tray_surface("Seamed instant coffee tin", appliance_outline(16), [
        (.054, .001, "Steel in shadow"),
        (.061, .009, "Chrome"),
        (.059, .021, "Pilot jewel"),
        (.059, .156, "Pilot jewel"),
        (.061, .164, "Chrome"),
        (.062, .178, "Steel in shadow"),
        (.055, .182, "Chrome"),
    ])
    tin.location = (-.334, .063, 0)
    box("Cream tin label", -.334, -.002, .096, .071, .018, .071, .006, "Porcelain liner")
    box("Coffee label stripe", -.334, .008, .099, .050, .003, .015, .002, "Pilot jewel")


def compact_jug_and_caddy():
    jug = tray_surface("Compact electric jug", appliance_outline(14, .98, .94), [
        (.109, .003, "Rubber"),
        (.125, .012, "Coil iron"),
        (.125, .028, "Coil iron"),
        (.112, .037, "Steel in shadow"),
        (.105, .044, "Slate enamel"),
        (.111, .098, "Slate enamel"),
        (.106, .237, "Slate enamel"),
        (.093, .280, "Slate enamel"),
        (.078, .304, "Coil iron"),
        (.074, .313, "Coil iron"),
    ])
    jug.location.x = .089
    shaped_tube("Jug pour lip", [
        (.149, .008, .256, 1.30), (.193, .020, .277, 1.10), (.238, .030, .301, .70),
    ], .024, "Slate enamel")
    shaped_tube("Easy-grip jug handle", [
        (.019, .009, .270, .85), (-.064, .009, .258, 1.06), (-.084, .009, .191, 1.11),
        (-.073, .009, .124, 1.00), (-.010, .009, .095, .84),
    ], .015, "Coil iron")
    box("Water level window", .098, .105, .164, .032, .012, .126, .005, "Dark oven glass")
    for height in (.135, .191):
        box("Water level marking", .098, .112, height, .016, .003, .004, .001, "Dial marks")
    box("Power switch", .059, .111, .060, .037, .010, .020, .003, "Pilot jewel")

    box("Packet caddy base", -.320, -.058, .015, .168, .149, .030, .006, "Coil iron")
    box("Caddy front rail", -.320, .011, .048, .163, .016, .056, .004, "Hotplate")
    box("Caddy back rail", -.320, -.120, .060, .163, .016, .082, .004, "Hotplate")
    for x in (-.395, -.245):
        box("Caddy side rail", x, -.055, .049, .015, .118, .055, .003, "Coil iron")
    for index, (depth, height, label) in enumerate((
            (-.091, .131, "Pilot jewel"), (-.057, .114, "Steel in shadow"), (-.020, .098, "Pilot jewel"))):
        x = -.326 + (.009 if index == 1 else 0)
        box("Paper coffee packet", x, depth, height, .109, .010, .128, .004, "Porcelain liner")
        box("Packet label", x, depth + .006, height + .030, .080, .003, .020, .002, label)


def diner_carafe_brewer():
    box("Stainless brew base", 0, 0, .025, .393, .219, .049, .008, "Stainless steel", 2)
    box("Dark base junction", 0, 0, .010, .368, .208, .019, .005, "Coil iron")
    box("Enamel reservoir tower", -.111, -.008, .198, .157, .200, .309, .013, "Ivory enamel", 2)
    box("Square stainless canopy", 0, .002, .371, .383, .213, .081, .009, "Stainless steel", 2)
    box("Brewing head", .075, .017, .306, .192, .171, .058, .008, "Hotplate")
    box("Diner switch panel", -.110, .100, .365, .127, .011, .050, .004, "Coil iron")
    box("Red rocker switch", -.133, .108, .365, .026, .009, .020, .003, "Pilot jewel")
    box("Switch panel mark", -.091, .108, .365, .038, .004, .005, .001, "Dial marks")
    cylinder("Carafe warming plate", .073, .019, .053, .091, .012, "Coil iron", sides=16)
    liquid = tray_surface("Coffee visible through the carafe", appliance_outline(16), [
        (.058, .062, "Coil iron"),
        (.078, .080, "Coil iron"),
        (.079, .122, "Coil iron"),
        (.075, .151, "Coil iron"),
    ])
    liquid.location = (.073, -.019, 0)
    cylinder("Carafe lid", .073, .019, .239, .056, .021, "Coil iron", sides=16)
    shaped_tube("Diner carafe handle", [
        (.115, .023, .225, .85), (.158, .024, .219, .94), (.174, .024, .157, 1.08),
        (.162, .025, .125, .94), (.141, .025, .116, .76),
    ], .0115, "Coil iron")


def diner_carafe_glazing():
    glass = tray_surface("Clear glass coffee carafe", appliance_outline(20), [
        (.063, .060, "Cooler glazing"),
        (.081, .072, "Cooler glazing"),
        (.086, .092, "Cooler glazing"),
        (.085, .138, "Cooler glazing"),
        (.072, .175, "Cooler glazing"),
        (.054, .209, "Cooler glazing"),
        (.054, .236, "Cooler glazing"),
        (.058, .240, "Cooler glazing"),
    ])
    glass.location = (.073, -.019, 0)
    return glass


def thermal_carafe_brewer():
    box("Low office brew base", 0, 0, .023, .394, .219, .045, .009, "Coil iron", 2)
    box("Rear appliance spine", .012, -.075, .179, .330, .059, .320, .010, "Hotplate")
    box("Paintable control tower", -.125, .012, .191, .106, .181, .337, .010, "Slate enamel", 2)
    box("Paintable low top cover", 0, .001, .363, .389, .214, .075, .014, "Slate enamel", 2)
    box("Top access seam", .004, -.015, .401, .270, .139, .004, .002, "Hotplate")
    box("Upper brewing collar", .052, .021, .307, .181, .155, .048, .007, "Coil iron")
    box("Recessed control strip", -.125, .106, .274, .064, .013, .099, .006, "Dark oven glass", 2)
    box("Timer display inset", -.125, .114, .299, .045, .004, .026, .003, "Steel in shadow")
    cylinder("Brew button", -.125, .115, .251, .012, .009, "Chrome", forward=True, sides=12)
    carafe = tray_surface("Brushed insulated carafe", appliance_outline(18), [
        (.067, .045, "Coil iron"),
        (.078, .055, "Steel in shadow"),
        (.083, .070, "Stainless steel"),
        (.082, .164, "Stainless steel"),
        (.073, .210, "Stainless steel"),
        (.057, .242, "Steel in shadow"),
        (.059, .251, "Coil iron"),
        (.053, .265, "Coil iron"),
    ])
    carafe.location = (.052, -.022, 0)
    box("Insulated pour lip", .029, .091, .248, .036, .042, .018, .005, "Hotplate")
    shaped_tube("Thermal carafe handle", [
        (.092, .029, .241, .81), (.148, .029, .220, 1.0), (.160, .029, .162, 1.1),
        (.151, .029, .121, .94), (.119, .029, .118, .78),
    ], .013, "Coil iron")


def chrome_lever_espresso_machine():
    box("Chrome plinth", 0, .059, .027, .299, .404, .049, .008, "Chrome", 2)
    box("Recessed foot", 0, .033, .011, .277, .345, .022, .006, "Coil iron")
    box("Drip tray recess", 0, .151, .051, .242, .176, .011, .005, "Coil iron")
    for depth in (.089, .119, .149, .179, .209):
        box("Chrome drip tray bar", 0, depth, .058, .220, .009, .007, 0, "Steel in shadow")

    boiler = tray_surface("Chrome pressure boiler", appliance_outline(16), [
        (.081, .047, "Steel in shadow"),
        (.105, .081, "Chrome"),
        (.105, .156, "Ivory enamel"),
        (.104, .184, "Ivory enamel"),
        (.105, .202, "Chrome"),
        (.103, .292, "Chrome"),
        (.092, .330, "Chrome"),
        (.074, .347, "Chrome"),
    ])
    boiler.location.y = .039
    cylinder("Boiler cap", 0, -.039, .360, .032, .026, "Coil iron", sides=14)
    box("Boiler to group bridge", 0, .055, .236, .104, .139, .052, .007, "Stainless steel")
    cylinder("Chrome lever group", 0, .116, .257, .045, .115, "Chrome", sides=12)
    cylinder("Filter collar", 0, .116, .186, .052, .024, "Steel in shadow", sides=12)
    cylinder("Espresso outlet", 0, .117, .169, .021, .017, "Chrome", sides=12)
    shaped_tube("Group-head lever", [
        (0, .113, .304, 1.17), (0, .155, .345, 1), (0, .210, .381, .91), (0, .257, .405, .85),
    ], .009, "Chrome")
    box("Lever grip", 0, .273, .409, .036, .062, .030, .009, "Coil iron")

    cylinder("Pressure gauge bezel", -.070, .061, .289, .027, .027, "Chrome", forward=True, sides=12)
    cylinder("Ivory pressure dial", -.070, .077, .289, .020, .006, "Porcelain liner", forward=True, sides=12)
    pointer = box("Gauge needle", -.070, .081, .290, .005, .003, .026, .001, "Pilot jewel")
    pointer.rotation_euler.y = math.radians(-36)
    shaped_tube("Bent chrome steam wand", [
        (.086, .006, .225, 1.42), (.126, .030, .207, 1),
        (.128, .065, .124, .94), (.107, .111, .099, 1.04),
    ], .007, "Chrome")


def compact_automatic_espresso_machine():
    box("Graphite plinth", 0, .059, .022, .299, .408, .044, .009, "Coil iron", 2)
    box("Paintable rear case", 0, -.045, .185, .285, .203, .310, .016, "Slate enamel", 2)
    for x in (-.111, .111):
        box("Cup bay side", x, .065, .151, .065, .191, .247, .010, "Slate enamel", 2)
    box("Paintable upper shell", 0, .025, .343, .295, .349, .117, .014, "Slate enamel", 2)
    box("Dark bean hopper lid", 0, -.030, .402, .230, .197, .012, .004, "Coil iron", 2)
    box("Recessed cup bay back", 0, .061, .168, .159, .026, .219, .005, "Hotplate")
    box("Control face", 0, .199, .345, .245, .022, .081, .007, "Dark oven glass", 2)
    box("Cool display bar", 0, .212, .364, .114, .005, .014, .003, "Interior shadow")
    for x in (-.066, 0, .066):
        cylinder("Round brew key", x, .214, .331, .017, .011, "Chrome", forward=True, sides=12)
    box("Silver spout mount", 0, .145, .252, .120, .096, .042, .008, "Stainless steel", 2)
    for x in (-.029, .029):
        cylinder("Automatic espresso nozzle", x, .179, .223, .010, .024, "Coil iron", sides=12)
    box("Removable drip plate", 0, .160, .051, .240, .188, .014, .006, "Stainless steel", 2)
    for depth in (.109, .137, .165, .193, .221):
        box("Recessed drip plate slot", 0, depth, .059, .177, .007, .003, 0, "Hotplate")


def countertop_microwave():
    body = [
        box("Rear shell", 0, -.145, .17, .45, .048, .286, .012, "Cooker enamel"),
        box("Cabinet roof", 0, -.006, .299, .45, .299, .034, .009, "Cooker enamel"),
        box("Cabinet floor", 0, -.006, .064, .45, .299, .045, .009, "Cooker enamel"),
        box("Left sidewall", -.205, -.006, .175, .04, .30, .23, .008, "Cooker enamel"),
        box("Control housing", .168, -.004, .179, .112, .301, .25, .008, "Cooker enamel"),
        box("Cavity back", -.039, -.114, .177, .291, .017, .205, .006, "Cooker cavity"),
        box("Cavity liner", -.039, 0, .093, .292, .252, .019, .005, "Cooker cavity"),
        cylinder("Turntable", -.039, .014, .108, .111, .009, "Cooker trim", sides=16),
        box("Control inlay", .168, .153, .185, .091, .019, .221, .006, "Cooker black"),
        box("Display", .168, .165, .251, .061, .007, .03, .003, "Cooker window"),
        box("Ready indicator", .178, .170, .251, .026, .004, .005, .001, "Cooker display"),
    ]
    for x in (-.172, .172):
        body.append(box("Rubber foot", x, .091, .026, .049, .049, .035, .007, "Cooker black"))
    for index in range(6):
        x, height = .151 + .034 * (index % 2), .209 - .03 * (index // 2)
        body.append(box("Key", x, .168, height, .023, .007, .015, .002, "Cooker trim"))
    door = [
        box("Door frame", -.047, .159, .18, .301, .028, .235, .01, "Cooker trim"),
        box("Smoked viewing panel", -.054, .177, .185, .259, .012, .174, .008, "Cooker window"),
        box("Pull handle", .077, .204, .181, .018, .025, .134, .006, "Cooker enamel"),
    ]
    for height in (.129, .232):
        door.append(box("Handle mount", .077, .182, height, .015, .032, .021, .003, "Cooker trim"))
    for height in (.124, .145, .166, .187, .208, .229, .25):
        door.append(box("Window screen", -.061, .184, height, .223, .002, .003, .0005, "Cooker mesh"))
    return body, door


def basket_air_fryer():
    body = [
        box("Rounded heating head", 0, -.013, .323, .346, .317, .103, .025, "Cooker slate", 2),
        box("Rear cabinet", 0, -.117, .165, .321, .112, .239, .024, "Cooker slate", 2),
        box("Left side", -.15, -.017, .166, .053, .28, .223, .018, "Cooker slate", 2),
        box("Right side", .15, -.017, .166, .053, .28, .223, .018, "Cooker slate", 2),
        box("Weighted plinth", 0, -.009, .036, .333, .293, .068, .016, "Cooker black", 2),
        box("Control panel", 0, .137, .317, .198, .026, .064, .009, "Cooker black"),
        box("Timer display", 0, .153, .33, .075, .006, .023, .003, "Cooker window"),
        box("Ready indicator", 0, .158, .33, .029, .004, .005, .001, "Cooker display"),
    ]
    for x in (-.069, .069):
        body.append(box("Control button", x, .154, .318, .025, .009, .022, .003, "Cooker trim"))
    for height in (.17, .191, .212, .233):
        body.append(box("Exhaust grille", .178, -.072, height, .004, .066, .008, .001, "Cooker black"))
    basket = [
        box("Basket face", 0, .139, .169, .279, .045, .196, .018, "Cooker slate", 2),
        box("Basket foot", 0, .012, .082, .231, .222, .02, .006, "Cooker black"),
        box("Basket rear wall", 0, -.096, .146, .233, .018, .115, .006, "Cooker cavity"),
        box("Basket left wall", -.108, .016, .144, .016, .213, .106, .005, "Cooker cavity"),
        box("Basket right wall", .108, .016, .144, .016, .213, .106, .005, "Cooker cavity"),
        box("Basket liner", 0, .015, .096, .201, .184, .014, .004, "Cooker mesh"),
        box("Handle collar", 0, .167, .213, .101, .023, .038, .006, "Cooker trim"),
        box("Basket grip", 0, .195, .163, .061, .056, .134, .013, "Cooker black", 2),
    ]
    return body, basket


def compact_toaster_oven():
    body = [
        box("Rear shell", 0, -.138, .172, .432, .055, .259, .011, "Toaster enamel"),
        box("Enamel hood", 0, -.008, .288, .432, .312, .058, .013, "Toaster enamel"),
        box("Left sidewall", -.195, -.006, .174, .042, .312, .204, .008, "Toaster enamel"),
        box("Side control housing", .159, -.006, .174, .114, .312, .204, .008, "Toaster enamel"),
        box("Lower chassis", 0, -.008, .057, .432, .312, .039, .008, "Cooker black"),
        box("Oven liner", -.036, -.106, .17, .286, .018, .188, .006, "Cooker cavity"),
        box("Crumb tray", -.036, .003, .085, .283, .222, .016, .004, "Cooker cavity"),
        box("Lower heater", -.036, .042, .102, .251, .011, .01, .003, "Cooker black"),
        box("Upper heater", -.036, -.042, .253, .251, .012, .011, .004, "Cooker black"),
        box("Brushed control face", .16, .151, .168, .087, .014, .195, .006, "Cooker trim"),
        box("Ready indicator", .162, .161, .103, .024, .007, .007, .002, "Cooker display"),
    ]
    for x in (-.095, .025):
        body.append(box("Oven rack rail", x, .013, .118, .008, .217, .009, .002, "Cooker trim"))
    for depth in (-.078, -.047, -.016, .015, .046, .077, .108):
        body.append(box("Oven rack wire", -.036, depth, .121, .268, .006, .006, .001, "Cooker trim"))
    for x in (-.17, .17):
        body.append(box("Front foot", x, .096, .025, .058, .052, .028, .005, "Cooker black"))
    for height in (.218, .151):
        body.append(cylinder("Knob", .16, .165, height, .023, .022, "Cooker black", forward=True, sides=12))
        body.append(box("Dial index", .16, .177, height + .01, .005, .004, .012, .001, "Cooker trim"))

    door = [
        box("Brushed door frame", -.036, .149, .173, .314, .028, .207, .011, "Cooker trim"),
        box("Smoked door window", -.036, .165, .168, .281, .011, .153, .008, "Cooker window"),
        box("Window lower tint", -.036, .171, .12, .239, .002, .021, .001, "Cooker mesh"),
        box("Door inner liner", -.036, .132, .167, .276, .01, .157, .006, "Cooker cavity"),
        box("Door grip", -.036, .211, .258, .282, .022, .023, .005, "Cooker black"),
    ]
    for x in (-.149, .077):
        door.append(box("Grip mount", x, .184, .258, .027, .041, .023, .005, "Cooker trim"))
    return body, door


def maple_knife_block():
    for x, finish in ((-.047, "Maple"), (0, "Light maple"), (.047, "Maple")):
        part = box("Maple lamination", x, 0, .093, .047, .174, .174, .004, finish)
        for vertex in part.data.vertices:
            if vertex.co.z > 0:
                vertex.co.z += .43 * vertex.co.y
    for x in (-.024, .024):
        part = box("Lamination seam", x, .083, .074, .002, .009, .129, .0008, "Shaded maple")
        part.rotation_euler.x = math.radians(3)
    for x in (-.05, .05):
        box("Rubber foot", x, .060, .004, .025, .026, .008, .002, "Knife grip")

    for x, depth, grip_height in ((-.037, -.037, .067), (.033, -.037, .061),
                                 (-.032, .027, .050), (.031, .027, .044)):
        top = .180 - .43 * depth
        box("Dark slot", x, depth, top + .001, .023, .027, .004, .002, "Shaded maple").rotation_euler.x = .40
        box("Steel bolster", x, depth, top + .007, .015, .016, .012, .003, "Rack chrome")
        grip = box("Knife handle", x, depth + .009, top + grip_height / 2 + .010,
                   .016, .022, grip_height, .004, "Knife grip")
        grip.rotation_euler.x = .19
        box("Handle pin", x, depth + .020, top + grip_height * .55, .004, .003, .004, .001, "Rack chrome")


def chrome_dish_rack():
    def wire(name, start, end, radius=.0036):
        a = Vector((start[0], -start[1], start[2]))
        b = Vector((end[0], -end[1], end[2]))
        delta = b - a
        x, y, z = (a + b) * .5
        part = cylinder(name, x, -y, z, radius, delta.length, "Rack chrome", sides=6)
        part.rotation_mode = "QUATERNION"
        part.rotation_quaternion = delta.to_track_quat("Z", "Y")

    box("Drip tray", 0, 0, .015, .342, .207, .026, .010, "Rack tray")
    box("Recessed drip surface", 0, 0, .028, .311, .175, .007, .007, "Rack recess")
    for depth in (-.082, .082):
        wire("Upper side rail", (-.147, depth, .098), (.147, depth, .098), .004)
        wire("Lower side rail", (-.147, depth, .048), (.147, depth, .048), .004)
    for x in (-.147, .147):
        wire("End crossbar", (x, -.082, .098), (x, .082, .098), .004)
    for x in (-.141, -.093, -.045, .003, .051, .099, .146):
        wire("Raised divider", (x, -.082, .098), (x, -.056, .055))
        wire("Divider bed", (x, -.056, .055), (x, .056, .055))
        wire("Raised divider", (x, .056, .055), (x, .082, .098))
    for x, radius, color in ((-.117, .077, "Rack porcelain"), (-.068, .065, "Rack blue stoneware"),
                             (-.020, .067, "Rack porcelain")):
        plate = cylinder("Drying plate", x, -.006, .044 + radius, radius, .012, color, sides=18)
        plate.rotation_euler.y = math.radians(80)
    box("Utensil cup", .106, .004, .067, .058, .067, .075, .008, "Rack tray")
    box("Utensil cup opening", .106, .004, .106, .046, .053, .007, .005, "Rack recess")
    wire("Utensil handle", (.092, .004, .106), (.086, -.011, .156), .004)
    wire("Utensil handle", (.118, .005, .106), (.128, .017, .149), .004)


def upright_towel_roll(outline, base_height):
    tray_surface("Paper roll with exposed core", outline, [
        (.062, base_height, "Towel edge"),
        (.069, base_height + .004, "Towel edge"),
        (.071, base_height + .011, "Towel paper"),
        (.071, base_height + .226, "Towel paper"),
        (.068, base_height + .234, "Towel edge"),
        (.024, base_height + .235, "Towel paper"),
        (.020, base_height + .229, "Towel core"),
        (.020, base_height + .199, "Towel core"),
    ])
    sheet = box("Loose towel", .041, .066, base_height + .118, .048, .004, .182, .002, "Towel paper")
    sheet.rotation_euler.z = .27
    hem = box("Loose towel edge", .041, .068, base_height + .030, .046, .002, .004, .001, "Towel edge")
    hem.rotation_euler.z = .27


def timber_dowel_towel_holder():
    outline = appliance_outline(24)
    tray_surface("Turned timber base", outline, [
        (.086, 0, "Shaded maple"),
        (.093, .006, "Timber holder"),
        (.094, .016, "Timber holder"),
        (.089, .028, "Timber holder"),
        (.075, .038, "Light maple"),
        (.026, .038, "Timber holder"),
    ])
    cylinder("Timber dowel", 0, 0, .164, .016, .272, "Maple", sides=16)
    tray_surface("Rounded timber finial", outline, [
        (.017, .266, "Timber holder"),
        (.021, .274, "Timber holder"),
        (.021, .286, "Timber holder"),
        (.016, .299, "Light maple"),
        (.010, .302, "Light maple"),
    ])
    upright_towel_roll(outline, .039)


def brushed_steel_towel_holder():
    outline = appliance_outline(24)
    tray_surface("Weighted brushed steel foot", outline, [
        (.097, 0, "Rack recess"),
        (.100, .005, "Rack recess"),
        (.100, .012, "Rack recess"),
        (.098, .015, "Brushed holder steel"),
        (.094, .022, "Brushed holder steel"),
        (.079, .027, "Brushed holder steel"),
        (.028, .027, "Brushed holder steel"),
    ])
    cylinder("Center spindle", 0, 0, .153, .015, .248, "Brushed holder steel", sides=16)
    cylinder("Low top cap", 0, 0, .273, .022, .017, "Brushed holder steel", sides=20)
    upright_towel_roll(outline, .029)
    guide = box("Tear guide stem", -.083, .027, .092, .011, .013, .155, .004, "Rack chrome")
    guide.rotation_euler.z = .10
    box("Tear guide tip", -.079, .029, .171, .020, .018, .015, .005, "Brushed holder steel")


def shaker_base_cabinet():
    plinth = box("Recessed toe kick", 0, -.037, .043, .862, .461, .086, .008, "Cabinet toe kick")
    shell = box("Sage base carcass", 0, -.009, .386, .941, .540, .610, .009, "Sage cabinet enamel")
    box("Dark door shadow", 0, .263, .314, .901, .017, .472, .006, "Cabinet shadow gap")
    box("Wide top drawer", 0, .270, .612, .903, .025, .128, .006, "Sage cabinet enamel")
    box("Shelf-height drawer reveal", 0, .280, .539, .909, .005, .008, .001, "Cabinet shadow gap")
    box("Brushed drawer pull", 0, .298, .619, .180, .024, .022, .006, "Cabinet satin hardware")
    for x in (-.230, .230):
        box("Recessed Shaker door panel", x, .270, .313, .425, .020, .429, .004, "Shaker panel enamel")
        for rail in (.118, .509):
            box("Shaker door rail", x, .286, rail, .425, .019, .036, .004, "Sage cabinet enamel")
        for stile in (-.195, .195):
            box("Shaker door stile", x + stile, .286, .313, .035, .019, .355, .004, "Sage cabinet enamel")
        pull_x = x * .37
        box("Vertical cabinet pull", pull_x, .306, .447, .019, .032, .091, .005, "Cabinet satin hardware")
    edge = box("Rolled worktop edge", 0, .003, .708, .983, .598, .039, .009, "Rounded worktop edge")
    top = box("Warm stone worktop", 0, .003, .733, .994, .607, .030, .010, "Warm worktop")
    return {"Top": (edge, top), "Plinth": (plinth,), "Shell": (shell,)}


def oak_overhead_cabinet():
    shell = (
        box("Recessed wall cleat", 0, .088, -.025, .877, .026, .351, .005, "Cabinet shadow gap"),
        box("Oak upper cabinet box", 0, .208, 0, .933, .235, .409, .009, "Upper cabinet oak"),
        box("Recessed cabinet underside", 0, .220, -.197, .876, .219, .026, .006, "Upper recessed oak"),
    )
    box("Door shadow reveal", 0, .328, .010, .905, .018, .375, .005, "Cabinet shadow gap")
    for x in (-.226, .226):
        box("Oak door frame", x, .344, .010, .437, .027, .365, .007, "Upper cabinet oak")
        box("Recessed door center", x, .357, .012, .373, .007, .304, .005, "Upper recessed oak")
        for grain, height in enumerate((-.102, -.028, .055, .118)):
            box("Oak veneer accent", x + (.006 if grain % 2 else -.009), .361, height,
                .285 + .020 * (grain % 3), .001, .003, .0004, "Oak door highlight")
        box("Under-door handle", x * .48, .371, -.145, .099, .024, .016, .004, "Cabinet satin hardware")
    return {"Shell": shell}


def export_cabinet(scene, asset, continuous_parts):
    continuous_objects = {part for parts in continuous_parts.values() for part in parts}
    export([part for part in scene.objects if part not in continuous_objects], asset, swatches=CABINET_PALETTE)
    for name, parts in continuous_parts.items():
        export(parts, f"{asset}_{name}", swatches=CABINET_PALETTE)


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


def write_paint_maps(name, palette):
    write_png(PACKAGE / "Textures" / (name + ".png"),
              [bytes.fromhex(paint or color) + b"\xff" for color, paint, _ in palette.values()])
    write_png(PACKAGE / "Textures" / (name + "Extra.png"),
              [bytes((smoothness, 0, 255 if paint else 0, 255)) for _, paint, smoothness in palette.values()])


def export(parts, asset, origin=Vector((0, 0, 0)), *, swatches=PALETTE):
    vertices, normals, faces = [], [], []
    colors = list(swatches)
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


def render_icon(scene, asset, target, size, *, angle=(1.7, -3.4, 1.58)):
    def look_at(obj, aim):
        obj.rotation_euler = (Vector(aim) - obj.location).to_track_quat("-Z", "Y").to_euler()

    camera = bpy.data.objects.new("Icon camera", bpy.data.cameras.new("Icon camera"))
    scene.collection.objects.link(camera)
    camera.location = Vector(target) + Vector(angle)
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
    write_paint_maps("KitchenPaint", PALETTE)
    write_paint_maps("WoodCounterPaint", COUNTER_PALETTE)
    write_paint_maps("KitchenCountertopCooker", COOKER_PALETTE)
    write_paint_maps("KitchenClutter", CLUTTER_PALETTE)
    write_paint_maps("KitchenCabinets", CABINET_PALETTE)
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

    cooler = bpy.data.scenes.new("Glass-Front Lunch Cooler")
    bpy.context.window.scene = cooler
    lunch_cooler_cabinet()
    shell = list(cooler.objects)
    export(shell, "Glass_Front_Lunch_Cooler_Cabinet")
    lunch_cooler_door()
    export([obj for obj in cooler.objects if obj not in shell], "Glass_Front_Lunch_Cooler_Door", MINI_HINGE)
    window = lunch_cooler_glazing()
    export([window], "Glass_Front_Lunch_Cooler_Glass", MINI_HINGE, swatches=("Cooler glazing",))
    render_icon(cooler, "Glass_Front_Lunch_Cooler", (0, -.02, .21), .68)

    # The opaque styles bury a tiny mesh inside their door for the unused glazing slot.
    blank = box("Hidden glazing slot", 0, .183, .22, .0002, .0002, .0002, .00001, "Rubber")
    export([blank], "Mini_Fridge_No_Glass", MINI_HINGE)
    bpy.data.objects.remove(blank, do_unlink=True)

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

    tray_styles = (
        ("Pressed Stainless Serving Pan", "Pressed_Stainless_Serving_Pan", stainless_serving_pan),
        ("Shallow Ceramic Platter", "Shallow_Ceramic_Platter", ceramic_serving_platter),
        ("Molded Cafeteria Tray", "Molded_Cafeteria_Tray", molded_cafeteria_tray),
    )
    for name, asset, model in tray_styles:
        scene = bpy.data.scenes.new(name)
        bpy.context.window.scene = scene
        model()
        export(list(scene.objects), asset)
        render_icon(scene, asset, (0, 0, .015), 1.47, angle=(1.1, -2.3, 3.4))

    table_styles = (
        ("Open-Leg Stainless Serving Station", "Open_Leg_Stainless_Serving_Station", open_leg_serving_station, PALETTE),
        ("Laminate Buffet Table", "Laminate_Buffet_Table", laminate_buffet_table, PALETTE),
        ("Wood-Front Cafeteria Counter", "Wood_Front_Cafeteria_Counter", wood_front_cafeteria_counter, COUNTER_PALETTE),
    )
    for name, asset, model, palette in table_styles:
        scene = bpy.data.scenes.new(name)
        bpy.context.window.scene = scene
        model()
        export(list(scene.objects), asset, swatches=palette)
        render_icon(scene, asset, (0, 0, .35), 2.46, angle=(1.4, -3.4, 2.2))

    coffee_styles = (
        ("Enamel Kettle with Coffee Tin", "Enamel_Kettle_Coffee_Tin", enamel_kettle_and_tin),
        ("Compact Electric Jug with Packet Caddy", "Compact_Electric_Jug_Packet_Caddy", compact_jug_and_caddy),
    )
    for name, asset, model in coffee_styles:
        scene = bpy.data.scenes.new(name)
        bpy.context.window.scene = scene
        model()
        export(list(scene.objects), asset)
        render_icon(scene, asset, (-.035, .018, .155), .92, angle=(-1.7, -3.4, 2.0))

    diner = bpy.data.scenes.new("Diner Glass-Carafe Brewer")
    bpy.context.window.scene = diner
    diner_carafe_brewer()
    export(list(diner.objects), "Diner_Glass_Carafe_Brewer")
    carafe = diner_carafe_glazing()
    export([carafe], "Diner_Carafe_Glazing", swatches=("Cooler glazing",))
    render_icon(diner, "Diner_Glass_Carafe_Brewer", (0, 0, .205), .68, angle=(1.35, -3.4, 1.75))

    office = bpy.data.scenes.new("Thermal-Carafe Office Brewer")
    bpy.context.window.scene = office
    thermal_carafe_brewer()
    export(list(office.objects), "Thermal_Carafe_Office_Brewer")
    render_icon(office, "Thermal_Carafe_Office_Brewer", (0, 0, .205), .68, angle=(1.35, -3.4, 1.75))

    # The opaque carafe hides a tiny mesh in the unused glass slot.
    blank = box("Hidden carafe glass slot", .052, .022, .13, .0002, .0002, .0002, .00001, "Rubber")
    export([blank], "Coffee_No_Glass")
    bpy.data.objects.remove(blank, do_unlink=True)

    espresso_styles = (
        ("Chrome Lever Espresso Machine", "Chrome_Lever_Espresso_Machine", chrome_lever_espresso_machine),
        ("Compact Push-Button Automatic", "Compact_Push_Button_Automatic", compact_automatic_espresso_machine),
    )
    for name, asset, model in espresso_styles:
        scene = bpy.data.scenes.new(name)
        bpy.context.window.scene = scene
        model()
        export(list(scene.objects), asset)
        render_icon(scene, asset, (0, -.06, .205), .695, angle=(1.5, -3.4, 2.15))

    cooker_styles = (
        ("Countertop Microwave", "Countertop_Microwave", countertop_microwave),
        ("Basket Air Fryer", "Basket_Air_Fryer", basket_air_fryer),
        ("Compact Toaster Oven", "Compact_Toaster_Oven", compact_toaster_oven),
    )
    for name, asset, model in cooker_styles:
        scene = bpy.data.scenes.new(name)
        bpy.context.window.scene = scene
        body, moving_part = model()
        export(body, asset + "_Body", swatches=COOKER_PALETTE)
        export(moving_part, asset + "_Motion", swatches=COOKER_PALETTE)
        render_icon(scene, asset, (0, -.012, .18), .58, angle=(1.6, -3.4, 1.95))

    for name, asset, model, target, size in (
        ("Maple Knife Block", "Maple_Knife_Block", maple_knife_block, (0, 0, .133), .331),
        ("Chrome Dish Rack", "Chrome_Dish_Rack", chrome_dish_rack, (0, 0, .090), .430),
        ("Timber Dowel Towel Holder", "Timber_Dowel_Towel_Holder", timber_dowel_towel_holder, (0, 0, .147), .345),
        ("Brushed Steel Towel Holder", "Brushed_Steel_Towel_Holder", brushed_steel_towel_holder, (0, 0, .139), .328),
    ):
        scene = bpy.data.scenes.new(name)
        bpy.context.window.scene = scene
        model()
        export(list(scene.objects), asset, swatches=CLUTTER_PALETTE)
        render_icon(scene, asset, target, size, angle=(2.3, -3.4, 2.2))
    for name, asset, model, target, size in (
        ("Shaker Base Cabinet", "Shaker_Base_Cabinet", shaker_base_cabinet, (0, 0, .374), 1.25),
        ("Oak Double-Door Overhead", "Oak_Double_Door_Overhead", oak_overhead_cabinet, (0, -.218, 0), 1.13),
    ):
        scene = bpy.data.scenes.new(name)
        bpy.context.window.scene = scene
        export_cabinet(scene, asset, model())
        render_icon(scene, asset, target, size, angle=(1.7, -3.8, 1.8))

    bpy.context.window.scene = bpy.data.scenes[fridge_styles[0][0]]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Kitchen Model Drafts.blend"))


if __name__ == "__main__":
    build()
