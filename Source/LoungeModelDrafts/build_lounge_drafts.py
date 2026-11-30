"""Build the lounge furniture meshes, paint maps, and catalog icons in Blender 4.2."""

import math
import struct
import zlib
from pathlib import Path

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
PACKAGE = SOURCE.parent / "Furniture" / "Enterprise Edition Lounges"
PALETTE = {
    "Tufted fabric": ("93556B", 255, 28),
    "Woven upholstery": ("818A6C", 255, 23),
    "Covered buttons": ("643948", 0, 25),
    "Walnut": ("754831", 0, 55),
    "Walnut trim": ("8D5838", 0, 55),
}
WOVEN_PALETTE = {
    "Basketweave": ("617C8C", 255, 25),
    "Fabric welt": ("526977", 255, 28),
    "Graphite plinth": ("383C40", 0, 42),
}
LEATHER_PALETTE = {
    "Club leather": ("803D38", 255, 92),
    "Channel leather": ("434749", 255, 77),
    "Leather buttons": ("542723", 179, 96),
    "Piping": ("393132", 203, 97),
    "Dark wood feet": ("4A3026", 0, 62),
    "Polished chrome": ("CDDCE2", 0, 188),
    "Saddle leather": ("A16643", 255, 73),
    "Saddle thread": ("E1C699", 0, 30),
}
MODERN_PALETTE = {
    "Modular upholstery": ("557A78", 255, 28),
    "Modular kick fabric": ("426664", 211, 23),
    "Shell upholstery": ("AE735F", 255, 30),
    "Shell lower band": ("995E4E", 229, 28),
    "Graphite base": ("353D43", 0, 48),
    "Ochre upholstery": ("B48B52", 255, 34),
    "Brushed steel": ("778287", 0, 124),
}
WAITING_PALETTE = {
    "Waiting seat upholstery": ("676B8C", 255, 32),
    "Waiting chair beam": ("39424A", 0, 72),
    "Waiting chair arms": ("27313C", 0, 33),
    "Perforated steel": ("B6C4C9", 255, 116),
    "Beam glides": ("252A2C", 0, 21),
    "Molded plastic seat": ("B76C45", 255, 82),
}
PADDED_PALETTE = {
    "Oak chair upholstery": ("506A57", 255, 30),
    "Chrome chair upholstery": ("884E49", 255, 72),
    "Natural oak frame": ("AC7948", 0, 57),
    "Oak arm caps": ("C1945E", 0, 62),
    "Polished chrome": LEATHER_PALETTE["Polished chrome"],
    "Chair glides": ("303538", 0, 26),
    "Bucket upholstery": ("536B83", 255, 29),
    "Bucket cushion band": ("455C71", 222, 27),
    "Bucket chair base": ("414B53", 0, 54),
}
TV_PALETTE = {
    "Wall monitor housing": ("96958A", 255, 45),
    "Brushed silver fascia": ("BEC4C8", 255, 103),
    "TV rear cover": ("444946", 0, 37),
    "TV glass border": ("14181C", 0, 105),
    "TV speaker grille": ("4A5054", 0, 31),
    "TV ventilation slot": ("252B2F", 0, 28),
    "TV controls": ("707773", 0, 66),
    "Thin charcoal frame": ("46494E", 255, 66),
}
TV_PANEL_ASPECT = 1.45 / .76
CRT_PALETTE = {
    "CRT walnut": ("835A3D", 255, 66),
    "CRT dark veneer": ("68462F", 205, 58),
    "CRT light veneer": ("9B7450", 0, 64),
    "CRT rear shell": ("3E3732", 0, 34),
    "CRT bezel": ("292628", 0, 72),
    "CRT glass": ("22272B", 0, 112),
    "CRT speaker cloth": ("55493B", 0, 18),
    "CRT speaker shadow": ("352D27", 0, 19),
    "CRT bronze trim": ("AD9670", 0, 103),
    "CRT dial": ("444241", 0, 58),
    "CRT dial index": ("D9CEAB", 0, 42),
    "Portable CRT charcoal": ("434B50", 255, 54),
    "CRT cart steel": ("343C3F", 255, 76),
    "CRT plastic trim": ("566167", 0, 53),
    "CRT rubber": ("272B2D", 0, 30),
    "CRT status lens": ("85B9A2", 0, 107),
}
TABLE_PALETTE = {
    "Café laminate": ("427871", 255, 99),
    "Café edge": ("DEC495", 0, 65),
    "Cast iron": ("333B40", 0, 49),
    "Butcher-block maple": ("BC8753", 255, 65),
    "Maple light stave": ("CE9D65", 243, 67),
    "Maple dark stave": ("AE7849", 220, 59),
    "Butcher-block frame": ("623F2B", 0, 49),
    "Table feet": ("292C2E", 0, 22),
    "Rounded laminate": ("80A9AD", 255, 88),
    "Polished chrome": LEATHER_PALETTE["Polished chrome"],
    "Chrome edge groove": ("65747C", 0, 115),
}
LAMP_PALETTE = {
    "Tripod timber": ("A57752", 255, 52),
    "Timber trim": ("775035", 215, 47),
    "Linen shade": ("E3CCA0", 255, 30),
    "Linen fold": ("CDBA92", 213, 27),
    "Shade binding": ("D6B98C", 0, 39),
    "Brushed brass stem": ("B99A57", 255, 139),
    "Brass foot trim": ("94733D", 210, 117),
    "Opal globe": ("EEE9DE", 0, 52),
    "Lamp glides": ("373432", 0, 29),
    "Painted lamp steel": ("975444", 255, 102),
    "Steel joint": ("6C4137", 194, 93),
    "Cone enamel lining": ("DDD5C7", 0, 61),
    "Cone diffuser": ("F0DEC1", 255, 43),
}
BOOKSHELF_PALETTE = {
    "Oak frame": ("AD8051", 255, 59),
    "Oak shelf boards": ("BD915F", 255, 49),
    "Oak joinery": ("87633D", 194, 46),
    "Steel shelving frame": ("4D6469", 255, 93),
    "Steel shelf boards": ("A0A99F", 255, 108),
    "Dark hardware": ("303A3C", 0, 65),
    "Book paper": ("D7C9AE", 0, 24),
    "Brick cloth": ("9E5948", 0, 33),
    "Forest cloth": ("526755", 0, 30),
    "Slate binding": ("53667B", 0, 39),
    "Ochre binding": ("B69050", 0, 37),
    "Umber binding": ("71554C", 0, 34),
    "Walnut case frame": ("76482F", 255, 68),
    "Walnut shelves and panels": ("946441", 255, 58),
    "Walnut moulding": ("533220", 183, 61),
    "Cabinet brass": ("B8995E", 0, 132),
}
WATER_COOLER_PALETTE = {
    "Cooler cabinet": ("DDD9CC", 255, 68),
    "Cooler accent": ("4E6370", 0, 74),
    "Recessed cooler trim": ("323D43", 0, 47),
    "Water jug plastic": ("659EBF", 0, 95),
    "Water jug ribs": ("88BBD6", 0, 115),
    "Cup stack": ("EFE9DE", 0, 30),
    "Cold water control": ("3B7DA7", 0, 60),
    "Brushed tower steel": ("A9B6BD", 255, 133),
    "Light tower steel": ("C4CED0", 0, 151),
    "Metal spout": ("8B9DA5", 0, 142),
    "Compact enamel": ("8EAA9B", 255, 122),
    "Ivory cooler insert": ("EFE7CF", 0, 87),
    "Cooler chrome": ("CEDCDF", 0, 171),
}
VENDING_PALETTE = {
    "Blue snack cabinet": ("4D6579", 255, 91),
    "Retro cabinet enamel": ("A85442", 255, 112),
    "Blue cabinet trim": ("2B3B49", 255, 79),
    "Cream vending fascia": ("E4CDA2", 255, 102),
    "Vending bay dark": ("282E35", 0, 32),
    "Satin vending steel": ("9DAEAF", 0, 119),
    "Vending flap": ("444C50", 0, 48),
    "Display glass highlight": ("819EAF", 0, 123),
    "Copper snack wrap": ("BC6743", 0, 89),
    "Aqua snack wrap": ("478A85", 0, 83),
    "Berry snack wrap": ("A65769", 0, 82),
    "Ochre snack wrap": ("C4A653", 0, 80),
    "Blue snack wrap": ("557CA2", 0, 86),
    "Vending label cream": ("DCCAA9", 0, 39),
    "Vending readout": ("75BBC1", 0, 98),
    "Office vending cabinet": ("3F4A53", 255, 79),
}
MATERIALS = {}


def create_materials():
    def linear(value):
        scale = value / 255
        return scale / 12.92 if scale <= .04045 else ((scale + .055) / 1.055) ** 2.4

    palettes = (PALETTE | WOVEN_PALETTE | LEATHER_PALETTE | MODERN_PALETTE |
                WAITING_PALETTE | PADDED_PALETTE | TV_PALETTE | TABLE_PALETTE | LAMP_PALETTE | BOOKSHELF_PALETTE |
                WATER_COOLER_PALETTE | VENDING_PALETTE | CRT_PALETTE)
    for name, (rgb, _, gloss) in palettes.items():
        material = bpy.data.materials.new(name)
        material.diffuse_color = tuple(map(linear, bytes.fromhex(rgb))) + (1,)
        material.use_nodes = True
        shader = material.node_tree.nodes["Principled BSDF"]
        shader.inputs["Base Color"].default_value = material.diffuse_color
        shader.inputs["Roughness"].default_value = 1 - gloss / 255
        if name in ("Polished chrome", "Cooler chrome"):
            shader.inputs["Metallic"].default_value = .75
        if name == "Brushed steel":
            shader.inputs["Metallic"].default_value = .50
        if name == "Perforated steel":
            shader.inputs["Metallic"].default_value = .40
        if name == "Brushed silver fascia":
            shader.inputs["Metallic"].default_value = .38
        if name in ("Brushed brass stem", "Brass foot trim", "Steel shelving frame", "Steel shelf boards", "CRT bronze trim"):
            shader.inputs["Metallic"].default_value = .55
        if name in ("Brushed tower steel", "Light tower steel", "Metal spout"):
            shader.inputs["Metallic"].default_value = .48
        MATERIALS[name] = material


def soft_box(name, x, depth, height, dims, radius, finish, *, segments=1, lean=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, -depth, height))
    part = bpy.context.object
    part.name = name
    part.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    part.rotation_euler.x = math.radians(lean)
    part.data.materials.append(MATERIALS[finish])
    bevel = part.modifiers.new("Rounded edges", "BEVEL")
    bevel.width = radius
    bevel.segments = segments
    bevel.harden_normals = True
    part.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return part


def leg(name, foot, shoulder, foot_width, shoulder_width, finish):
    vertices = []
    for center, width in ((foot, foot_width), (shoulder, shoulder_width)):
        x, depth, height = center
        for side_x, side_y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            vertices.append((x + side_x * width / 2, -depth + side_y * width / 2, height))
    faces = [(3, 2, 1, 0), (4, 5, 6, 7)]
    faces.extend((i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4))
    mesh_object(name, vertices, faces, finish)


def mesh_object(name, vertices, faces, finish, *, smooth=False):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    mesh.materials.append(MATERIALS[finish])
    if smooth:
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    part = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(part)
    return part


def tufted_back():
    columns, rows = 15, 9
    tucks = {(i, 3) for i in (3, 7, 11)} | {(i, 6) for i in (5, 9)}
    vertices, faces = [], []
    for row in range(rows):
        height = .448 + .048 * row
        for col in range(columns):
            x = (col - 7) * .103
            edge = col in (0, columns - 1) or row in (0, rows - 1)
            tuck = (col, row) in tucks
            depth = -.225 - (height - .448) * .28 - (.029 if edge or tuck else 0)
            if col in (0, columns - 1) and row in (0, rows - 1):
                x *= .955
            vertices.append((x, -depth, height))
            if tuck:
                bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=4, radius=1,
                                                    location=(x, -depth - .004, height))
                button = bpy.context.object
                button.name = "Recessed fabric button"
                button.scale = (.017, .012, .017)
                button.data.materials.append(MATERIALS["Covered buttons"])
                button.data.polygons.foreach_set("use_smooth", [True] * len(button.data.polygons))
    for row in range(rows - 1):
        for col in range(columns - 1):
            index = row * columns + col
            faces.append((index, index + 1, index + columns + 1, index + columns))
    close_back_panel(vertices, faces, columns, rows)
    mesh_object("Button-tufted back upholstery", vertices, faces, "Tufted fabric", smooth=True)


def close_back_panel(vertices, faces, columns, rows):
    rim = list(range(columns))
    rim.extend(row * columns + columns - 1 for row in range(1, rows))
    rim.extend((rows - 1) * columns + col for col in range(columns - 2, -1, -1))
    rim.extend(row * columns for row in range(rows - 2, 0, -1))
    rear = len(vertices)
    for i in rim:
        x, _, height = vertices[i]
        vertices.append((x * .98, .409, height))
    for i, front in enumerate(rim):
        next_i = (i + 1) % len(rim)
        faces.append((rim[next_i], front, rear + i, rear + next_i))
    faces.append(tuple(rear + i for i in reversed(range(len(rim)))))


def rolled_arm(x, finish="Tufted fabric", rise=0):
    profile = (
        (-.075, .345), (.071, .345), (.102, .375), (.109, .489), (.135, .536),
        (.136, .587), (.110, .635), (.062, .667), (0, .678), (-.062, .667),
        (-.110, .635), (-.136, .587), (-.135, .536), (-.109, .489),
        (-.102, .375),
    )
    vertices = []
    for depth, scale in ((.346, .76), (.331, .95), (.297, 1), (-.351, 1), (-.391, .82)):
        vertices.extend((x + offset * scale, -depth, .522 + (height - .522) * scale + rise)
                        for offset, height in profile)
    size = len(profile)
    faces = [tuple(range(size))]
    for ring in range(4):
        start = ring * size
        for i in range(size):
            a, b = start + i, start + (i + 1) % size
            faces.append((b, a, a + size, b + size))
    faces.append(tuple(reversed(range(4 * size, 5 * size))))
    mesh_object("Rolled upholstery arm", vertices, faces, finish, smooth=True)


def tufted_sofa():
    fabric = "Tufted fabric"
    soft_box("Upholstered apron", 0, -.027, .265, (1.78, .725, .255), .043, fabric)
    for side in (-1, 1):
        for depth in (-.283, .258):
            leg("Low walnut foot", (side * .705, depth, 0), (side * .705, depth, .157), .074, .092, "Walnut")
        soft_box("Seat cushion", side * .389, .025, .447, (.768, .642, .095), .033, fabric, segments=2)
        rolled_arm(side * .812)
    tufted_back()


def wood_frame_sofa():
    wool = "Woven upholstery"
    wood = "Walnut"
    soft_box("Solid walnut front rail", 0, .264, .343, (1.67, .09, .113), .012, wood)
    soft_box("Back rail", 0, -.293, .357, (1.67, .105, .127), .012, wood)
    soft_box("Upholstered seat deck", 0, -.013, .381, (1.589, .602, .071), .017, wool)
    soft_box("Walnut back cap", 0, -.365, .784, (1.63, .088, .072), .015, "Walnut trim", lean=13)
    for side in (-1, 1):
        leg("Splayed front leg", (side * .876, .32, 0), (side * .801, .233, .401), .041, .09, wood)
        leg("Splayed rear leg", (side * .876, -.388, 0), (side * .801, -.242, .404), .041, .088, wood)
        soft_box("Side stretcher", side * .802, -.008, .352, (.07, .59, .105), .011, wood)
        leg("Front arm support", (side * .806, .246, .373), (side * .816, .222, .643), .069, .061, wood)
        leg("Raked rear upright", (side * .804, -.238, .367), (side * .813, -.361, .791), .066, .063, wood)
        soft_box("Shaped walnut armrest", side * .816, -.059, .644, (.125, .611, .063), .024, "Walnut trim")
        soft_box("Seat cushion", side * .383, .011, .446, (.749, .601, .097), .029, wool, segments=2)
        soft_box("Raked back cushion", side * .382, -.269, .64, (.747, .122, .32), .037, wool, segments=2, lean=14)


def square_arm_sofa():
    fabric = "Basketweave"
    soft_box("Recessed graphite plinth", 0, -.036, .065, (1.60, .592, .13), .016, "Graphite plinth")
    soft_box("Woven sofa base", 0, -.018, .255, (1.88, .742, .318), .025, fabric)
    soft_box("Continuous bench cushion", 0, .032, .446, (1.409, .634, .097), .027, fabric, segments=2)
    soft_box("Seat cushion welt", 0, .344, .446, (1.360, .022, .010), .004, "Fabric welt")
    soft_box("Low upholstered back", 0, -.315, .604, (1.867, .198, .414), .034, fabric, lean=4)
    for side in (-1, 1):
        soft_box("Square upholstered arm", side * .824, -.014, .465, (.248, .731, .35), .019, fabric)
        soft_box("Loose back cushion", side * .355, -.227, .636, (.696, .151, .307),
                 .033, fabric, segments=2, lean=8)


def club_back():
    columns, rows = 17, 9
    buttons = {(i, row) for i in (2, 6, 10, 14) for row in (2, 6)} | {(i, 4) for i in (4, 8, 12)}
    vertices, faces = [], []
    for row in range(rows):
        for col in range(columns):
            x = (col - 8) * .093
            height = .427 + row * (.047 - .005 * (x / .744) ** 2)
            edge = col in (0, columns - 1) or row in (0, rows - 1)
            tuck = (col, row) in buttons
            seam = row in (1, 3, 5, 7) and col % 2 == 1
            recess = .048 if tuck else .027 if seam or edge else 0
            depth = -.198 - (height - .427) * .19 - recess
            vertices.append((x, -depth, height))
            if tuck:
                bpy.ops.mesh.primitive_uv_sphere_add(segments=6, ring_count=3, radius=1,
                                                    location=(x, -depth - .006, height))
                button = bpy.context.object
                button.name = "Deep-set leather button"
                button.scale = (.017, .011, .017)
                button.data.materials.append(MATERIALS["Leather buttons"])
                button.data.polygons.foreach_set("use_smooth", [True] * len(button.data.polygons))
    for row in range(rows - 1):
        for col in range(columns - 1):
            index = row * columns + col
            a, b, c, d = index, index + 1, index + columns + 1, index + columns
            if (row + col) % 2 == 0:
                faces.extend(((a, b, c), (a, c, d)))
            else:
                faces.extend(((a, b, d), (b, c, d)))
    close_back_panel(vertices, faces, columns, rows)
    mesh_object("Deep diamond-tufted leather", vertices, faces, "Club leather", smooth=True)


def deep_button_club_sofa():
    leather = "Club leather"
    soft_box("Low leather apron", 0, -.021, .236, (1.79, .74, .303), .038, leather)
    for side in (-1, 1):
        for depth in (-.274, .254):
            leg("Low tapered wood foot", (side * .712, depth, 0), (side * .712, depth, .107),
                .090, .123, "Dark wood feet")
        soft_box("Loose leather seat cushion", side * .391, .04, .428, (.762, .614, .090),
                 .025, leather, segments=2)
        soft_box("Leather welting", side * .391, .338, .425, (.704, .024, .010), .004, "Piping")
        rolled_arm(side * .812, leather, rise=.047)
    club_back()


def chrome_side_loop(x):
    stations = []
    radius = .065
    front, rear, bottom, top = .294, -.365, .028, .631
    for depth, height, start in ((front - radius, top - radius, 0), (rear + radius, top - radius, 90),
                                 (rear + radius, bottom + radius, 180), (front - radius, bottom + radius, 270)):
        for angle in range(start, start + 91, 30):
            angle = math.radians(angle)
            depth_normal, height_normal = math.cos(angle), math.sin(angle)
            stations.append((depth + radius * depth_normal, height + radius * height_normal,
                             depth_normal, height_normal))
    sides = 8
    vertices, faces = [], []
    tube = .024
    for depth, height, depth_normal, height_normal in stations:
        for i in range(sides):
            angle = math.tau * i / sides
            offset = tube * math.sin(angle)
            vertices.append((x + tube * math.cos(angle), -depth - depth_normal * offset,
                             height + height_normal * offset))
    for ring in range(len(stations)):
        next_ring = (ring + 1) % len(stations)
        for i in range(sides):
            j = (i + 1) % sides
            faces.append((ring * sides + j, ring * sides + i, next_ring * sides + i, next_ring * sides + j))
    mesh_object("Continuous polished chrome side frame", vertices, faces, "Polished chrome", smooth=True)


def channel_back():
    vertices, faces = [], []
    ribs = 10
    columns = ribs * 4 + 1
    profile = (0, .020, .029, .020)
    for height, depth, taper in ((.44, -.253, .1), (.485, -.224, 1), (.728, -.273, 1), (.788, -.318, .15)):
        for col in range(columns):
            x = 1.52 * (col / (columns - 1) - .5)
            vertices.append((x, -depth - taper * profile[col % 4], height))
    for row in range(3):
        for col in range(columns - 1):
            index = row * columns + col
            faces.append((index, index + 1, index + columns + 1, index + columns))
    close_back_panel(vertices, faces, columns, 4)
    mesh_object("Ten leather channels", vertices, faces, "Channel leather", smooth=True)


def chrome_ribbed_sofa():
    leather = "Channel leather"
    soft_box("Chrome front seat rail", 0, .243, .346, (1.65, .045, .047), .010, "Polished chrome")
    soft_box("Suspended seat deck", 0, -.02, .378, (1.64, .636, .068), .017, leather)
    soft_box("Full-width leather seat cushion", 0, .037, .431, (1.57, .629, .086), .026, leather, segments=2)
    for side in (-1, 1):
        chrome_side_loop(side * .838)
        soft_box("Leather arm pad", side * .838, -.039, .649, (.116, .446, .045), .015, leather)
    channel_back()


def stitch_row(name, start, end, width, count):
    start, end, width = Vector(start), Vector(end), Vector(width)
    pitch = (end - start) / count
    half_stitch = pitch * .31
    vertices, faces = [], []
    for i in range(count):
        center = start + (i + .5) * pitch
        index = len(vertices)
        vertices.extend((center - half_stitch - width, center + half_stitch - width,
                         center + half_stitch + width, center - half_stitch + width))
        faces.append((index, index + 1, index + 2, index + 3))
    mesh_object(name, vertices, faces, "Saddle thread")


def saddle_stitched_sofa():
    leather = "Saddle leather"
    frame = "Dark wood feet"
    soft_box("Walnut base rail", 0, -.027, .227, (1.800, .715, .069), .012, frame)
    soft_box("Smooth leather apron", 0, -.018, .328, (1.870, .725, .152), .023, leather)
    soft_box("Upholstered rear frame", 0, -.333, .607, (1.833, .160, .411), .026, leather)
    for side in (-1, 1):
        for depth in (-.269, .244):
            leg("Splayed dark wood foot", (side * .832, depth * 1.16, 0),
                (side * .757, depth, .244), .060, .103, frame)
        arm = side * .818
        soft_box("Flat padded arm", arm, -.023, .497, (.238, .726, .363), .030, leather, segments=2)
        stitch_row("Arm cap saddle stitching", (side * .767, -.294, .6795),
                   (side * .767, .335, .6795), (-.0029, 0, 0), 13)
        x = side * .351
        soft_box("Loose back cushion", x, -.233, .632, (.688, .177, .365),
                 .042, leather, segments=2, lean=-9)
        soft_box("Smooth seat cushion", x, .042, .428, (.688, .626, .091), .022, leather, segments=2)
        stitch_row("Seat edge saddle stitching", (x - .304, -.356, .426),
                   (x + .304, -.356, .426), (0, 0, .0032), 15)


def low_modular_sofa():
    fabric = "Modular upholstery"
    for side in (-1, 1):
        x = side * .463
        soft_box("Inset modular base", x, -.015, .076, (.747, .611, .152), .018, "Graphite base")
        soft_box("Upholstered module", x, -.023, .256, (.926, .741, .278), .041,
                 "Modular kick fabric", segments=2)
        soft_box("Wide seat cushion", side * .405, .043, .429, (.786, .617, .090),
                 .024, fabric, segments=2)
        soft_box("Low lounge back", x, -.276, .558, (.918, .235, .311),
                 .042, fabric, segments=2, lean=-7)
        soft_box("Low end bolster", side * .821, -.007, .485, (.209, .647, .165),
                 .040, fabric, segments=2)


def contoured_pad(name, bottom, top, x_scale, depth_scale, depth_offset, finish):
    right = (
        (0, .362), (.49, .351), (.735, .315), (.861, .234), (.909, .128),
        (.896, -.045), (.833, -.201), (.696, -.31), (.475, -.365), (.238, -.391), (0, -.4),
    )
    outline = right + tuple((-x, depth) for x, depth in reversed(right[1:-1]))
    inset = min(.022, (top - bottom) * .25)
    sections = ((.92, bottom), (1, bottom + inset), (1, top - inset), (.94, top))
    vertices = [(x * scale * x_scale, -(depth * scale * depth_scale + depth_offset), height)
                for scale, height in sections for x, depth in outline]
    size = len(outline)
    faces = [tuple(reversed(range(size)))]
    for ring in range(len(sections) - 1):
        for i in range(size):
            start = ring * size
            a, b = start + i, start + (i + 1) % size
            faces.append((a, b, b + size, a + size))
    faces.append(tuple(range((len(sections) - 1) * size, len(sections) * size)))
    mesh_object(name, vertices, faces, finish, smooth=True)


def upholstered_shell_back():
    left = (
        (-.814, .201, .588), (-.854, .117, .650), (-.859, -.010, .710),
        (-.826, -.144, .761), (-.736, -.245, .805), (-.601, -.309, .834),
        (-.393, -.344, .849), (-.182, -.357, .854), (0, -.358, .854),
    )
    def profile(height):
        return (
            (.027, .343), (.066, height - .064), (.046, height - .017), (.004, height),
            (-.048, height - .016), (-.081, height - .065), (-.077, .427), (-.025, .347),
        )
    swept_upholstery("Swept upholstered shell", left, profile, "Shell upholstery")


def swept_upholstery(name, left, profile, finish):
    path = left + tuple((-x, depth, height) for x, depth, height in reversed(left[:-1]))
    vertices, faces = [], []
    for index, (x, depth, height) in enumerate(path):
        before = Vector(path[max(index - 1, 0)][:2])
        after = Vector(path[min(index + 1, len(path) - 1)][:2])
        direction = (after - before).normalized()
        outward = Vector((direction.y, -direction.x))
        section = profile(height)
        for offset, y in section:
            vertices.append((x + outward.x * offset, -(depth + outward.y * offset), y))
    size = len(section)
    faces.append(tuple(reversed(range(size))))
    for ring in range(len(path) - 1):
        for i in range(size):
            start = ring * size
            a, b = start + i, start + (i + 1) % size
            faces.append((a, b, b + size, a + size))
    faces.append(tuple(range((len(path) - 1) * size, len(path) * size)))
    mesh_object(name, vertices, faces, finish, smooth=True)


def curved_shell_sofa():
    contoured_pad("Recessed rounded plinth", 0, .205, .805, .725, -.009, "Graphite base")
    contoured_pad("Rounded shell lower band", .187, .407, 1.020, 1.025, 0, "Shell lower band")
    upholstered_shell_back()
    contoured_pad("Continuous crescent seat", .378, .474, .890, .879, .034, "Shell upholstery")


def steel_sled(x):
    outer = ((.315, .009), (-.333, .009), (-.270, .378), (.248, .378))
    inner = ((.275, .045), (-.291, .045), (-.239, .343), (.222, .343))
    vertices = [(x + side * .020, -depth, height)
                for side in (-1, 1) for depth, height in outer + inner]
    faces = []
    for i in range(4):
        j = (i + 1) % 4
        faces.extend(((j, i, i + 4, j + 4), (i + 8, j + 8, j + 12, i + 12),
                      (i, j, j + 8, i + 8), (j + 4, i + 4, i + 12, j + 12)))
    mesh_object("Open steel sled frame", vertices, faces, "Brushed steel")


def slim_steel_base_sofa():
    fabric = "Ochre upholstery"
    steel = "Brushed steel"
    soft_box("Front steel cross rail", 0, .243, .358, (1.561, .038, .039), .006, steel)
    soft_box("Rear steel cross rail", 0, -.241, .358, (1.561, .038, .039), .006, steel)
    soft_box("Slim upholstered seat frame", 0, -.021, .393, (1.840, .677, .074), .018, fabric)
    soft_box("Shallow bench cushion", 0, .024, .445, (1.583, .647, .058), .023, fabric, segments=2)
    soft_box("Tapered backrest", 0, -.262, .604, (1.796, .089, .356), .025, fabric, lean=-12)
    for side in (-1, 1):
        steel_sled(side * .756)
        for depth in (-.287, .269):
            soft_box("Sled glide", side * .756, depth, .008, (.047, .083, .016), .003, "Graphite base")
        soft_box("Thin upholstered back pad", side * .393, -.206, .610, (.770, .088, .313),
                 .028, fabric, segments=2, lean=-12)
        soft_box("Slim padded arm", side * .859, -.014, .520, (.135, .641, .208),
                 .032, fabric, segments=2)


def waiting_beam():
    beam = "Waiting chair beam"
    soft_box("Common twin-seat beam", 0, -.096, .329, (1.458, .098, .068), .009, beam)
    for side in (-1, 1):
        x = side * .493
        soft_box("Low beam foot", x, -.060, .052, (.106, .500, .068), .017, beam)
        soft_box("Raked beam support", x, -.113, .199, (.076, .089, .275), .012, beam, lean=-10)
        for depth in (-.235, .124):
            soft_box("Floor glide", x, depth, .012, (.087, .079, .024), .005, "Beam glides")


def linked_upholstered_seats():
    fabric = "Waiting seat upholstery"
    frame = "Waiting chair beam"
    waiting_beam()
    for side in (-1, 1):
        x = side * .375
        soft_box("Back support post", x, -.232, .494, (.085, .060, .319), .012, frame, lean=-11)
        soft_box("Individual seat cushion", x, -.030, .400, (.581, .478, .091),
                 .030, fabric, segments=2)
        soft_box("Tailored back cushion", x, -.248, .648, (.550, .104, .327),
                 .038, fabric, segments=2, lean=-13)
    for x in (-.706, 0, .706):
        soft_box("Upright arm support", x, -.146, .462, (.052, .058, .236), .010, frame, lean=-10)
        soft_box("Rounded arm cap", x, -.070, .578, (.076, .324, .041),
                 .015, "Waiting chair arms", segments=2)


def perforated_panel(x):
    columns, rows = 4, 2
    width, height = .546, .317
    directions = ((1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1))
    vertices, faces, normals, grid = [], [], [], {}
    front_normal = Vector((0, -1, .267)).normalized()

    def append_vertex(a, z, layer):
        index = len(vertices)
        vertices.append((a, .214 + (z - .473) * .267 + layer * .018, z))
        normals.append(-front_normal if layer else front_normal)
        return index

    for col in range(columns):
        for row in range(rows):
            xy = [(2 * col + 1 + u, 2 * row + 1 + v) for u, v in directions]
            surround, holes = [], []
            for layer in range(2):
                edge = []
                for i, j in xy:
                    key = layer, i, j
                    if key not in grid:
                        grid[key] = append_vertex(x + width * (i / (2 * columns) - .5),
                                                  .473 + height * j / (2 * rows), layer)
                    edge.append(grid[key])
                surround.append(edge)
                ring = []
                for i in range(8):
                    angle = math.tau * i / 8
                    a = x + width * ((col + .5) / columns - .5) + .032 * math.cos(angle)
                    z = .473 + height * (row + .5) / rows + .032 * math.sin(angle)
                    ring.append(append_vertex(a, z, layer))
                holes.append(ring)
            for i in range(8):
                j = (i + 1) % 8
                front, rear = surround
                front_hole, rear_hole = holes
                faces.extend(((front[i], front[j], front_hole[j], front_hole[i]),
                              (rear[j], rear[i], rear_hole[i], rear_hole[j]),
                              (front_hole[i], front_hole[j], rear_hole[j], rear_hole[i])))
                a, b = xy[i], xy[j]
                if (a[0] == b[0] and a[0] in (0, 2 * columns)) or (a[1] == b[1] and a[1] in (0, 2 * rows)):
                    faces.append((front[j], front[i], rear[i], rear[j]))
    panel = mesh_object("Perforated folded-steel back", vertices, faces, "Perforated steel", smooth=True)
    panel.data.normals_split_custom_set_from_vertices(normals)


def perforated_steel_beam_seats():
    waiting_beam()
    for side in (-1, 1):
        x = side * .375
        soft_box("Stiffened metal seat pan", x, -.038, .405, (.583, .498, .073),
                 .025, "Perforated steel")
        soft_box("Under-seat back bracket", x, -.260, .429, (.240, .079, .230),
                 .011, "Waiting chair beam", lean=-12)
        perforated_panel(x)


def molded_seat_shell(x):
    # Stations run from the waterfall lip to the top of the curved back.
    profile = (
        (.211, .413, .497, .011, 0),
        (.199, .438, .558, .015, -.003),
        (.155, .445, .594, .022, -.004),
        (.035, .440, .611, .032, 0),
        (-.081, .432, .590, .030, .015),
        (-.176, .443, .544, .024, .027),
        (-.222, .488, .514, .010, .034),
        (-.240, .552, .542, .002, .039),
        (-.251, .626, .570, 0, .041),
        (-.269, .698, .579, 0, .037),
        (-.283, .748, .563, -.003, .030),
        (-.297, .794, .516, -.011, .021),
        (-.306, .813, .428, -.023, .013),
    )
    cross = (-1, -.85, -.57, -.32, .32, .57, .85, 1)
    columns = len(cross)
    skin_size = columns * len(profile)
    vertices, faces, edges = [], [], set()
    for layer in range(2):
        for row, (depth, height, width, rise, sweep) in enumerate(profile):
            before = profile[max(row - 1, 0)]
            after = profile[min(row + 1, len(profile) - 1)]
            direction = Vector((before[0] - after[0], after[1] - before[1])).normalized()
            thickness = .019 * layer
            for t in cross:
                curve = t * t
                vertices.append((x + width * t / 2, -depth - sweep * curve + thickness * direction.y,
                                 height + rise * curve - thickness * direction.x))
    for row in range(len(profile) - 1):
        for col in range(columns - 1):
            if row == 9 and col == 3:
                continue
            index = row * columns + col
            skin = (index, index + 1, index + columns + 1, index + columns)
            faces.append(skin)
            faces.append(tuple(index + skin_size for index in reversed(skin)))
            for a, b in zip(skin, skin[1:] + skin[:1]):
                if (b, a) in edges:
                    edges.remove((b, a))
                else:
                    edges.add((a, b))
    for a, b in sorted(edges):
        faces.append((b, a, a + skin_size, b + skin_size))
    mesh_object("Continuous molded shell with grab slot", vertices, faces, "Molded plastic seat", smooth=True)


def molded_plastic_rail_seats():
    frame = "Waiting chair beam"
    soft_box("Long shared steel rail", 0, -.083, .342, (1.466, .105, .082), .013, frame)
    for side in (-1, 1):
        for depth in (-.266, .137):
            leg("Splayed rail foot", (side * .586, depth, .010),
                (side * .501, -.083, .343), .060, .081, frame)
            soft_box("Low end glide", side * .586, depth, .008, (.065, .067, .016), .004, "Beam glides")
        x = side * .375
        soft_box("Under-shell saddle", x, -.089, .391, (.292, .193, .076), .016, frame)
        molded_seat_shell(x)


def oak_frame_lounge_chair():
    oak = "Natural oak frame"
    fabric = "Oak chair upholstery"
    soft_box("Oak seat apron", 0, -.018, .327, (.399, .346, .064), .015, oak)
    soft_box("Firm upholstered seat", 0, -.012, .357, (.366, .365, .067), .025, fabric, segments=2)
    soft_box("Oak back crosspiece", 0, -.189, .670, (.392, .042, .049), .011, oak, lean=-11)
    soft_box("Loose upholstered back panel", 0, -.173, .550, (.327, .087, .235), .040,
             fabric, segments=2, lean=-11)
    for side in (-1, 1):
        x = side * .186
        leg("Tapered front oak leg", (side * .196, .158, 0), (x, .108, .343), .035, .054, oak)
        leg("Raked rear oak post", (side * .197, -.205, 0), (x, -.212, .695), .038, .047, oak)
        leg("Arm support", (x, .102, .343), (x, .090, .535), .035, .043, oak)
        soft_box("Narrow oak armrest", x, -.050, .539, (.057, .328, .051), .011, "Oak arm caps", segments=2)


def chair_tube(x, profile, radius):
    vertices, faces = [], []
    sides = 8
    for index, (depth, height) in enumerate(profile):
        before = Vector(profile[max(index - 1, 0)])
        after = Vector(profile[min(index + 1, len(profile) - 1)])
        tangent = (after - before).normalized()
        for i in range(sides):
            angle = math.tau * i / sides
            offset = radius * math.sin(angle)
            vertices.append((x + radius * math.cos(angle), -depth - tangent.y * offset,
                             height - tangent.x * offset))
    faces.append(tuple(range(sides)))
    for ring in range(len(profile) - 1):
        for i in range(sides):
            j = (i + 1) % sides
            start = ring * sides
            faces.append((start + j, start + i, start + i + sides, start + j + sides))
    faces.append(tuple(reversed(range(len(vertices) - sides, len(vertices)))))
    mesh_object("Bent chrome tubing", vertices, faces, "Polished chrome", smooth=True)


def tubular_chrome_chair():
    leather = "Chrome chair upholstery"
    chrome = "Polished chrome"
    soft_box("Thin seat shell", 0, -.020, .332, (.390, .365, .039), .012, chrome)
    soft_box("Waterfall saddle pad", 0, -.014, .359, (.373, .359, .063),
             .023, leather, segments=2)
    soft_box("Slim padded back", 0, -.168, .563, (.371, .075, .235),
             .033, leather, segments=2, lean=-9)
    for side in (-1, 1):
        x = side * .184
        chair_tube(x, (
            (-.199, .021), (.126, .021), (.151, .025), (.171, .041), (.176, .066),
            (.164, .325), (.159, .347), (.145, .363), (.119, .370),
            (-.144, .370), (-.176, .383), (-.192, .415), (-.225, .684),
        ), .016)
        chair_tube(x, (
            (.102, .368), (.112, .484), (.104, .509), (.083, .523), (-.203, .523),
        ), .012)
        soft_box("Padded arm cap", x, -.029, .532, (.048, .189, .025), .009, leather)
        for depth in (-.165, .117):
            soft_box("Runner glide", x, depth, .009, (.044, .063, .018), .004, "Chair glides")


def rounded_upholstered_bucket_chair():
    fabric = "Bucket upholstery"
    base = "Bucket chair base"
    left = (
        (-.169, .098, .513), (-.185, .063, .550), (-.187, -.010, .581),
        (-.174, -.082, .617), (-.146, -.149, .655), (-.100, -.195, .678),
        (-.052, -.211, .692), (0, -.215, .695),
    )

    def profile(height):
        return (
            (.013, .338), (.027, height - .032), (.019, height - .009), (.001, height),
            (-.020, height - .010), (-.032, height - .033), (-.032, .371), (-.014, .340),
        )

    contoured_pad("Rounded upholstered bucket pan", .304, .359, .225, .530, -.013, "Bucket cushion band")
    swept_upholstery("Continuous padded back and arms", left, profile, fabric)
    contoured_pad("Rounded loose seat pad", .351, .392, .201, .492, .009, fabric)
    for name, center, radius, depth in (
        ("Cast pedestal stem", .208, .047, .213),
        ("Round underside mounting plate", .306, .095, .028),
    ):
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=radius, depth=depth, location=(0, .025, center))
        part = bpy.context.object
        part.name = name
        part.data.materials.append(MATERIALS[base])
        part.data.polygons.foreach_set("use_smooth", [len(face.vertices) == 4 for face in part.data.polygons])
    for side in (-1, 1):
        for direction in (-1, 1):
            leg("Splayed pedestal foot", (side * .173, direction * .144 - .023, 0),
                (side * .036, direction * .034 - .023, .136), .035, .043, base)


def tv_bezel(width, height, center, opening_width, opening_height, opening_center, depth, finish):
    sections = (
        (width - .023, height - .023, center, .110, .034),
        (width, height, center, depth - .013, .047),
        (width - .011, height - .011, center, depth, .043),
        (opening_width + .018, opening_height + .018, opening_center, depth, .012),
        (opening_width, opening_height, opening_center, depth - .011, .009),
    )
    vertices, faces = [], []
    for w, h, y, z, radius in sections:
        for sx, sy, start in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
            for angle in range(start, start + 91, 30):
                angle = math.radians(angle)
                vertices.append((sx * (w / 2 - radius) + radius * math.cos(angle), -z,
                                 y + sy * (h / 2 - radius) + radius * math.sin(angle)))
    size = 16
    for ring in range(len(sections) - 1):
        for i in range(size):
            a = ring * size + i
            b = ring * size + (i + 1) % size
            faces.append((a, b, b + size, a + size))
    mesh_object("Recessed display bezel", vertices, faces, finish, smooth=True)


def broad_bezel_wall_monitor():
    center = 1.323
    width = .882
    height = width * .75
    soft_box("Slim wall mount", 0, .099, 1.30, (.78, .020, .596), .006, "TV rear cover")
    soft_box("Warm-gray rear case", 0, .113, 1.305, (1.086, .031, .798), .014, "Wall monitor housing")
    tv_bezel(1.108, .816, 1.303, width, height, center, .161, "Wall monitor housing")
    soft_box("Dark 4:3 glass surround", 0, .145, center, (.893, .006, .674), .002, "TV glass border")
    for row in range(7):
        soft_box("Recessed side vent", .493, .162, 1.232 + row * .028,
                 (.050, .003, .007), 0, "TV ventilation slot")
    for i in range(3):
        soft_box("Source selector button", .335 + i * .031, .163, .942,
                 (.018, .005, .011), .003, "TV controls")
    return width - .013, center, .151


def brushed_silver_widescreen_tv():
    center = 1.326
    width = 1.344
    height = width * 9 / 16
    soft_box("Low-profile wall mount", 0, .098, 1.30, (1.092, .019, .547), .005, "TV rear cover")
    soft_box("Graphite rear cover", 0, .111, 1.306, (1.478, .027, .779), .010, "TV rear cover")
    tv_bezel(1.526, .834, 1.306, width, height, center, .160, "Brushed silver fascia")
    soft_box("Dark widescreen glass surround", 0, .145, center, (1.357, .006, .769), .002, "TV glass border")
    soft_box("Inset full-width speaker bar", 0, .160, .920, (1.386, .004, .025),
             .002, "TV speaker grille")
    for y in (.913, .921, .929):
        for x in (-.349, .349):
            soft_box("Fine speaker vent", x, .163, y, (.566, .002, .0026), 0, "TV ventilation slot")
    soft_box("Center control strip", 0, .163, .920, (.065, .003, .014), .002, "TV controls")
    return width - .013, center, .151


def thin_charcoal_panel_tv():
    center = 1.311
    width = 1.442
    height = width / TV_PANEL_ASPECT
    frame = "Thin charcoal frame"
    soft_box("Recessed wall plate", 0, .097, 1.297, (.755, .016, .486), .005, "TV rear cover")
    soft_box("Shallow rear electronics housing", 0, .111, 1.229, (1.217, .023, .518), .009, frame)
    tv_bezel(1.492, .807, 1.308, width, height, center, .136, frame)
    soft_box("Edge-to-edge dark glass surround", 0, .124, center,
             (width + .010, .004, height + .011), .001, "TV glass border")
    soft_box("Recessed lower input tab", .570, .124, .906, (.109, .014, .012), .003, "TV rear cover")
    return width - .007, center, .131


def crt_dial(name, x, depth, height, radius):
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=radius, depth=.019,
                                        location=(x, -depth, height), rotation=(math.pi / 2, 0, 0))
    dial = bpy.context.object
    dial.name = name
    dial.data.materials.append(MATERIALS["CRT dial"])
    bevel = dial.modifiers.new("Dial edge", "BEVEL")
    bevel.width = .003
    bevel.segments = 1
    dial.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    soft_box("Dial index", x, depth + .010, height + radius * .59,
             (.004, .003, radius * .42), .001, "CRT dial index")


def wood_trim_dial_tv():
    soft_box("Walnut wrap cabinet", 0, .004, .280, (.678, .405, .500), .026, "CRT walnut", segments=2)
    soft_box("Tapered rear tube housing", 0, -.185, .275, (.545, .123, .410), .031,
             "CRT rear shell", segments=2)
    soft_box("Dark face inlay", 0, .207, .281, (.626, .026, .440), .014, "CRT bezel")
    soft_box("Walnut fascia", 0, .222, .283, (.607, .018, .423), .010, "CRT dark veneer")
    soft_box("Bright picture surround", -.087, .233, .293, (.437, .010, .337), .008, "CRT bronze trim")
    soft_box("Deep picture gasket", -.087, .238, .293, (.422, .008, .320), .009, "CRT bezel")
    soft_box("Recessed switch panel", .214, .234, .291, (.137, .009, .363), .007, "CRT bezel")
    crt_dial("Channel dial", .214, .249, .397, .030)
    crt_dial("Volume dial", .214, .248, .321, .022)
    soft_box("Vertical speaker cloth", .214, .241, .208, (.101, .011, .126), .006, "CRT speaker cloth")
    for x in (-.035, -.021, -.007, .007, .021, .035):
        soft_box("Speaker grille groove", .214 + x, .247, .208, (.004, .002, .102), .001, "CRT speaker shadow")
    soft_box("Walnut lower rail", 0, .231, .084, (.593, .007, .007), .001, "CRT light veneer")
    for x in (-.242, .242):
        for depth in (-.131, .139):
            soft_box("Rubber foot", x, depth, .024, (.069, .056, .048), .007, "CRT rear shell")
    return -.087, .293, .405, .263, .012


def walnut_console_tv():
    soft_box("Console walnut cabinet", 0, .009, .364, (.994, .432, .528), .018, "CRT walnut")
    soft_box("Dark console back", 0, -.210, .355, (.868, .058, .450), .014, "CRT rear shell")
    soft_box("Inset walnut front", 0, .224, .371, (.940, .025, .465), .012, "CRT dark veneer")
    soft_box("Bronze picture surround", 0, .240, .389, (.583, .013, .442), .010, "CRT bronze trim")
    soft_box("Console picture gasket", 0, .247, .388, (.563, .010, .418), .010, "CRT bezel")
    for x in (-.378, .378):
        soft_box("Cloth speaker panel", x, .244, .361, (.142, .016, .342), .008, "CRT speaker cloth")
        soft_box("Recessed cloth strip", x, .253, .361, (.108, .004, .281), .005, "CRT speaker shadow")
        for gap in (-.035, 0, .035):
            soft_box("Cloth weave stripe", x + gap, .256, .361, (.010, .003, .265), .001, "CRT speaker cloth")
    soft_box("Control plate", 0, .248, .145, (.260, .013, .037), .006, "CRT bezel")
    for x in (-.078, -.039, 0, .039, .078):
        soft_box("Console selector", x, .256, .145, (.018, .009, .012), .003, "CRT bronze trim")
    soft_box("Walnut lower edge", 0, .237, .111, (.920, .009, .009), .002, "CRT light veneer")
    for x in (-.392, .392):
        for depth in (-.151, .153):
            leg("Short walnut foot", (x, depth, 0), (x * .97, depth, .111), .069, .094, "CRT dark veneer")
    return 0, .388, .543, .272, .013


def charcoal_portable_crt():
    soft_box("Charcoal molded cabinet", 0, .004, .221, (.530, .379, .390), .024,
             "Portable CRT charcoal", segments=2)
    soft_box("Inset picture tube rear", 0, -.181, .221, (.465, .104, .312), .024, "CRT rubber")
    soft_box("Front fascia", 0, .194, .218, (.501, .040, .371), .016, "CRT plastic trim")
    soft_box("Recessed black glass surround", 0, .217, .244, (.436, .015, .318), .010, "CRT bezel")
    for x in (-.081, .081):
        soft_box("Carry-handle upright", x, -.020, .436, (.034, .040, .052), .008, "Portable CRT charcoal")
    soft_box("Rounded carry grip", 0, -.020, .463, (.188, .040, .028), .009, "CRT rubber")
    soft_box("Recessed button tray", .119, .222, .068, (.186, .018, .031), .006, "CRT bezel")
    for x in (.056, .100, .144, .188):
        soft_box("Small recessed button", x, .233, .068, (.024, .005, .013), .002, "CRT plastic trim")
    soft_box("Speaker inset", -.130, .224, .068, (.153, .008, .026), .006, "CRT rubber")
    for x in (-.178, -.153, -.128, -.103, -.078):
        soft_box("Speaker slot", x, .229, .069, (.006, .002, .015), .001, "CRT speaker shadow")
    for x in (-.183, .183):
        for depth in (-.121, .126):
            soft_box("Rubber glide", x, depth, .016, (.054, .049, .032), .006, "CRT rubber")
    return 0, .244, .408, .245, .011


def crt_on_av_cart():
    for x in (-.296, .296):
        for depth in (-.151, .157):
            bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=.032, depth=.023,
                                                location=(x, -depth, .032),
                                                rotation=(0, math.pi / 2, 0))
            wheel = bpy.context.object
            wheel.name = "Cart caster"
            wheel.data.materials.append(MATERIALS["CRT rubber"])
            soft_box("Caster fork", x, depth, .065, (.049, .049, .036), .004, "CRT plastic trim")
            leg("Steel upright", (x, depth, .077), (x, depth, .317), .028, .028, "CRT cart steel")
    soft_box("Lower VCR shelf", 0, .001, .139, (.628, .366, .029), .005, "CRT cart steel")
    soft_box("TV platform", 0, .001, .319, (.669, .401, .035), .008, "CRT cart steel")
    soft_box("VCR", 0, .019, .186, (.380, .237, .062), .009, "CRT rubber")
    soft_box("Cassette slot", -.084, .141, .196, (.164, .009, .023), .004, "CRT bezel")
    soft_box("VCR clock window", .099, .141, .196, (.075, .009, .017), .003, "CRT plastic trim")
    soft_box("VCR clock indicator", .099, .147, .196, (.046, .003, .005), .001, "CRT status lens")
    soft_box("Cart set cabinet", 0, .012, .478, (.542, .359, .284), .018, "CRT cart steel")
    soft_box("Inset dark rear tube housing", 0, -.167, .477, (.454, .119, .229), .019, "CRT rubber")
    soft_box("Charcoal fascia", 0, .193, .477, (.511, .031, .265), .010, "CRT plastic trim")
    soft_box("Black picture surround", -.045, .210, .483, (.346, .020, .255), .010, "CRT bezel")
    soft_box("Recessed TV side controls", .177, .211, .479, (.091, .017, .167), .007, "CRT rubber")
    for y in (.521, .489, .457):
        soft_box("TV side button", .177, .221, y, (.028, .006, .013), .002, "CRT plastic trim")
    soft_box("TV power lens", .177, .222, .421, (.012, .004, .006), .002, "CRT status lens")
    return -.045, .483, .322, .245, .012


def crt_surface(name, glass, *, picture=False):
    center_x, center, width, depth, bulge = glass
    glass_height = width * .75
    view_width = width * .95 if picture else width
    view_height = view_width / TV_PANEL_ASPECT if picture else glass_height
    columns, rows = 9, 7
    vertices, faces, uv = [], [], []
    for row in range(rows):
        v = row / (rows - 1)
        for col in range(columns):
            u = col / (columns - 1)
            x, y = 2 * u - 1, 2 * v - 1
            dx = x * view_width / 2
            dy = y * view_height / 2
            if not picture:
                dx *= 1 - .055 * abs(y) ** 5
                dy *= 1 - .045 * abs(x) ** 5
            curve = bulge * ((2 * dx / width) ** 2 + (2 * dy / glass_height) ** 2)
            z = depth - curve + (.002 if picture else 0)
            vertices.append((center_x + dx, -z, center + dy))
            uv.append((u, v))
    for row in range(rows - 1):
        for col in range(columns - 1):
            i = row * columns + col
            faces.append((i, i + 1, i + columns + 1, i + columns))
    part = mesh_object(name, vertices, faces, "CRT glass", smooth=True)
    return part, uv


def export_crt_picture(asset, glass):
    part, uv = crt_surface("Curved native presentation panel", glass, picture=True)
    mesh = part.data
    lines = [f"o {asset}_Panel"]
    lines.extend(f"v {-v.co.x:.6f} {v.co.z:.6f} {-v.co.y:.6f}" for v in mesh.vertices)
    lines.extend(f"vn {-v.normal.x:.6f} {v.normal.z:.6f} {-v.normal.y:.6f}" for v in mesh.vertices)
    lines.extend(f"vt {u:.6f} {v:.6f}" for u, v in uv)
    mesh.calc_loop_triangles()
    for triangle in mesh.loop_triangles:
        ids = (i + 1 for i in reversed(triangle.vertices))
        lines.append("f " + " ".join(f"{i}/{i}/{i}" for i in ids))
    (PACKAGE / "Models" / f"{asset}_Panel.obj").write_text("\n".join([*lines, ""]), encoding="utf-8")


def round_pedestal_cafe_table():
    rings = (
        (.277, .008, "Cast iron"), (.301, .018, "Cast iron"),
        (.302, .031, "Cast iron"), (.270, .049, "Cast iron"),
        (.073, .066, "Cast iron"), (.055, .087, "Cast iron"),
        (.046, .544, "Cast iron"), (.062, .565, "Cast iron"),
        (.143, .577, "Cast iron"), (.150, .589, "Cast iron"),
        (.462, .589, "Café edge"), (.488, .599, "Café edge"),
        (.490, .619, "Café edge"), (.484, .628, "Café laminate"),
        (.475, .633, "Café laminate"),
    )
    sides = 40
    vertices = [(radius * math.cos(2 * math.pi * i / sides),
                 radius * math.sin(2 * math.pi * i / sides), height)
                for radius, height, _ in rings for i in range(sides)]
    faces = [tuple(reversed(range(sides)))]
    for row in range(len(rings) - 1):
        for i in range(sides):
            current = row * sides + i
            next_vertex = row * sides + (i + 1) % sides
            faces.append((current, next_vertex, next_vertex + sides, current + sides))
    faces.append(tuple(range(len(vertices) - sides, len(vertices))))
    table = mesh_object("Profiled laminate top and pedestal", vertices, faces, "Cast iron")
    table.data.materials.append(MATERIALS["Café edge"])
    table.data.materials.append(MATERIALS["Café laminate"])
    finishes = ("Cast iron", "Café edge", "Café laminate")
    for face in table.data.polygons:
        if face.index == 0:
            continue
        ring = (face.index - 1) // sides
        face.material_index = finishes.index(rings[ring][2])
        face.use_smooth = ring < len(rings) - 1
    table.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")


def square_butcher_block_table():
    soft_box("Solid maple slab", 0, 0, .601, (.971, .971, .060), .012, "Butcher-block maple", segments=2)
    stave_colors = ("Maple light stave", "Butcher-block maple", "Maple dark stave",
                    "Butcher-block maple", "Maple light stave", "Butcher-block maple",
                    "Maple dark stave", "Maple light stave", "Butcher-block maple")
    cuts = [-.47 + i * .94 / len(stave_colors) for i in range(len(stave_colors) + 1)]
    vertices = [(x, y, .633) for x in cuts for y in (-.47, .47)]
    faces = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(stave_colors))]
    top = mesh_object("Joined maple staves", vertices, faces, "Butcher-block maple")
    top.data.materials.append(MATERIALS["Maple light stave"])
    top.data.materials.append(MATERIALS["Maple dark stave"])
    for face, finish in zip(top.data.polygons, stave_colors):
        face.material_index = top.data.materials.find(finish)
    for side in (-1, 1):
        soft_box("Inset apron", side * .373, 0, .562, (.035, .72, .044), .004, "Butcher-block frame")
        soft_box("Inset apron", 0, side * .373, .562, (.72, .035, .044), .004, "Butcher-block frame")
        for end in (-1, 1):
            leg("Tapered timber leg", (side * .395, end * .395, .008), (side * .363, end * .363, .584),
                .045, .075, "Butcher-block frame")
            soft_box("Protective glide", side * .395, end * .395, .004, (.046, .046, .008), .002, "Table feet")


def rounded_laminate_table():
    laminate = "Rounded laminate"
    chrome = "Polished chrome"
    groove = "Chrome edge groove"
    profiles = (
        (.572, .020, "Table feet"), (.576, .008, chrome), (.582, 0, chrome),
        (.590, 0, chrome), (.592, .001, groove), (.594, 0, chrome),
        (.606, 0, chrome), (.608, .001, groove), (.610, 0, chrome),
        (.621, 0, chrome), (.627, .006, laminate), (.633, .015, laminate),
    )
    vertices = []
    for height, inset, _ in profiles:
        radius = .132 - inset
        for quadrant, (cx, cy) in enumerate(((.355, .344), (-.355, .344), (-.355, -.344), (.355, -.344))):
            for step in range(6):
                angle = math.pi / 2 * (quadrant + step / 5)
                vertices.append((cx + radius * math.cos(angle), cy + radius * math.sin(angle), height))
    sides = 24
    faces = [tuple(reversed(range(sides)))]
    for row in range(len(profiles) - 1):
        for i in range(sides):
            current = row * sides + i
            following = row * sides + (i + 1) % sides
            faces.append((current, following, following + sides, current + sides))
    faces.append(tuple(range(len(vertices) - sides, len(vertices))))
    top = mesh_object("Laminate top with rolled chrome edging", vertices, faces, "Table feet")
    for finish in (chrome, groove, laminate):
        top.data.materials.append(MATERIALS[finish])
    for face in top.data.polygons[1:]:
        row = (face.index - 1) // sides
        face.material_index = top.data.materials.find(profiles[row][2])
        face.use_smooth = row < len(profiles) - 1
    top.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")

    for side_x in (-1, 1):
        for side_y in (-1, 1):
            foot = Vector((side_x * .390, side_y * .369, .014))
            shoulder = Vector((side_x * .290, side_y * .280, .580))
            axis = shoulder - foot
            bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=.015, radius2=.022, depth=axis.length,
                                            location=(foot + shoulder) / 2,
                                            rotation=axis.to_track_quat("Z", "Y").to_euler())
            tube = bpy.context.object
            tube.name = "Splayed chrome tube"
            tube.data.materials.append(MATERIALS[chrome])
            for face in tube.data.polygons:
                face.use_smooth = len(face.vertices) == 4
            bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=.018, depth=.018,
                                                location=(foot.x, foot.y, .009))
            glide = bpy.context.object
            glide.name = "Rubber glide"
            glide.data.materials.append(MATERIALS["Table feet"])
            for face in glide.data.polygons:
                face.use_smooth = len(face.vertices) == 4


def lamp_revolve(name, profile, finish, *, sides=24, pleat=0, fold=None):
    vertices = []
    for radius, height in profile:
        for i in range(sides):
            angle = math.tau * i / sides
            edge = radius - (pleat if i % 2 else 0)
            vertices.append((edge * math.cos(angle), edge * math.sin(angle), height))
    faces = [tuple(reversed(range(sides)))]
    for row in range(len(profile) - 1):
        for i in range(sides):
            current = row * sides + i
            following = row * sides + (i + 1) % sides
            faces.append((current, following, following + sides, current + sides))
    faces.append(tuple(range(len(vertices) - sides, len(vertices))))
    part = mesh_object(name, vertices, faces, finish)
    if fold:
        part.data.materials.append(MATERIALS[fold])
        for i in range(1, len(faces) - 1, 2):
            part.data.polygons[i].material_index = 1
    if not pleat:
        for face in part.data.polygons[1:-1]:
            face.use_smooth = True
        part.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return part


def pleated_timber_tripod():
    for i in range(3):
        angle = math.pi / 2 + math.tau * i / 3
        x, depth = math.cos(angle), math.sin(angle)
        leg("Tapered timber tripod leg", (.237 * x, .237 * depth, .006),
            (.039 * x, .039 * depth, 1.075), .029, .053, "Tripod timber")
        soft_box("Protective foot", .237 * x, .237 * depth, .004, (.031, .031, .008), .002, "Lamp glides")
    lamp_revolve("Timber tripod collar", ((.055, 1.035), (.063, 1.050), (.057, 1.090), (.040, 1.127)),
                 "Timber trim", sides=16)
    lamp_revolve("Turned timber neck", ((.027, 1.106), (.027, 1.176), (.019, 1.257), (.019, 1.405)),
                 "Tripod timber", sides=16)
    lamp_revolve("Pleated linen diffuser", ((.250, 1.315), (.255, 1.331), (.183, 1.648), (.176, 1.667)),
                 "Linen shade", pleat=.015, fold="Linen fold")
    lamp_revolve("Lower binding", ((.250, 1.311), (.256, 1.320), (.257, 1.329)), "Shade binding", pleat=.015)
    lamp_revolve("Upper binding", ((.183, 1.650), (.179, 1.669), (.174, 1.675)), "Shade binding", pleat=.015)


def brass_stem_opal_globe():
    lamp_revolve("Recessed weighted foot", ((.179, 0), (.190, .010), (.189, .023)), "Lamp glides", sides=32)
    lamp_revolve("Spun brass base", ((.185, .013), (.207, .017), (.211, .029), (.204, .045),
                                    (.182, .058), (.056, .074)), "Brushed brass stem", sides=32)
    lamp_revolve("Tapered brass stem", ((.041, .065), (.032, .092), (.015, .189),
                                      (.014, 1.214), (.023, 1.302)), "Brushed brass stem", sides=16)
    lamp_revolve("Stepped globe socket", ((.024, 1.294), (.037, 1.326), (.053, 1.342),
                                        (.075, 1.362), (.076, 1.382)), "Brass foot trim", sides=20)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=.157, location=(0, 0, 1.528))
    globe = bpy.context.object
    globe.name = "Opal glass globe"
    globe.data.materials.append(MATERIALS["Opal globe"])
    for face in globe.data.polygons:
        face.use_smooth = True


def painted_steel_cone():
    steel = "Painted lamp steel"
    lamp_revolve("Recessed rubber pad", ((.201, 0), (.216, .005), (.216, .019)), "Lamp glides")
    lamp_revolve("Weighted spun steel base", ((.210, .011), (.231, .016), (.235, .028), (.225, .049),
                                           (.202, .060), (.051, .073)), steel)
    lamp_revolve("Steel upright", ((.034, .062), (.026, .102), (.020, .238), (.020, 1.475),
                                 (.026, 1.522)), steel, sides=16)
    lamp_revolve("Shade pivot sleeve", ((.025, 1.475), (.035, 1.486), (.035, 1.523), (.025, 1.542)),
                 "Steel joint", sides=16)

    # Start at the inside of the cone and follow the profile out around the rolled lip.
    sides = 24
    shade = lamp_revolve("Angled painted cone with rolled lip",
                        ((.055, .080), (.071, .044), (.158, -.113), (.172, -.132), (.184, -.137),
                         (.190, -.128), (.186, -.116), (.087, .052), (.075, .090), (.063, .103)),
                        steel, sides=sides)
    shade.data.materials.append(MATERIALS["Cone enamel lining"])
    for face in shade.data.polygons[:1 + 3 * sides]:
        face.material_index = 1
    shade.rotation_euler.x = math.radians(-32)
    shade.location.z = 1.528

    diffuser = lamp_revolve("Recessed frosted diffuser", ((.040, -.078), (.062, -.070), (.064, -.049), (.044, .048)),
                           "Cone diffuser", sides=16)
    diffuser.rotation_euler.x = shade.rotation_euler.x
    diffuser.location.z = shade.location.z


def shelf_block(name, x, depth, height, width, length, thickness, finish):
    vertices = [(x + sx * width / 2, -depth + sy * length / 2, height + sz * thickness / 2)
                for sz in (-1, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    faces = [(3, 2, 1, 0), (4, 5, 6, 7)]
    faces.extend((i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4))
    return mesh_object(name, vertices, faces, finish)


def shelf_books(level, x, volumes, *, labels=False):
    for width, height, finish in volumes:
        center = x + width / 2
        shelf_block("Clothbound volume", center, -.206, level + height / 2, width, .145, height, finish)
        if labels:
            shelf_block("Spine label", center, -.1325, level + .034, width * .74, .002, .017, "Book paper")
        x += width + .005


def open_oak_shelves():
    for side in (-1, 1):
        x = side * .353
        for depth in (-.115, -.327):
            soft_box("Solid oak upright", x, depth, .721, (.046, .039, 1.414), .005, "Oak frame")
            shelf_block("Inset glide", x, depth, .004, .033, .032, .008, "Dark hardware")
        for height in (.132, .513, .892, 1.273):
            soft_box("Side stretcher", x, -.221, height - .024, (.034, .198, .036), .003, "Oak joinery")
    for height in (.132, .513, .892, 1.273):
        soft_box("Oak shelf", 0, -.221, height, (.704, .233, .028), .004, "Oak shelf boards")
    for height in (.295, .670, 1.050):
        soft_box("Rear book stop", 0, -.337, height, (.695, .019, .034), .003, "Oak joinery")
    shelf_books(.146, -.272, ((.064, .244, "Brick cloth"), (.050, .222, "Umber binding"),
                             (.045, .209, "Ochre binding"), (.058, .238, "Forest cloth"), (.065, .261, "Slate binding")))
    shelf_books(.527, .025, ((.045, .204, "Slate binding"), (.050, .225, "Forest cloth"),
                            (.063, .263, "Umber binding"), (.052, .229, "Brick cloth")))
    shelf_books(.906, -.213, ((.039, .159, "Ochre binding"), (.046, .198, "Forest cloth"),
                            (.067, .242, "Brick cloth"), (.039, .218, "Umber binding"), (.058, .231, "Slate binding")))
    shelf_block("Horizontal book cover", -.203, -.215, .536, .180, .153, .018, "Forest cloth")
    shelf_block("Horizontal book pages", -.203, -.211, .554, .174, .142, .018, "Book paper")
    shelf_block("Horizontal book cover", -.203, -.215, .566, .180, .153, .009, "Forest cloth")


def steel_library_shelving():
    for side in (-1, 1):
        x = side * .353
        soft_box("Folded end panel", x, -.222, .736, (.044, .239, 1.375), .004, "Steel shelving frame")
        shelf_block("Recessed foot", x, -.221, .029, .039, .196, .058, "Dark hardware")
        for height in (.270, .462, .654, .846, 1.038, 1.230):
            shelf_block("Upright slot", x, -.1015, height, .009, .003, .019, "Dark hardware")
    soft_box("Lower toe kick", 0, -.215, .074, (.694, .158, .077), .004, "Steel shelving frame")
    soft_box("Top cap", 0, -.220, 1.416, (.759, .243, .031), .004, "Steel shelving frame")
    for height in (.127, .460, .793, 1.124):
        soft_box("Pressed steel shelf", 0, -.222, height, (.690, .230, .033), .004, "Steel shelf boards")
        shelf_block("Rolled rear upstand", 0, -.329, height + .046, .687, .018, .066, "Steel shelving frame")
        shelf_block("Shelf label strip", -.245, -.105, height, .120, .005, .018, "Dark hardware")
        shelf_block("Shelf label card", -.245, -.1015, height, .097, .002, .010, "Book paper")
    shelf_books(.144, -.283, ((.055, .237, "Slate binding"), (.056, .237, "Slate binding"),
                             (.055, .237, "Slate binding"), (.054, .230, "Forest cloth"),
                             (.061, .235, "Forest cloth"), (.050, .215, "Ochre binding")), labels=True)
    shelf_books(.477, -.167, ((.060, .231, "Umber binding"), (.045, .197, "Brick cloth"),
                             (.048, .210, "Brick cloth"), (.055, .247, "Slate binding"),
                             (.049, .240, "Slate binding"), (.048, .194, "Forest cloth")), labels=True)
    shelf_books(.810, -.283, ((.050, .206, "Forest cloth"), (.046, .207, "Forest cloth"),
                             (.054, .227, "Forest cloth"), (.060, .237, "Ochre binding"),
                             (.051, .244, "Ochre binding"), (.048, .236, "Umber binding")), labels=True)
    shelf_books(1.141, -.056, ((.060, .215, "Brick cloth"), (.049, .201, "Brick cloth"),
                              (.074, .234, "Slate binding"), (.067, .222, "Slate binding")), labels=True)


def walnut_cabinet_bookcase():
    walnut = "Walnut case frame"
    panel = "Walnut shelves and panels"
    moulding = "Walnut moulding"
    brass = "Cabinet brass"

    soft_box("Recessed walnut plinth", 0, -.231, .036, (.727, .225, .072), .006, moulding)
    soft_box("Stepped lower moulding", 0, -.222, .079, (.756, .249, .025), .004, walnut)
    for side in (-1, 1):
        soft_box("Full-height walnut side", .353 * side, -.223, .740, (.049, .242, 1.319), .004, walnut)
        shelf_block("Cabinet hinge stile", .319 * side, -.130, .339, .023, .030, .481, walnut)
    shelf_block("Walnut back", 0, -.340, .744, .708, .017, 1.315, moulding)
    soft_box("Stepped walnut cornice", 0, -.226, 1.416, (.764, .251, .046), .008, walnut)
    soft_box("Cornice shadow line", 0, -.226, 1.383, (.715, .242, .025), .004, moulding)
    soft_box("Lower cabinet top", 0, -.221, .602, (.725, .248, .047), .004, walnut)
    soft_box("Upper walnut shelf", 0, -.224, .989, (.714, .228, .032), .003, panel)
    for side in (-1, 1):
        x = .155 * side
        soft_box("Inset walnut cabinet door", x, -.129, .336, (.298, .042, .461), .006, moulding)
        soft_box("Bevelled door panel", x, -.105, .336, (.226, .017, .365), .008, panel)
        soft_box("Brass pull", .058 * side, -.095, .385, (.017, .016, .055), .005, brass)

    shelf_books(.627, -.291, ((.052, .229, "Umber binding"), (.062, .257, "Brick cloth"),
                              (.044, .204, "Forest cloth"), (.054, .222, "Slate binding")))
    shelf_books(1.005, .015, ((.050, .227, "Slate binding"), (.046, .238, "Umber binding"),
                             (.043, .191, "Ochre binding"), (.063, .254, "Forest cloth"),
                             (.033, .211, "Brick cloth")))
    shelf_block("Stacked folio cover", .170, -.217, .636, .192, .157, .018, "Slate binding")
    shelf_block("Stacked folio pages", .170, -.214, .658, .184, .149, .026, "Book paper")
    shelf_block("Stacked folio cover", .170, -.217, .673, .192, .157, .008, "Slate binding")


def bottled_water_cooler():
    shell = "Cooler cabinet"
    inset = "Recessed cooler trim"
    soft_box("Rounded cooler cabinet", .012, -.022, .340, (.262, .282, .655), .018, shell)
    soft_box("Inset cooler plinth", .012, -.022, .020, (.242, .254, .040), .009, inset)
    soft_box("Recess back", .012, -.092, .785, (.244, .138, .260), .012, shell)
    for x in (-.105, .129):
        soft_box("Rounded side of the dispensing bay", x, .014, .783, (.030, .225, .220), .010, shell)
    soft_box("Rounded control fascia", .012, -.004, .908, (.261, .306, .102), .018, shell)
    soft_box("Dark removable drip tray", .012, .083, .663, (.201, .148, .025), .006, inset)
    for x in (-.043, .067):
        soft_box("Cool water paddle", x, .116, .874, (.038, .053, .026), .005, "Cold water control")
        shelf_block("Short water nozzle", x, .104, .846, .018, .024, .032, "Metal spout")
    lamp_revolve("Bottle docking collar", ((.086, .947), (.087, .968), (.074, .979)), inset, sides=16)
    jug_sides = 16
    jug = lamp_revolve("Inverted ribbed water jug", ((.040, .963), (.047, 1.011), (.074, 1.035),
                       (.145, 1.082), (.155, 1.105), (.155, 1.155), (.148, 1.164),
                       (.155, 1.176), (.155, 1.292), (.148, 1.300), (.155, 1.312),
                       (.153, 1.382), (.145, 1.416), (.125, 1.433)), "Water jug plastic", sides=jug_sides)
    jug.data.materials.append(MATERIALS["Water jug ribs"])
    for ring in (4, 6, 9, 12):
        start = 1 + ring * jug_sides
        for face in jug.data.polygons[start:start + jug_sides]:
            face.material_index = 1
    dispenser = lamp_revolve("Side-mounted cup dispenser", ((.020, .705), (.029, .719), (.030, .919),
                               (.028, .953), (.023, .959)), "Cooler accent", sides=12)
    dispenser.location.x = -.135
    dispenser.location.y = -.113
    cup = lamp_revolve("Exposed paper cups", ((.013, .673), (.019, .684), (.020, .704), (.023, .724)),
                       "Cup stack", sides=12)
    cup.location = dispenser.location


def stainless_bottleless_tower():
    steel = "Brushed tower steel"
    bright = "Light tower steel"
    inset = "Recessed cooler trim"
    soft_box("Weighted tower plinth", 0, -.006, .026, (.313, .290, .052), .009, inset)
    soft_box("Lower stainless service door", 0, -.005, .341, (.329, .310, .603), .011, steel, segments=2)
    for side in (-1, 1):
        x = .139 * side
        soft_box("Stainless bay jamb", x, -.006, .860, (.053, .311, .500), .008, bright)
    soft_box("Black recessed back wall", 0, -.119, .862, (.237, .082, .500), .008, inset)
    soft_box("Full-width brushed steel head", 0, -.005, 1.249, (.331, .316, .316), .012, steel, segments=2)
    soft_box("Inset control panel", 0, .155, 1.197, (.193, .009, .056), .004, inset)
    for x in (-.040, .040):
        soft_box("Blue water selection button", x, .162, 1.198, (.037, .009, .021), .003, "Cold water control")
        shelf_block("Stainless nozzle", x, .063, 1.076, .022, .036, .043, "Metal spout")
    soft_box("Recessed dark tray", 0, .073, .641, (.237, .188, .028), .007, inset)
    for x in (-.071, -.035, 0, .035, .071):
        shelf_block("Stainless tray rib", x, .073, .656, .009, .124, .005, "Metal spout")
    for height in (.165, .188, .211):
        shelf_block("Lower service vent", 0, .151, height, .169, .004, .009, inset)


def compact_enamel_dispenser():
    enamel = "Compact enamel"
    ivory = "Ivory cooler insert"
    inset = "Recessed cooler trim"
    chrome = "Cooler chrome"

    soft_box("Recessed rubber plinth", 0, -.010, .028, (.291, .271, .056), .011, inset)
    soft_box("Rounded enamel lower shell", 0, -.010, .329, (.331, .309, .566), .029, enamel, segments=2)
    soft_box("Formed front access panel", 0, .137, .326, (.269, .027, .447), .013, enamel)
    soft_box("Recessed lower pull", 0, .151, .487, (.094, .014, .023), .005, inset)
    soft_box("Ivory recessed splash guard", 0, -.090, .791, (.284, .143, .404), .015, ivory, segments=2)
    for side in (-1, 1):
        soft_box("Rounded enamel side of recess", side * .139, -.005, .800, (.053, .300, .402),
                 .015, enamel)
    soft_box("Rounded enamel lid", 0, -.010, 1.042, (.331, .309, .180), .034, enamel, segments=2)
    soft_box("Ivory control surround", 0, .135, .996, (.228, .035, .068), .011, ivory)
    soft_box("Single chrome tap", 0, .093, .956, (.029, .086, .026), .006, chrome)
    soft_box("Turned tap outlet", 0, .122, .933, (.023, .023, .034), .006, chrome)
    soft_box("Water push lever", .053, .155, 1.001, (.034, .018, .030), .006, "Cold water control")
    soft_box("Ivory drip-tray lip", 0, .067, .619, (.244, .163, .039), .011, ivory)
    soft_box("Inset dark tray", 0, .068, .643, (.210, .127, .012), .004, inset)
    for x in (-.065, -.033, 0, .033, .065):
        shelf_block("Drip tray rib", x, .070, .651, .008, .091, .004, chrome)


def vending_front_quad(name, outline, depth, finish):
    return mesh_object(name, [(x, -depth, height) for x, height in outline], [(0, 1, 2, 3)], finish)


def glass_front_snack_cabinet():
    cabinet = "Blue snack cabinet"
    trim = "Blue cabinet trim"
    bay = "Vending bay dark"
    steel = "Satin vending steel"
    soft_box("Bevelled vending enclosure", 0, -.083, .727, (.755, .538, 1.366), .027, cabinet, segments=2)
    soft_box("Inset base and levelling feet", 0, -.041, .027, (.704, .595, .054), .009, bay)
    soft_box("Upper display header", -.074, .263, 1.347, (.604, .231, .119), .012, trim)
    soft_box("Lower cabinet face", 0, .260, .220, (.752, .239, .367), .017, cabinet)
    soft_box("Recessed merchandise back", -.095, .190, .873, (.506, .035, .873), .007, bay)
    for x in (-.343, .151):
        soft_box("Glass door upright", x, .266, .875, (.040, .204, .866), .007, trim)
    soft_box("Glass door lower rail", -.096, .282, .429, (.534, .178, .076), .008, trim)
    soft_box("Payment column casing", .257, .252, .877, (.206, .231, .862), .011, trim)
    soft_box("Card reader surround", .257, .371, 1.144, (.125, .020, .118), .008, steel)
    shelf_block("Teal credit display", .257, .383, 1.168, .084, .007, .025, "Vending readout")
    shelf_block("Card slot", .257, .384, 1.122, .073, .008, .010, bay)
    for height in (.918, .957, .996):
        for x in (.219, .257, .295):
            shelf_block("Selection keypad key", x, .375, height, .022, .013, .019, steel)
    soft_box("Product retrieval surround", -.092, .373, .277, (.471, .021, .136), .008, trim)
    soft_box("Recessed retrieval flap", -.092, .385, .277, (.418, .012, .092), .006, "Vending flap")
    finishes = ("Copper snack wrap", "Aqua snack wrap", "Berry snack wrap", "Ochre snack wrap", "Blue snack wrap")
    for row, floor in enumerate((.487, .688, .889, 1.090)):
        shelf_block("Roll-front product shelf", -.095, .283, floor, .456, .156, .025, steel)
        for column in range(5):
            x = -.276 + .089 * column
            height = .106 + .013 * ((column + row) % 4)
            finish = finishes[(column + row * 2) % len(finishes)]
            shelf_block("Foil snack pack", x, .295, floor + .014 + height / 2, .065, .058, height, finish)
            shelf_block("Generic packet band", x, .325, floor + .068, .049, .006, .017, "Vending label cream")
    # Slim highlights across the recessed goods evoke the glass without obscuring the selection.
    vending_front_quad("Glass reflection", ((-.316, 1.099), (-.310, 1.082), (.123, 1.229), (.123, 1.246)), .363,
                       "Display glass highlight")
    vending_front_quad("Secondary glass reflection", ((-.317, 1.138), (-.314, 1.131), (.123, 1.275), (.123, 1.282)),
                       .363, "Display glass highlight")


def retro_push_button_vending_machine():
    cabinet = "Retro cabinet enamel"
    fascia = "Cream vending fascia"
    steel = "Satin vending steel"
    bay = "Vending bay dark"
    soft_box("Rounded enamel vending cabinet", 0, -.016, .724, (.764, .681, 1.385), .045, cabinet, segments=2)
    soft_box("Recessed kick plate", 0, -.001, .031, (.707, .636, .062), .015, bay)
    soft_box("Rounded ivory selection panel", -.032, .326, .981, (.625, .086, .686), .034, fascia, segments=2)
    soft_box("Inset smoked selector face", -.071, .371, .971, (.464, .016, .432), .014, bay)
    soft_box("Satin header surround", -.035, .369, 1.229, (.492, .021, .067), .016, steel)
    shelf_block("Teal header inset", -.035, .381, 1.229, .441, .010, .036, "Vending readout")
    finishes = ("Copper snack wrap", "Berry snack wrap", "Ochre snack wrap", "Aqua snack wrap", "Blue snack wrap", "Vending label cream")
    for row, height in enumerate((.894, 1.061)):
        for column in range(3):
            x = -.222 + .151 * column
            soft_box("Rounded selection card", x, .380, height + .030, (.109, .019, .059), .008, finishes[row * 3 + column])
            soft_box("Physical push button", x, .383, height - .035, (.053, .026, .028), .005, fascia)
    soft_box("Recessed coin mechanism", .236, .367, 1.034, (.069, .026, .179), .008, steel)
    shelf_block("Coin slot", .236, .382, 1.092, .035, .006, .007, bay)
    shelf_block("Coin return lever", .236, .386, 1.014, .021, .018, .035, fascia)
    shelf_block("Coin return opening", .236, .383, .972, .041, .009, .023, bay)
    soft_box("Chrome retrieval surround", -.014, .339, .310, (.463, .062, .164), .023, steel, segments=2)
    soft_box("Black swing-down retrieval door", -.014, .371, .310, (.411, .022, .108), .009, "Vending flap")
    for height in (.166, .184, .202):
        shelf_block("Retro grille opening", 0, .326, height, .359, .010, .009, bay)


def office_key_digit(x, height, digit):
    digits = ("abcdef", "bc", "abdeg", "abcdg", "bcfg", "acdfg", "acdefg", "abc", "abcdefg", "abcdfg")
    segments = {
        "a": (0, .008, .009, .002),
        "b": (.005, .004, .002, .006),
        "c": (.005, -.004, .002, .006),
        "d": (0, -.008, .009, .002),
        "e": (-.005, -.004, .002, .006),
        "f": (-.005, .004, .002, .006),
        "g": (0, 0, .009, .002),
    }
    for segment in digits[digit]:
        dx, dy, width, thickness = segments[segment]
        left, right = x + dx - width / 2, x + dx + width / 2
        bottom, top = height + dy - thickness / 2, height + dy + thickness / 2
        vending_front_quad("Number on keypad", ((left, bottom), (right, bottom), (right, top), (left, top)),
                           .361, "Vending label cream")


def slim_office_vending_cabinet():
    cabinet = "Office vending cabinet"
    trim = "Blue cabinet trim"
    steel = "Satin vending steel"
    bay = "Vending bay dark"
    soft_box("Slim graphite cabinet", 0, -.035, .728, (.517, .622, 1.382), .023, cabinet, segments=2)
    soft_box("Inset levelling plinth", 0, -.043, .029, (.478, .571, .058), .010, bay)
    soft_box("Brushed metal door insert", -.143, .270, .779, (.162, .064, 1.137), .009, steel)
    soft_box("Painted fascia", .079, .281, .801, (.249, .052, 1.092), .014, trim)
    soft_box("Flush keypad surround", .073, .312, 1.024, (.207, .042, .509), .016, bay, segments=2)
    soft_box("Recessed status window", .073, .334, 1.201, (.153, .015, .070), .006, steel)
    shelf_block("Teal status display", .073, .345, 1.201, .121, .010, .036, "Vending readout")
    for row, height in enumerate((1.113, 1.052, .991, .930)):
        for column in range(3):
            x = .014 + .059 * column
            finish = bay
            if row == 3 and column != 1:
                finish = "Berry snack wrap" if column == 0 else "Aqua snack wrap"
            shelf_block("Low-profile keypad key", x, .345, height, .040, .030, .043, finish)
            if row < 3:
                office_key_digit(x, height, 1 + row * 3 + column)
            elif column == 1:
                office_key_digit(x, height, 0)
    shelf_block("Card slot trim", .072, .333, .844, .119, .017, .033, steel)
    shelf_block("Card slot", .072, .345, .845, .078, .009, .009, bay)
    soft_box("Rounded retrieval surround", 0, .298, .330, (.384, .049, .154), .013, steel)
    soft_box("Inset retrieval flap", 0, .322, .330, (.338, .020, .111), .010, "Vending flap")
    for height in (.146, .170, .194):
        shelf_block("Cabinet base vent", 0, .281, height, .307, .015, .011, bay)


def export_tv_panel(asset, width, center, depth):
    height = width / TV_PANEL_ASPECT
    vertices = [(-width / 2, -depth, center - height / 2), (width / 2, -depth, center - height / 2),
                (width / 2, -depth, center + height / 2), (-width / 2, -depth, center + height / 2)]
    mesh_object("Native presentation panel", vertices, [(0, 1, 2, 3)], "TV glass border")
    lines = [f"o {asset}_Panel"]
    lines.extend(f"v {-x:.6f} {z:.6f} {-y:.6f}" for x, y, z in vertices)
    lines.extend(("vn 0 0 1", "vt 0 0", "vt 1 0", "vt 1 1", "vt 0 1",
                  "f 3/3/1 2/2/1 1/1/1", "f 4/4/1 3/3/1 1/1/1", ""))
    (PACKAGE / "Models" / f"{asset}_Panel.obj").write_text("\n".join(lines), encoding="utf-8")


def write_png(path, pixels):
    pixels += [bytes((0, 0, 0, 255))] * (16 - len(pixels))
    data = bytearray()
    for y in range(32):
        data.append(0)
        for x in range(32):
            data.extend(pixels[(3 - y // 8) * 4 + x // 8])

    write_rgba_png(path, 32, data)


def write_rgba_png(path, size, data):
    def chunk(kind, payload):
        return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", zlib.crc32(kind + payload))

    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)) +
                     chunk(b"IDAT", zlib.compress(data)) + chunk(b"IEND", b""))


def write_woven_maps(directory):
    size = 512
    color, extra = bytearray(), bytearray()
    yarn_light = (0, 7, 13, 19, 16, 9)
    plinth = bytes.fromhex(WOVEN_PALETTE["Graphite plinth"][0]) + b"\xff"
    for y in range(size):
        color.append(0)
        extra.append(0)
        for x in range(size):
            if x < 432:
                warp_on_top = (x // 6 + y // 6) % 2 == 0
                thread, length = (x, y) if warp_on_top else (y, x)
                fleck = ((thread * 17 + length * 11) ^ (thread * 3)) % 9
                tone = 219 + yarn_light[thread % 6] + fleck
                color.extend((tone, 0, 0, 255))
                extra.extend((25, 0, 255, 255))
            elif y < size // 2:
                color.extend((211, 0, 0, 255))
                extra.extend((28, 0, 255, 255))
            else:
                color.extend(plinth)
                extra.extend((42, 0, 0, 255))
    write_rgba_png(directory / "LoungeWovenFabric.png", size, color)
    write_rgba_png(directory / "LoungeWovenFabricExtra.png", size, extra)


def woven_uv(position, normal, finish):
    if finish == "Graphite plinth":
        return .92, .25
    if finish == "Fabric welt":
        return .92, .75
    x, y, z = position
    # Project each face in its own plane at the same fabric scale.
    axis = max(range(3), key=lambda index: abs(normal[index]))
    horizontal = y if axis == 0 else x
    vertical = y + .45 if axis == 2 else z
    return .42 + horizontal * .38, .11 + vertical * .38


def export_mesh(parts, asset, palette=PALETTE, *, woven=False):
    vertices, normals, faces = [], [], []
    swatches = list(palette)
    uv = [] if woven else [f"vt {(i % 4 + .5) / 4:.6f} {(i // 4 + .5) / 4:.6f}" for i in range(len(swatches))]
    uv_indices = {}
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for part in parts:
        evaluated = part.evaluated_get(depsgraph)
        mesh = evaluated.to_mesh()
        matrix = evaluated.matrix_world
        normal_matrix = matrix.to_3x3().inverted().transposed()
        offset = len(vertices) + 1
        try:
            custom_normals = {}
            if mesh.has_custom_normals:
                for loop, corner in zip(mesh.loops, mesh.corner_normals):
                    custom_normals[loop.vertex_index] = corner.vector
            for vertex in mesh.vertices:
                x, y, z = matrix @ vertex.co
                vertices.append(f"v {-x:.6f} {z:.6f} {-y:.6f}")
                normal = custom_normals.get(vertex.index, vertex.normal)
                nx, ny, nz = (normal_matrix @ normal).normalized()
                normals.append(f"vn {-nx:.6f} {nz:.6f} {-ny:.6f}")
            mesh.calc_loop_triangles()
            for face in mesh.loop_triangles:
                finish = mesh.materials[face.material_index].name
                indices = [offset + index for index in reversed(face.vertices)]
                if woven:
                    normal = normal_matrix @ face.normal
                    texture_indices = []
                    for index in reversed(face.vertices):
                        u, v = woven_uv(matrix @ mesh.vertices[index].co, normal, finish)
                        key = f"vt {u:.6f} {v:.6f}"
                        if key not in uv_indices:
                            uv.append(key)
                            uv_indices[key] = len(uv)
                        texture_indices.append(uv_indices[key])
                else:
                    texture_indices = [swatches.index(finish) + 1] * len(indices)
                faces.append("f " + " ".join(f"{index}/{tex}/{index}" for index, tex in zip(indices, texture_indices)))
        finally:
            evaluated.to_mesh_clear()
    if len(vertices) > 800:
        raise ValueError(f"{asset} has {len(vertices)} vertices. The game expects up to 800 per mesh.")
    data = "\n".join([f"o {asset}", *vertices, *normals, *uv, *faces, ""])
    (PACKAGE / "Models" / f"{asset}.obj").write_text(data, encoding="utf-8")


def render_icon(scene, asset, size=2.18, target=(0, 0, .40)):
    target = Vector(target)
    camera = bpy.data.objects.new("Icon camera", bpy.data.cameras.new("Icon camera"))
    scene.collection.objects.link(camera)
    camera.location = (1.55, -3.7, 2.08)
    camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = size
    scene.camera = camera
    for name, position, energy in (("Key", (2, -3, 4), 320), ("Fill", (-2, -1, 2), 180), ("Rim", (1, 3, 3), 240)):
        light = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA"))
        scene.collection.objects.link(light)
        light.location = position
        light.data.energy = energy
        light.data.size = 2.6
        light.rotation_euler = (target - light.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.render.resolution_x = scene.render.resolution_y = 128
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.filepath = str(PACKAGE / "Icons" / f"{asset}.png")
    bpy.ops.render.render(write_still=True)


def write_palette_maps(directory, name, palette, *, secondary=()):
    pixels = []
    for finish, (rgb, paint, _) in palette.items():
        tint = (0, paint, 0) if finish in secondary else (paint, 0, 0)
        pixels.append(bytes(tint) + b"\xff" if paint else bytes.fromhex(rgb) + b"\xff")
    write_png(directory / f"{name}.png", pixels)
    write_png(directory / f"{name}Extra.png",
              [bytes((gloss, 0, 255 if paint else 0, 255)) for _, paint, gloss in palette.values()])


def write_lamp_maps(directory):
    diffusers = {"Linen shade", "Linen fold", "Opal globe", "Cone diffuser"}
    # Vanilla floor lamps use primary (red) for the light and secondary (green) for the stand.
    color, extra = [], []
    for finish, (rgb, paint, gloss) in LAMP_PALETTE.items():
        emits = finish in diffusers
        tint = (paint, 0, 0) if emits else (0, paint, 0)
        emission = 255 if emits else 88 if finish == "Cone enamel lining" else 0
        color.append(bytes(tint) + b"\xff" if paint else bytes.fromhex(rgb) + b"\xff")
        extra.append(bytes((gloss, emission, 255 if paint else 0, 255)))
    write_png(directory / "LoungeFloorLamp.png", color)
    write_png(directory / "LoungeFloorLampExtra.png", extra)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    for name in ("Models", "Textures", "Icons"):
        (PACKAGE / name).mkdir(parents=True, exist_ok=True)
    create_materials()
    maps = PACKAGE / "Textures"
    write_palette_maps(maps, "LoungeUpholstery", PALETTE)
    write_palette_maps(maps, "LoungeLeather", LEATHER_PALETTE)
    write_palette_maps(maps, "LoungeModernUpholstery", MODERN_PALETTE)
    write_palette_maps(maps, "LoungeWaitingChairs", WAITING_PALETTE)
    write_palette_maps(maps, "LoungePaddedChair", PADDED_PALETTE)
    write_palette_maps(maps, "LoungeTVHousing", TV_PALETTE)
    write_palette_maps(maps, "LoungeCRTHousing", CRT_PALETTE)
    write_palette_maps(maps, "LoungeTable", TABLE_PALETTE)
    write_palette_maps(maps, "LoungeBookshelf", BOOKSHELF_PALETTE,
                       secondary=("Oak shelf boards", "Steel shelf boards", "Walnut shelves and panels"))
    write_palette_maps(maps, "LoungeWaterCooler", WATER_COOLER_PALETTE)
    write_palette_maps(maps, "LoungeVending", VENDING_PALETTE, secondary=("Blue cabinet trim", "Cream vending fascia"))
    write_lamp_maps(maps)
    write_woven_maps(maps)
    styles = (
        ("Tufted Fabric Sofa", "Tufted_Fabric_Sofa", tufted_sofa, PALETTE),
        ("Mid-Century Wood-Frame Sofa", "Mid_Century_Wood_Frame_Sofa", wood_frame_sofa, PALETTE),
        ("Square-Arm Woven Sofa", "Square_Arm_Woven_Sofa", square_arm_sofa, WOVEN_PALETTE),
        ("Deep-Button Club Sofa", "Deep_Button_Club_Sofa", deep_button_club_sofa, LEATHER_PALETTE),
        ("Chrome-Frame Ribbed Leather Sofa", "Chrome_Frame_Ribbed_Leather_Sofa", chrome_ribbed_sofa, LEATHER_PALETTE),
        ("Saddle-Stitched Leather Sofa", "Saddle_Stitched_Leather_Sofa", saddle_stitched_sofa, LEATHER_PALETTE),
        ("Low Modular Sofa", "Low_Modular_Sofa", low_modular_sofa, MODERN_PALETTE),
        ("Curved Upholstered Shell Sofa", "Curved_Upholstered_Shell_Sofa", curved_shell_sofa, MODERN_PALETTE),
        ("Slim Steel-Base Sofa", "Slim_Steel_Base_Sofa", slim_steel_base_sofa, MODERN_PALETTE),
        ("Linked Upholstered Seats", "Linked_Upholstered_Seats", linked_upholstered_seats, WAITING_PALETTE),
        ("Perforated Steel Beam Seats", "Perforated_Steel_Beam_Seats", perforated_steel_beam_seats, WAITING_PALETTE),
        ("Molded Plastic Rail Seats", "Molded_Plastic_Rail_Seats", molded_plastic_rail_seats, WAITING_PALETTE),
        ("Oak-Frame Lounge Chair", "Oak_Frame_Lounge_Chair", oak_frame_lounge_chair, PADDED_PALETTE),
        ("Tubular Chrome Chair", "Tubular_Chrome_Chair", tubular_chrome_chair, PADDED_PALETTE),
        ("Rounded Upholstered Bucket Chair", "Rounded_Upholstered_Bucket_Chair", rounded_upholstered_bucket_chair, PADDED_PALETTE),
    )
    for name, asset, model, palette in styles:
        scene = bpy.data.scenes.new(name)
        bpy.context.window.scene = scene
        model()
        export_mesh(list(scene.objects), asset, palette, woven=palette is WOVEN_PALETTE)
        render_icon(scene, asset, size=1.03 if palette is PADDED_PALETTE else 2.18)
    tv_styles = (
        ("Broad-Bezel 4:3 Wall Monitor", "Broad_Bezel_Wall_Monitor", broad_bezel_wall_monitor),
        ("Brushed-Silver Widescreen TV", "Brushed_Silver_Widescreen_TV", brushed_silver_widescreen_tv),
        ("Thin Charcoal Panel TV", "Thin_Charcoal_Panel_TV", thin_charcoal_panel_tv),
    )
    for name, asset, model in tv_styles:
        scene = bpy.data.scenes.new(name)
        bpy.context.window.scene = scene
        panel = model()
        export_mesh(list(scene.objects), asset, TV_PALETTE)
        export_tv_panel(asset, *panel)
        render_icon(scene, asset, size=1.80, target=(0, -.13, 1.31))
    for name, asset, model, size, target in (
        ("Wood-Trim Dial TV", "Wood_Trim_Dial_TV", wood_trim_dial_tv, .93, (0, 0, .271)),
        ("Walnut Console TV", "Walnut_Console_TV", walnut_console_tv, 1.20, (0, 0, .331)),
        ("Charcoal Portable CRT", "Charcoal_Portable_CRT", charcoal_portable_crt, .77, (0, 0, .240)),
        ("CRT on an AV Cart", "CRT_on_AV_Cart", crt_on_av_cart, .96, (0, 0, .310)),
    ):
        scene = bpy.data.scenes.new(name)
        bpy.context.window.scene = scene
        glass = model()
        crt_surface("Curved 4:3 CRT glass", glass)
        export_mesh(list(scene.objects), asset, CRT_PALETTE)
        export_crt_picture(asset, glass)
        render_icon(scene, asset, size=size, target=target)
    table_styles = (
        ("Round Pedestal Café Table", "Round_Pedestal_Cafe_Table", round_pedestal_cafe_table),
        ("Square Butcher-Block Table", "Square_Butcher_Block_Table", square_butcher_block_table),
        ("Rounded Laminate Table", "Rounded_Laminate_Table", rounded_laminate_table),
    )
    for name, asset, model in table_styles:
        scene = bpy.data.scenes.new(name)
        bpy.context.window.scene = scene
        model()
        export_mesh(list(scene.objects), asset, TABLE_PALETTE)
        render_icon(scene, asset, size=1.55, target=(0, 0, .31))
    lamp_styles = (
        ("Pleated-Shade Timber Tripod", "Pleated_Shade_Timber_Tripod", pleated_timber_tripod),
        ("Brass-Stem Opal Globe", "Brass_Stem_Opal_Globe", brass_stem_opal_globe),
        ("Painted Steel Cone", "Painted_Steel_Cone", painted_steel_cone),
    )
    for name, asset, model in lamp_styles:
        scene = bpy.data.scenes.new(name)
        bpy.context.window.scene = scene
        model()
        export_mesh(list(scene.objects), asset, LAMP_PALETTE)
        render_icon(scene, asset, size=1.93, target=(0, 0, .84))
    shelf_styles = (
        ("Open Oak Shelves", "Open_Oak_Shelves", open_oak_shelves),
        ("Steel Library Shelving", "Steel_Library_Shelving", steel_library_shelving),
        ("Walnut Bookcase", "Walnut_Bookcase", walnut_cabinet_bookcase),
    )
    for name, asset, model in shelf_styles:
        scene = bpy.data.scenes.new(name)
        bpy.context.window.scene = scene
        model()
        export_mesh(list(scene.objects), asset, BOOKSHELF_PALETTE)
        render_icon(scene, asset, size=1.72, target=(0, .22, .72))
    cooler_styles = (
        ("Bottled Cooler with Cup Dispenser", "Bottled_Cooler_With_Cup_Dispenser", bottled_water_cooler),
        ("Stainless Bottleless Tower", "Stainless_Bottleless_Tower", stainless_bottleless_tower),
        ("Compact Enamel Dispenser", "Compact_Enamel_Dispenser", compact_enamel_dispenser),
    )
    for name, asset, model in cooler_styles:
        scene = bpy.data.scenes.new(name)
        bpy.context.window.scene = scene
        model()
        export_mesh(list(scene.objects), asset, WATER_COOLER_PALETTE)
        if model is compact_enamel_dispenser:
            render_icon(scene, asset, size=1.31, target=(0, 0, .57))
        else:
            render_icon(scene, asset, size=1.60, target=(0, 0, .73))
    vending_styles = (
        ("Glass-Front Snack Cabinet", "Glass_Front_Snack_Cabinet", glass_front_snack_cabinet),
        ("Retro Push-Button Vending Machine", "Retro_Push_Button_Vending_Machine", retro_push_button_vending_machine),
        ("Slim Office Vending Cabinet", "Slim_Office_Vending_Cabinet", slim_office_vending_cabinet),
    )
    for name, asset, model in vending_styles:
        scene = bpy.data.scenes.new(name)
        bpy.context.window.scene = scene
        model()
        export_mesh(list(scene.objects), asset, VENDING_PALETTE)
        render_icon(scene, asset, size=1.69, target=(0, 0, .71))
    bpy.context.window.scene = bpy.data.scenes[styles[0][0]]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Lounge Model Drafts.blend"))


if __name__ == "__main__":
    build()
