"""Build the lounge game furniture with Blender 4.2."""

import math
from functools import partial
from pathlib import Path
import sys

import bpy
from mathutils import Vector

SOURCE = Path(__file__).resolve().parent
sys.path.insert(0, str(SOURCE))
sys.dont_write_bytecode = True

from build_lounge_drafts import PACKAGE, MATERIALS, export_mesh, mesh_object, render_icon
from build_lounge_drafts import soft_box, write_palette_maps, write_rgba_png


PALETTE = {
    "Walnut cabinet": ("63422D", 220, 75),
    "Walnut edge": ("946344", 240, 90),
    "Cabinet shadow": ("382B25", 136, 55),
    "Black hardware": ("242729", None, 74),
    "Satin steel": ("B9C2C5", None, 143),
    "Foosball turf": ("417057", None, 38),
    "Field lines": ("D0CC9E", None, 42),
    "Amber team": ("D2A349", None, 80),
    "Blue team": ("557FA1", None, 80),
    "Ivory ball": ("E2DAC1", None, 96),
    "Arcade charcoal": ("20252A", None, 68),
    "Arcade deck": ("2D393B", None, 81),
    "Arcade CRT glass": ("253833", None, 114),
    "Arcade warm trim": ("AD7547", None, 88),
    "Arcade teal": ("74A59C", None, 93),
    "Arcade red": ("C24F43", None, 98),
}

# Alternate palettes keep the same swatch positions for the shared moving parts.
BLUE_FOOSBALL_FINISHES = {
    "Walnut cabinet": ("Blue laminate", ("37689D", 220, 85)),
    "Walnut edge": ("Ivory laminate edge", ("E2DDD0", None, 91)),
    "Cabinet shadow": ("Dark blue cabinet trim", ("233B54", None, 60)),
}
PAINTED_ARCADE_FINISHES = {
    "Arcade charcoal": ("Painted amber shell", ("EDA349", None, 91)),
    "Arcade deck": ("Painted teal fascia", ("285D61", None, 91)),
    "Arcade warm trim": ("Ivory arcade trim", ("F5D9A0", None, 98)),
}


def alternate_palette(base, finishes):
    return dict(finishes.get(name, (name, value)) for name, value in base.items())


BLUE_FOOSBALL_PALETTE = alternate_palette(PALETTE, BLUE_FOOSBALL_FINISHES)
PAINTED_ARCADE_PALETTE = alternate_palette(PALETTE, PAINTED_ARCADE_FINISHES)
ARCADE_DECK_DROP = .150

RECREATION_PALETTE = {
    "Race navy": ("223449", None, 93),
    "Chrome rail": ("CAD4DC", None, 175),
    "Powder white": ("E2E6E5", None, 100),
    "Cobalt enamel": ("3366A3", None, 103),
    "Rink white": ("CBDCE1", None, 99),
    "Rink blue": ("426E9F", None, 72),
    "Rink red": ("B34D4E", None, 72),
    "Dark rubber": ("292D33", None, 55),
    "Gunmetal": ("394856", None, 107),
    "Red jewel": ("CF5449", None, 107),
    "Amber jewel": ("F0BA61", None, 105),
    "Teal jewel": ("61BEAE", None, 105),
    "Cream rubber": ("D8C6A3", None, 64),
}
NEON_PINBALL_FINISHES = {
    "Race navy": ("Night plum cabinet", ("242033", None, 92)),
    "Chrome rail": ("Purple anodized trim", ("504365", None, 134)),
    "Gunmetal": ("Violet hardware", ("49374F", None, 105)),
    "Red jewel": ("Neon pink lens", ("F16BB0", None, 114)),
    "Amber jewel": ("Neon cyan lens", ("5EDFD7", None, 113)),
    "Teal jewel": ("Neon yellow lens", ("E9CF71", None, 111)),
    "Cream rubber": ("Pink flipper rubber", ("AD5A93", None, 70)),
}
BLACK_AIR_HOCKEY_FINISHES = {
    "Race navy": ("Carbon frame", ("252731", None, 104)),
    "Chrome rail": ("Brushed graphite metal", ("646C77", None, 128)),
    "Powder white": ("Graphite rails", ("333843", None, 91)),
    "Cobalt enamel": ("Electric teal", ("42AAA8", None, 89)),
    "Rink white": ("Slate rink", ("566671", None, 112)),
    "Rink blue": ("Teal rink markings", ("83CAC9", None, 65)),
    "Rink red": ("Rose center line", ("D68087", None, 65)),
    "Gunmetal": ("Graphite hardware", ("424855", None, 112)),
}
NEON_PINBALL_PALETTE = alternate_palette(RECREATION_PALETTE, NEON_PINBALL_FINISHES)
BLACK_AIR_HOCKEY_PALETTE = alternate_palette(RECREATION_PALETTE, BLACK_AIR_HOCKEY_FINISHES)


def palette_materials():
    palette = PALETTE | BLUE_FOOSBALL_PALETTE | PAINTED_ARCADE_PALETTE | RECREATION_PALETTE
    palette |= NEON_PINBALL_PALETTE | BLACK_AIR_HOCKEY_PALETTE
    for name, (rgb, _, gloss) in palette.items():
        material = bpy.data.materials.new(name)
        material.diffuse_color = tuple((channel / 255) ** 2.2 for channel in bytes.fromhex(rgb)) + (1,)
        material.use_nodes = True
        shader = material.node_tree.nodes["Principled BSDF"]
        shader.inputs["Base Color"].default_value = material.diffuse_color
        shader.inputs["Roughness"].default_value = 1 - gloss / 255
        if name in ("Satin steel", "Chrome rail", "Purple anodized trim", "Brushed graphite metal"):
            shader.inputs["Metallic"].default_value = .6
        MATERIALS[name] = material


def replace_finishes(parts, finishes):
    for part in parts:
        for index, material in enumerate(part.data.materials):
            if material.name in finishes:
                part.data.materials[index] = MATERIALS[finishes[material.name][0]]


def cylinder(name, x, depth, height, radius, length, finish, *, along_side=False, sides=12):
    rotation = (math.pi / 2, 0, 0) if along_side else (0, 0, 0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=sides, radius=radius, depth=length,
                                        location=(x, -depth, height), rotation=rotation)
    part = bpy.context.object
    part.name = name
    part.data.materials.append(MATERIALS[finish])
    for face in part.data.polygons:
        face.use_smooth = len(face.vertices) == 4
    return part


def mark_ring(name, x, radius, thickness, height, finish):
    vertices = [(x + math.cos(i * math.tau / 24) * r, math.sin(i * math.tau / 24) * r, height)
                for r in (radius, radius - thickness) for i in range(24)]
    faces = [(i, (i + 1) % 24, (i + 1) % 24 + 24, i + 24) for i in range(24)]
    return mesh_object(name, vertices, faces, finish)


def export_part(parts, name, origin=(0, 0, 0), *, palette=PALETTE):
    # Mesh positions are relative to their future in-game animation pivots.
    offset = Vector(origin)
    for part in parts:
        part.location -= offset
    bpy.context.view_layer.update()
    try:
        export_mesh(parts, name, palette)
    finally:
        for part in parts:
            part.location += offset
        bpy.context.view_layer.update()


def foosball_table(*, laminate=False):
    prefix = "Blue_Laminate_Foosball_Table" if laminate else "Walnut_Foosball_Table"
    palette = BLUE_FOOSBALL_PALETTE if laminate else PALETTE
    cabinet = "Blue laminate" if laminate else "Walnut cabinet"
    edge = "Ivory laminate edge" if laminate else "Walnut edge"
    trim = "Dark blue cabinet trim" if laminate else "Cabinet shadow"
    case = [soft_box("Cabinet floor", 0, 0, .704, (1.406, .726, .045), .010, trim)]
    for x in (-.55, .55):
        for depth in (-.270, .270):
            if laminate:
                case.append(soft_box("Square steel tube leg", x, depth, .346, (.063, .064, .655),
                                     .004, "Satin steel"))
            else:
                case.append(soft_box("Splayed walnut leg", x, depth, .346, (.082, .079, .655), .004,
                                     cabinet, lean=math.copysign(6, depth)))
            foot_depth = depth if laminate else depth - math.copysign(.034, depth)
            case.append(soft_box("Leveling foot", x, foot_depth, .016,
                                 (.090, .092, .029), .004, "Black hardware"))
        case.append(soft_box("Leg cross brace", x, 0, .232, (.066, .553, .054), .005,
                             "Satin steel" if laminate else trim))
    if laminate:
        case.append(soft_box("Recessed longitudinal steel stretcher", 0, 0, .231,
                             (1.124, .063, .048), .006, "Satin steel"))
    for depth in (-.354, .354):
        case.append(soft_box("Cabinet side rail", 0, depth, .793, (1.424, .082, .158), .012, cabinet))
        case.append(soft_box("Cabinet sight edge", 0, depth, .859, (1.423, .087, .028), .006, edge))
        case.append(soft_box("Recessed cabinet trim", 0, depth * 1.103, .741,
                             (1.386, .007, .030), .002, trim))
    goals = []
    for sign in (-1, 1):
        x = .671 * sign
        goals.append(soft_box("Goal housing", x, 0, .760, (.093, .655, .128), .009, cabinet))
        goals.append(soft_box("Cabinet end cap", x, 0, .856, (.098, .737, .035), .008, edge))
        goals.append(soft_box("Recessed goal mouth", .621 * sign, 0, .796, (.011, .216, .070), .005, "Black hardware"))
        goals.append(soft_box("Ball return", .719 * sign, 0, .745, (.009, .167, .077), .004, "Black hardware"))
        goals.append(soft_box("Score rail", .681 * sign, 0, .884, (.028, .252, .020), .004, "Satin steel"))
        finish = "Amber team" if sign > 0 else "Blue team"
        for depth in (-.091, -.045, 0, .045, .091):
            goals.append(soft_box("Scoring bead", .681 * sign, depth, .906, (.035, .024, .029), .003, finish))
    export_part(case, prefix, palette=palette)
    export_part(goals, prefix + "_Goals", palette=palette)

    field = [soft_box("Green playfield", 0, 0, .766, (1.247, .633, .020), .004, "Foosball turf")]
    field.append(soft_box("Halfway line", 0, 0, .777, (.009, .588, .001), .0003, "Field lines"))
    field.append(mark_ring("Center circle", 0, .109, .008, .778, "Field lines"))
    for sign in (-1, 1):
        for depth in (-.173, .173):
            field.append(soft_box("Goal box sideline", sign * .529, depth, .778,
                                  (.169, .007, .001), .0003, "Field lines"))
        field.append(soft_box("Goal box line", sign * .446, 0, .778, (.007, .351, .001), .0003, "Field lines"))
    if not laminate:
        export_part(field, prefix + "_Playfield")

    # Local Z is the pitch axis in game. Rod translation and rotation both use that axis.
    rows = ((1, 1), (2, 1), (3, -1), (5, 1), (5, -1), (3, 1), (2, -1), (1, -1))
    for index, (count, handle_side) in enumerate(rows, 1):
        x = (4.5 - index) * .144
        height = .831
        finish = "Amber team" if handle_side > 0 else "Blue team"
        parts = [cylinder("Chromed steel rod", x, 0, height, .008, 1.120, "Satin steel", along_side=True)]
        parts.append(cylinder("Ribbed grip", x, handle_side * .589, height, .020, .143, "Black hardware",
                              along_side=True))
        for ring in (.527, .555, .617, .644):
            parts.append(cylinder("Grip ring", x, handle_side * ring, height, .021, .008, "Black hardware",
                                  along_side=True, sides=8))
        for depth in (-.417, .417):
            parts.append(cylinder("Rod stop", x, depth, height, .016, .015, "Satin steel", along_side=True))
        for player in range(count):
            depth = (player - (count - 1) / 2) * (.128 if count == 5 else .174)
            parts.append(cylinder("Player head", x, depth, .864, .014, .023, finish, sides=8))
            parts.append(soft_box("Player shirt", x, depth, .838, (.026, .036, .033), .004, finish))
            parts.append(soft_box("Player foot", x - .003, depth, .795, (.029, .024, .044), .003, finish))
        if not laminate:
            export_part(parts, f"{prefix}_Rod{index:02}", (x, 0, height))

    location = (.073, -.072, .797)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=6, radius=.017, location=location)
    ball = bpy.context.object
    ball.name = "Ivory foosball"
    ball.data.materials.append(MATERIALS["Ivory ball"])
    for face in ball.data.polygons:
        face.use_smooth = True
    if not laminate:
        export_part([ball], prefix + "_Ball", location)


def make_texture_material(name, texture, roughness, emission=0):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    nodes = material.node_tree.nodes
    shader = nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = roughness
    image = nodes.new("ShaderNodeTexImage")
    image.image = bpy.data.images.load(str(texture))
    image.image.pack()
    material.node_tree.links.new(image.outputs["Color"], shader.inputs["Base Color"])
    if emission > 0:
        material.node_tree.links.new(image.outputs["Color"], shader.inputs["Emission Color"])
        shader.inputs["Emission Strength"].default_value = emission
    MATERIALS[name] = material


def export_textured_surface(name, asset, vertices, faces, uv, finish):
    part = mesh_object(name, vertices, faces, finish)
    layer = part.data.uv_layers.new(name="Artwork")
    for face in part.data.polygons:
        for loop in face.loop_indices:
            layer.data[loop].uv = uv[part.data.loops[loop].vertex_index]

    rows = [f"o {asset}"]
    rows.extend(f"v {-x:.6f} {z:.6f} {-y:.6f}" for x, y, z in vertices)
    rows.extend(f"vt {u:.6f} {v:.6f}" for u, v in uv)
    part.data.calc_loop_triangles()
    for tri in part.data.loop_triangles:
        normal = tri.normal
        rows.append(f"vn {-normal.x:.6f} {normal.z:.6f} {-normal.y:.6f}")
    for index, tri in enumerate(part.data.loop_triangles, 1):
        rows.append("f " + " ".join(f"{v + 1}/{v + 1}/{index}" for v in reversed(tri.vertices)))
    (PACKAGE / "Models" / (asset + ".obj")).write_text("\n".join(rows) + "\n", encoding="utf-8")


def write_texture(path, size, pixel):
    data = bytearray()
    for y in range(size):
        data.append(0)
        for x in range(size):
            data.extend((*pixel(x, y), 255))
    write_rgba_png(path, size, data)


def woodgrain(x, y):
    phase = x * .249 + 1.3 * math.sin(y * .026 + x * .019) + .68 * math.sin(y * .067 + x * .059)
    grain = int(6 * math.sin(phase) - 9 * max(0, math.cos(phase * 2.3 + x * .32)) ** 7)
    bands = int(9 * math.sin(x * .073 + .51 * math.sin(y * .022)))
    return 117 + grain + bands, 77 + grain + bands, 47 + grain + bands


GLYPHS = (
    (6, 9, 16, 29, 19, 13, 2),
    (20, 10, 21, 10, 21, 4, 12),
    (7, 16, 11, 21, 10, 16, 31),
    (12, 18, 6, 24, 9, 13, 3),
    (1, 18, 12, 27, 4, 6, 8),
    (14, 0, 21, 30, 5, 18, 12),
    (16, 0, 15, 17, 14, 5, 18),
    (10, 4, 17, 26, 12, 19, 4),
    (24, 7, 13, 18, 31, 16, 7),
    (4, 31, 6, 18, 15, 5, 24),
)
MARQUEE_PAGE_HEIGHT = 256
MARQUEE_ATLAS_SIZE = 2 * MARQUEE_PAGE_HEIGHT


def glyph_line(destination, signs, center, top, scale, color):
    start = center - ((len(signs) * 7 - 2) * scale) // 2
    for index, sign in enumerate(signs):
        for row, bits in enumerate(GLYPHS[sign]):
            for column in range(5):
                if bits & (16 >> column):
                    for dy in range(scale):
                        for dx in range(scale):
                            destination[(start + (index * 7 + column) * scale + dx,
                                         top + row * scale + dy)] = color


def make_marquee(path):
    woodgrain_letters = {}
    painted_letters = {}
    glyph_line(woodgrain_letters, (0, 3, 1, 8, 6, 7, 2), 96, 26, 3, (250, 206, 122))
    glyph_line(woodgrain_letters, (4, 9, 3, 5, 8, 1), 96, 60, 2, (114, 211, 196))
    glyph_line(painted_letters, (9, 0, 5, 7, 3), 96, 23, 5, (255, 238, 178))
    glyph_line(painted_letters, (2, 8, 1, 6), 96, 64, 2, (139, 241, 214))

    def pixel(x, y):
        x //= 2
        painted = y >= MARQUEE_PAGE_HEIGHT
        y %= MARQUEE_PAGE_HEIGHT
        letters = painted_letters if painted else woodgrain_letters
        if (x, y) in letters:
            return letters[x, y]
        if y in (12, 13, 85, 86):
            return (249, 185, 97) if painted else (191, 100, 60)
        if y < 12 or y > 86:
            return (32, 37, 41)
        if painted:
            inset = min(x, 191 - x)
            stripe = y - inset * .58
            if inset < 27 and 28 < stripe < 56:
                return (214, 98, 84) if stripe > 42 else (78, 175, 173)
            return (47, 51, 82) if y < 59 else (35, 69, 81)
        if (x * 419 + y * 797 + x * y * 271) % 233 == 0:
            return (134, 155, 158)
        if 10 < x < 42 and abs(y - 54 + (x - 26) * .26) < 2:
            return (106, 195, 181)
        if 148 < x < 181 and abs(y - 47 + (x - 166) * .27) < 2:
            return (106, 195, 181)
        return (30, 55, 64)

    write_texture(path, MARQUEE_ATLAS_SIZE, pixel)


def make_arcade_sides(path):
    # The fixed side material has a woodgrain page and a painted page.
    lettering = {}
    glyph_line(lettering, (7, 3, 1), 130, 36, 3, (250, 225, 165))

    def pixel(x, y):
        if y < 128:
            return woodgrain(x // 2, y)
        y -= 128
        if (x, y) in lettering:
            return lettering[x, y]
        if 96 < x < 163 and 28 < y < 59:
            return (42, 88, 95)
        band = y - .27 * (x - 128)
        if 62 < band < 68:
            return (247, 218, 143)
        if 68 <= band < 88:
            return (51, 135, 135)
        if 88 <= band < 93 or 97 < band < 101:
            return (173, 69, 65)
        step = max(0, (y - 61) // 13)
        return (234 - step * 2, 153 - step * 3, 64 - step * 2)

    write_texture(path, 256, pixel)


def arcade_cabinet(*, painted=False):
    prefix = "Bright_Painted_Arcade_Cabinet" if painted else "Woodgrain_CRT_Arcade_Cabinet"
    palette = PAINTED_ARCADE_PALETTE if painted else PALETTE
    shell = "Painted amber shell" if painted else "Arcade charcoal"
    face = "Painted teal fascia" if painted else "Arcade deck"
    trim = "Ivory arcade trim" if painted else "Arcade warm trim"
    drop = ARCADE_DECK_DROP
    profile = ((-.385, .032), (.373, .032), (.375, .751), (.402, .947 - drop), (.402, 1.017 - drop),
               (.253, 1.079 - drop), (.253, 1.079), (.129, 1.529), (.172, 1.585),
               (.172, 1.744), (-.353, 1.744),
               (-.385, 1.678))
    ring_count = len(profile)
    case_vertices = [(x, -depth, height) for x in (-.346, .346) for depth, height in profile]
    edges = [(i + ring_count, (i + 1) % ring_count + ring_count, (i + 1) % ring_count, i)
             for i in range(ring_count)]
    case = [mesh_object("Arcade cabinet shell", case_vertices, edges, shell)]
    case.append(soft_box("Recessed toe plate", 0, .003, .029, (.662, .709, .057), .007, "Black hardware"))
    case.append(soft_box("Lower kick panel", 0, .379, .118, (.624, .028, .145), .010, shell))
    case.append(soft_box("Raised front fascia", 0, .376, .529, (.628, .031, .469), .012, face))
    case.append(soft_box("Coin door", 0, .398, .463, (.194, .017, .199), .007, "Black hardware"))
    for x in (-.046, .046):
        case.append(soft_box("Coin mechanism", x, .411, .497, (.043, .012, .068), .003, "Satin steel"))
        case.append(soft_box("Coin slot", x, .419, .515, (.020, .004, .006), .001, "Black hardware"))
        case.append(soft_box("Coin return", x, .419, .477, (.020, .006, .015), .002, "Arcade red"))
    case.append(soft_box("Control panel", 0, .328, 1.045 - drop, (.626, .168, .039), .008, face, lean=19))
    case.append(soft_box("Front control trim", 0, .413, 1.012 - drop, (.643, .013, .035), .003, trim))
    case.append(soft_box("Lower monitor apron", 0, .252, 1.079 - drop / 2, (.614, .027, drop + .010),
                         .004, "Black hardware"))
    case.append(soft_box("Recessed CRT bezel", 0, .207, 1.301, (.614, .045, .456), .022,
                         "Black hardware", lean=-16))
    frame_width = .672 if painted else .621
    case.append(soft_box("Marquee frame", 0, .177, 1.665, (frame_width, .044, .150), .009, "Black hardware"))
    case.append(soft_box("Speaker grille", 0, .174, 1.548, (.576, .029, .049), .005, "Black hardware"))
    for x in (-.145, -.113, -.081, -.049, -.016, .016, .049, .081, .113, .145):
        case.append(soft_box("Speaker grille slot", x, .190, 1.548, (.013, .006, .019), .001,
                             face if painted else shell))
    if painted:
        case.append(soft_box("Ivory fascia stripe", 0, .394, .711, (.552, .004, .020), .001, trim))
    export_part(case, prefix, palette=palette)

    # The side panels and marquee keep their textured material when styles change.
    sides = [(x, -depth, height) for x in (-.348, .348) for depth, height in profile]
    left = tuple(range(ring_count))
    right = tuple(reversed(range(ring_count, ring_count * 2)))
    page_base = 0 if painted else .5
    uv = [((.405 + y) / .800 if index < ring_count else (.385 - y) / .800, page_base + height / 3.52)
          for index, (_, y, height) in enumerate(sides)]
    side_suffix = "_Sides" if painted else "_Wood"
    export_textured_surface("Arcade side panels", prefix + side_suffix, sides, [left, right], uv, "Arcade side artwork")

    vertices, faces = [], []
    columns, rows = 13, 11
    for row in range(rows):
        v = 2 * row / (rows - 1) - 1
        for col in range(columns):
            u = 2 * col / (columns - 1) - 1
            x = u * .243 * (1 - .064 * abs(v) ** 4)
            h = v * .169 * (1 - .050 * abs(u) ** 4)
            depth = .260 - h * .285 - .011 * (u * u + v * v)
            vertices.append((x, -depth, 1.301 + h))
            if row < rows - 1 and col < columns - 1:
                i = row * columns + col
                faces.append((i, i + 1, i + columns + 1, i + columns))
    crt = mesh_object("Curved CRT glass", vertices, faces, "Arcade CRT glass", smooth=True)
    if not painted:
        export_part([crt], prefix + "_Screen")

    width = .312 if painted else .286
    marquee = [(-width, -.202, 1.606), (width, -.202, 1.606), (width, -.202, 1.722), (-width, -.202, 1.722)]
    offset = MARQUEE_PAGE_HEIGHT if painted else 0
    u_max = 192 / MARQUEE_PAGE_HEIGHT
    v_min, v_max = 1 - (offset + 87) / MARQUEE_ATLAS_SIZE, 1 - (offset + 12) / MARQUEE_ATLAS_SIZE
    uv = [(0, v_min), (u_max, v_min), (u_max, v_max), (0, v_max)]
    export_textured_surface("Fictional arcade marquee", prefix + "_Marquee", marquee, [(0, 1, 2, 3)], uv,
                            "Arcade marquee")

    x, depth, height = -.139, .340, 1.060 - drop
    collar = cylinder("Joystick collar", x, depth, height + .004, .028, .011, "Black hardware")
    if not painted:
        export_part([collar], prefix + "_Joystick_Collar")
    shaft = cylinder("Joystick shaft", x, depth, height + .038, .008, .068, "Satin steel")
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=6, radius=.022,
                                        location=(x, -depth, height + .074))
    knob = bpy.context.object
    knob.name = "Red joystick ball"
    knob.data.materials.append(MATERIALS["Arcade red"])
    for face in knob.data.polygons:
        face.use_smooth = True
    if not painted:
        export_part([shaft, knob], prefix + "_Joystick", (x, -depth, height))

    for index, (x, depth, height, finish) in enumerate((
        (.057, .346, 1.064, "Arcade teal"), (.121, .336, 1.067, "Arcade red"),
        (.184, .325, 1.071, "Amber team"),
    ), 1):
        height -= drop
        button = cylinder("Action button", x, depth, height, .016, .019, finish)
        if not painted:
            export_part([button], f"{prefix}_Button{index:02}", (x, -depth, height))


def space_race_pixels(panel):
    lettering = {}
    if panel == "Backglass":
        glyph_line(lettering, (5, 2, 8, 3, 6, 9, 0), 128, 24, 4, (246, 216, 161))
        glyph_line(lettering, (3, 1, 9, 4, 8), 128, 215, 2, (177, 217, 208))
    elif panel == "Playfield":
        glyph_line(lettering, (2, 8, 3, 6), 128, 194, 3, (246, 221, 162))
    else:
        glyph_line(lettering, (1, 0, 3, 8, 2, 5), 144, 46, 3, (237, 209, 154))

    def pixel(x, y):
        if (x, y) in lettering:
            return lettering[x, y]
        if min(x, 255 - x, y, 255 - y) < 5:
            return (29, 49, 66)
        if min(x, 255 - x, y, 255 - y) < 8:
            return (209, 109, 66)
        stripe = y + .43 * (x - 128)
        if panel == "Side":
            if 119 < stripe < 155 or 161 < stripe < 172:
                return (209, 107, 63)
            if 111 < stripe < 119:
                return (238, 214, 158)
        planet = math.hypot((x - 81) * .93, y - 130)
        if panel == "Backglass" and planet < 34:
            return (213, 120, 76) if (x * .21 + y) % 14 < 8 else (187, 93, 67)
        orbit = math.hypot((x - 128) * .78, (stripe - 137) * 1.84)
        if 84 < orbit < 88 or 53 < orbit < 57:
            return (94, 165, 165)
        # A small rocket with swept fins on the orbit artwork.
        ship_x = x - (159 + (y - 118) * .61)
        if 86 < y < 143 and abs(ship_x) < min(9, (y - 86) / 2 + 1):
            return (236, 218, 174) if 117 < y or abs(ship_x) > 4 else (198, 233, 226)
        if 132 < y < 151 and abs(ship_x) < 20 - .55 * abs(y - 145):
            return (218, 107, 64)
        if 150 <= y < 177 and abs(ship_x) < (177 - y) * .21:
            return (239, 181, 99)
        if (x * 419 + y * 797 + x * y * 271) % 227 == 0:
            return (185, 206, 196)
        level = 13 if panel == "Playfield" else 0
        return (21 + level + y // 28, 47 + level + y // 21, 69 + level + y // 17)

    return pixel


def neon_city_pixels(panel):
    lettering = {}
    if panel == "Backglass":
        glyph_line(lettering, (7, 9, 2, 0, 6, 1), 128, 24, 4, (119, 238, 224))
        glyph_line(lettering, (3, 0, 5, 9), 128, 216, 3, (245, 143, 200))
    else:
        glyph_line(lettering, (9, 6, 7, 0), 128, 197, 3, (246, 158, 204))

    skyline = ((15, 33, 119), (34, 53, 99), (54, 70, 130), (72, 95, 108), (97, 120, 131),
               (123, 138, 94), (140, 159, 123), (161, 190, 109), (193, 208, 126),
               (210, 227, 98), (229, 243, 122))

    def pixel(x, y):
        if (x, y) in lettering:
            return lettering[x, y]
        edge = min(x, 255 - x, y, 255 - y)
        if edge < 5:
            return (26, 22, 43)
        if edge < 8:
            return (100, 187, 199) if y < 128 else (203, 88, 154)
        if 93 < y < 156 and panel != "Side":
            for left, right, top in skyline:
                if left <= x <= right and y >= top:
                    if y == top or x == right:
                        return (112, 65, 147)
                    if (x - left) % 5 in (1, 2) and (y - top) % 8 in (3, 4):
                        return (240, 139, 181) if (x + y) % 3 == 0 else (82, 186, 194)
                    return (31, 26, 57)
        if y < 154 and math.hypot(x - 128, (y - 112) * .92) < 53 and y % 11 < 8:
            return (239 - y // 6, 90 + y // 4, 157 + y // 12)
        if y >= 155:
            if y in (155, 164, 177, 195, 221, 244):
                return (177, 74, 157)
            for lane in (-1.52, -1.0, -.54, .54, 1.0, 1.52):
                if abs(x - 128 - lane * (y - 152)) < 1.6:
                    return (65, 167, 183)
        if (x * 109 + y * 193 + x * y * 17) % 379 == 0:
            return (178, 145, 194)
        return (26 + y // 14, 22 + y // 30, 49 + y // 8)

    return pixel


def pinball_art(path, panel):
    race = space_race_pixels(panel)
    city = neon_city_pixels(panel)
    write_texture(path, 512, lambda x, y: race(x, y // 2) if x < 256 else city(x - 256, y // 2))


def pinball_panel_uv(uv, neon):
    page = .50 if neon else 0
    return [(page + .001 + u * .498, v) for u, v in uv]


def pinball_machine(*, neon=False):
    asset = "Neon_City_Pinball" if neon else "Chrome_Space_Race_Pinball"
    material = RECREATION_PALETTE
    lean = 7
    slope = math.tan(math.radians(lean))

    def playfield_height(depth):
        return .937 - depth * slope

    case = [soft_box("Deep navy cabinet", 0, 0, .798, (.710, 1.314, .244), .014, "Race navy", lean=lean)]
    for x in (-.302, .302):
        for depth in (-.488, .496):
            height = .397 - depth * slope / 2
            case.append(soft_box("Splayed chrome leg", x, depth, height, (.053, .067, 2 * height - .031),
                                 .005, "Chrome rail", lean=math.copysign(4, depth)))
            case.append(cylinder("Leveling glide", x, depth - math.copysign(.024, depth), .015,
                                 .038, .026, "Gunmetal", sides=8))
        case.append(soft_box("Chrome playfield rail", x * 1.131, 0, .952, (.045, 1.319, .044),
                             .007, "Chrome rail", lean=lean))
    case.append(soft_box("Chrome front lockdown bar", 0, .654, .881, (.725, .074, .048),
                         .009, "Chrome rail"))
    case.append(soft_box("Coin-door surround", 0, .672, .793, (.254, .029, .139), .008, "Gunmetal"))
    case.append(soft_box("Coin door", 0, .686, .793, (.214, .008, .107), .005, "Dark rubber"))
    for x in (-.046, .046):
        case.append(soft_box("Coin slot plate", x, .692, .807, (.039, .007, .036), .002, "Chrome rail"))
        case.append(soft_box("Coin slot", x, .697, .813, (.017, .005, .006), .001, "Dark rubber"))
    case.append(cylinder("Plunger housing", .242, .687, .803, .025, .023, "Chrome rail", along_side=True))
    case.append(cylinder("Plunger knob", .242, .722, .803, .018, .051, "Dark rubber", along_side=True))
    for x in (-.372, .372):
        button = cylinder("Side flipper button", x, .524, .858, .017, .020, "Red jewel")
        button.rotation_euler.y = math.pi / 2
        case.append(button)
    if not neon:
        export_part(case, asset, palette=material)

    backbox = [
        soft_box("Backbox cabinet", 0, -.563, 1.399, (.747, .241, .660), .016, "Race navy"),
        soft_box("Chrome backglass frame", 0, -.436, 1.414, (.698, .030, .591), .008, "Chrome rail"),
        soft_box("Recessed glass surround", 0, -.416, 1.413, (.665, .026, .557), .007, "Gunmetal"),
        soft_box("Speaker and score panel", 0, -.394, 1.207, (.636, .029, .119), .005, "Dark rubber"),
    ]
    for side in (-1, 1):
        for i in range(5):
            backbox.append(soft_box("Speaker slot", side * (.200 + i * .020), -.377, 1.206,
                                    (.008, .006, .064), .001, "Gunmetal"))
    if not neon:
        export_part(backbox, asset + "_Backbox", palette=material)

    art = [(-.308, .398, 1.284), (.308, .398, 1.284), (.308, .398, 1.672), (-.308, .398, 1.672)]
    uv = pinball_panel_uv([(0, 0), (1, 0), (1, 1), (0, 1)], neon)
    export_textured_surface("Printed backglass artwork", asset + "_Backglass", art, [(0, 1, 2, 3)],
                            uv, "Pinball backglass artwork")
    field = [(x, -depth, playfield_height(depth))
             for x, depth in ((-.322, .614), (.322, .614), (.322, -.639), (-.322, -.639))]
    export_textured_surface("Printed pinball playfield", asset + "_Playfield", field, [(0, 1, 2, 3)],
                            uv, "Pinball playfield artwork")
    sides = [(x, -depth, playfield_height(depth) + height)
             for x in (-.357, .357) for depth, height in ((.629, -.191), (-.637, -.191),
                                                          (-.637, -.030), (.629, -.030))]
    export_textured_surface("Screen-printed cabinet sides", asset + "_SideArt", sides,
                            [(3, 2, 1, 0), (4, 5, 6, 7)],
                            pinball_panel_uv([(0, 0), (1, 0), (1, 1), (0, 1),
                                              (1, 0), (0, 0), (0, 1), (1, 1)], neon),
                            "Pinball side artwork")

    hardware = []
    lights = []
    for depth, x, color in ((-.254, -.137, "Red jewel"), (-.290, .133, "Teal jewel"),
                            (-.080, .052, "Amber jewel")):
        height = playfield_height(depth)
        hardware.append(cylinder("Pop bumper skirt", x, depth, height + .021, .039, .039, "Chrome rail"))
        lights.append(cylinder("Pop bumper lens", x, depth, height + .048, .035, .017, color))
    for sign in (-1, 1):
        for i in range(3):
            depth = .188 + i * .083
            lights.append(cylinder("Lane insert", sign * (.199 - i * .023), depth,
                                   playfield_height(depth) + .008, .015, .008, "Amber jewel", sides=8))
        for depth in (-.055, .116):
            hardware.append(soft_box("Chrome side guide", .272 * sign, depth, playfield_height(depth) + .024,
                                     (.016, .149, .025), .004, "Chrome rail", lean=lean))
        flipper = soft_box("Flipper", .092 * sign, .436, playfield_height(.436) + .025,
                           (.116, .035, .027), .008, "Cream rubber")
        flipper.rotation_euler.z = sign * .34
        hardware.append(flipper)
    for x in (-.101, -.051, 0, .051, .101):
        hardware.append(soft_box("Drop target", x, -.460, playfield_height(-.460) + .025,
                                 (.024, .023, .052), .003, "Powder white"))
    if neon:
        for x in (-.346, .346):
            lights.append(soft_box("Colored rail inlay", x, .020, .976, (.010, .955, .004),
                                   .001, "Amber jewel", lean=lean))
        lights.append(soft_box("Pink lockdown bar inlay", 0, .655, .906, (.462, .010, .004),
                               .001, "Red jewel"))
    else:
        export_part(hardware, asset + "_Hardware", palette=material)
    export_part(lights, asset + "_Lamps", palette=material)

    score = [soft_box("Dark score window", 0, -.374, 1.208, (.304, .015, .068), .005, "Race navy")]
    for x in (-.097, -.064, -.032, .032, .064, .097):
        score.append(soft_box("Score standby segments", x, -.364, 1.206, (.018, .004, .006),
                              .001, "Amber jewel"))
    if neon:
        replace_finishes(case + backbox + hardware + lights + score, NEON_PINBALL_FINISHES)
    else:
        export_part(score, asset + "_Score", palette=material)


def air_hockey_table():
    asset = "White_Blue_Air_Hockey_Table"
    material = RECREATION_PALETTE
    base = [soft_box("Blue lower cabinet", 0, 0, .731, (.969, 1.907, .158), .017, "Cobalt enamel")]
    for x in (-.360, .360):
        for depth in (-.661, .661):
            base.append(soft_box("Powder-coated leg", x, depth, .333, (.102, .110, .629), .010,
                                 "Powder white", lean=math.copysign(4, depth)))
            base.append(cylinder("Dark leveling foot", x, depth - math.copysign(.020, depth), .016, .061,
                                 .029, "Dark rubber"))
    base.append(soft_box("Recessed center stretcher", 0, 0, .270, (.079, 1.340, .078), .006, "Cobalt enamel"))
    for depth in (-.655, .655):
        base.append(soft_box("Leg crossbar", 0, depth, .270, (.730, .074, .074), .006, "Cobalt enamel"))
    export_part(base, asset, palette=material)

    rim = []
    for x in (-.464, .464):
        rim.append(soft_box("White side rail", x, 0, .824, (.093, 1.936, .107), .016, "Powder white"))
        rim.append(soft_box("Blue bumper strip", x * .907, 0, .829, (.013, 1.842, .030), .004, "Cobalt enamel"))
    for sign in (-1, 1):
        depth = sign * .946
        rim.append(soft_box("Wide rounded goal end", 0, depth, .825, (.918, .090, .112),
                            .016, "Powder white"))
        rim.append(soft_box("Recessed black goal", 0, sign * .897, .819, (.294, .022, .045),
                            .006, "Dark rubber"))
        rim.append(soft_box("Blue puck return surround", 0, sign * .984, .750, (.290, .019, .079),
                            .005, "Cobalt enamel"))
        rim.append(soft_box("Puck return opening", 0, sign * .995, .749, (.223, .010, .038),
                            .003, "Dark rubber"))
    export_part(rim, asset + "_Rails", palette=material)

    export_part(air_hockey_rink(), asset + "_Rink", palette=material)

    frame = []
    for x in (-.468, .468):
        frame.append(soft_box("Blue scoreboard riser", x, .032, 1.116, (.063, .062, .515), .006, "Cobalt enamel"))
        frame.append(soft_box("Chrome post cap", x, .032, 1.367, (.068, .067, .021), .004, "Chrome rail"))
    frame.append(soft_box("Overhead scoreboard crossbar", 0, .032, 1.375, (.979, .061, .061),
                          .009, "Powder white"))
    frame.append(soft_box("Rounded blue score housing", 0, .032, 1.392, (.378, .174, .129),
                          .012, "Cobalt enamel"))
    export_part(frame, asset + "_ScoreHousing", palette=material)

    for sign, name in ((1, "Near"), (-1, "Far")):
        depth = .032 + sign * .091
        display = [soft_box("Dark score face", 0, depth, 1.393, (.334, .020, .088), .008, "Dark rubber")]
        for x, color in ((-.093, "Amber jewel"), (.093, "Teal jewel")):
            display.append(soft_box("Standby segments", x, depth + sign * .012, 1.397,
                                    (.039, .005, .007), .001, color))
        export_part(display, asset + "_Score" + name, (0, -depth, 1.393), palette=material)

    for suffix, parts, origin in air_hockey_playing_parts():
        export_part(parts, asset + suffix, origin, palette=material)


def air_hockey_rink():
    field = [
        soft_box("Rink surface", 0, 0, .803, (.845, 1.826, .020), .004, "Rink white"),
        soft_box("Halfway line", 0, 0, .814, (.822, .013, .002), .0004, "Rink red"),
        mark_ring("Face-off circle", 0, .153, .011, .815, "Rink blue"),
    ]
    for sign in (-1, 1):
        field.append(soft_box("Zone line", 0, sign * .566, .814, (.820, .010, .002), .0004, "Rink blue"))
        for x in (-.160, .160):
            field.append(soft_box("Goal crease side", x, sign * .818, .815, (.011, .134, .002),
                                  .0004, "Rink blue"))
        field.append(soft_box("Goal crease front", 0, sign * .753, .815, (.329, .012, .002),
                              .0004, "Rink blue"))
    return field


def air_hockey_playing_parts():
    for sign, name, finish in ((1, "Near", "Cobalt enamel"), (-1, "Far", "Red jewel")):
        x, depth, height = -.082 * sign, sign * .646, .814
        mallet = [cylinder("Mallet base", x, depth, height + .011, .060, .020, finish)]
        mallet.append(cylinder("Mallet grip", x, depth, height + .035, .027, .043, finish))
        yield "_Mallet" + name, mallet, (x, -depth, height)
    puck = cylinder("Black puck", .138, .230, .825, .024, .018, "Dark rubber")
    yield "_Puck", [puck], (.138, -.230, .825)


def low_black_air_hockey_table():
    asset = "Low_Black_Air_Hockey_Table"
    palette = BLACK_AIR_HOCKEY_PALETTE
    case = [
        soft_box("Low carbon apron", 0, 0, .739, (.969, 1.909, .132), .019, "Carbon frame"),
        soft_box("Recessed cabinet underside", 0, 0, .664, (.839, 1.717, .080), .011, "Graphite rails"),
    ]
    for side in (-1, 1):
        depth = side * .634
        for x in (-.346, .346):
            case.append(soft_box("Splayed graphite post", x, depth, .324, (.119, .098, .612),
                                 .010, "Carbon frame", lean=side * 10))
            case.append(soft_box("Brushed metal foot", x, depth - side * .051, .023,
                                 (.136, .155, .039), .009, "Brushed graphite metal"))
        case.append(soft_box("Graphite cross support", 0, depth - side * .025, .260,
                             (.721, .074, .078), .008, "Graphite hardware"))
        case.append(soft_box("Fine teal apron inlay", side * .484, 0, .742,
                             (.003, 1.535, .013), .001, "Electric teal"))
    export_part(case, asset, palette=palette)

    rim = []
    bezels = []
    for x in (-.463, .463):
        rim.append(soft_box("Graphite side rail", x, 0, .824, (.095, 1.936, .107),
                            .012, "Graphite rails"))
        rim.append(soft_box("Teal bumper strip", x * .905, 0, .828, (.012, 1.818, .019),
                            .003, "Electric teal"))
    for sign, name in ((1, "Near"), (-1, "Far")):
        end = sign * .944
        x = sign * .233
        rim.append(soft_box("Lower goal rail", 0, end, .805, (.914, .092, .078),
                            .010, "Graphite rails"))
        rim.append(soft_box("Recessed goal mouth", 0, sign * .896, .818, (.292, .022, .049),
                            .005, "Dark rubber"))
        rim.append(soft_box("Puck return surround", 0, sign * .984, .746,
                            (.282, .019, .063), .005, "Graphite hardware"))
        rim.append(soft_box("Puck return opening", 0, sign * .995, .746,
                            (.220, .010, .035), .003, "Dark rubber"))
        for left, right in ((-.452, x - .121), (x + .121, .452)):
            rim.append(soft_box("Top rail beside recessed display", (left + right) / 2, end, .861,
                                (right - left, .091, .040), .005, "Graphite rails"))
        for offset in (-.039, .039):
            bezels.append(soft_box("Inset score rim", x, end + offset, .861, (.243, .012, .040),
                                    .003, "Graphite hardware"))
        for offset in (-.115, .115):
            bezels.append(soft_box("Inset score side", x + offset, end, .861, (.016, .066, .039),
                                    .003, "Graphite hardware"))

        display = [soft_box("Recessed display glass", x, end, .870, (.213, .063, .008),
                             .003, "Dark rubber")]
        for offset, color in ((-.059, "Amber jewel"), (.059, "Teal jewel")):
            for gap in (-.022, 0, .022):
                display.append(soft_box("Score standby segment", x + offset + gap, end, .875,
                                        (.014, .008, .003), .0005, color))
        # The display stays a distinct renderer while sharing the overhead style's transform.
        original_depth = .032 + sign * .091
        export_part(display, asset + "_Score" + name, (0, -original_depth, 1.393), palette=palette)
    export_part(rim, asset + "_Rails", palette=palette)
    export_part(bezels, asset + "_ScoreHousing", palette=palette)

    replace_finishes(air_hockey_rink(), BLACK_AIR_HOCKEY_FINISHES)
    for _, parts, _ in air_hockey_playing_parts():
        replace_finishes(parts, BLACK_AIR_HOCKEY_FINISHES)


def rebuild_arcade():
    draft = SOURCE / "Lounge Game Drafts.blend"
    bpy.ops.wm.open_mainfile(filepath=str(draft))
    bpy.context.preferences.filepaths.save_version = 0
    MATERIALS.update({material.name: material for material in bpy.data.materials})
    original_scene = bpy.context.window.scene
    for painted, title, asset in (
        (False, "Woodgrain CRT Arcade Cabinet", "Woodgrain_CRT_Arcade_Cabinet"),
        (True, "Bright Painted Arcade Cabinet", "Bright_Painted_Arcade_Cabinet"),
    ):
        scene = bpy.data.scenes[title]
        bpy.context.window.scene = scene
        for obj in list(scene.objects):
            if obj.type == "MESH":
                bpy.data.objects.remove(obj, do_unlink=True)
        arcade_cabinet(painted=painted)
        scene.render.filepath = str(PACKAGE / "Icons" / (asset + ".png"))
        bpy.ops.render.render(write_still=True)
        scene.render.filepath = "//../Furniture/Enterprise Edition Lounges/Icons/" + asset + ".png"
    bpy.context.window.scene = original_scene
    bpy.ops.wm.save_as_mainfile(filepath=str(draft))


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    palette_materials()
    maps = PACKAGE / "Textures"
    write_palette_maps(maps, "LoungeGames", PALETTE)
    write_palette_maps(maps, "LoungeFoosballLaminate", BLUE_FOOSBALL_PALETTE)
    write_palette_maps(maps, "LoungePaintedArcade", PAINTED_ARCADE_PALETTE)
    write_palette_maps(maps, "LoungeRecreation", RECREATION_PALETTE)
    write_palette_maps(maps, "LoungeNeonPinball", NEON_PINBALL_PALETTE)
    write_palette_maps(maps, "LoungeBlackAirHockey", BLACK_AIR_HOCKEY_PALETTE)
    wood = maps / "ArcadeWoodgrain.png"
    marquee = maps / "RedshiftSalvageMarquee.png"
    make_arcade_sides(wood)
    make_marquee(marquee)
    make_texture_material("Arcade side artwork", wood, .63)
    make_texture_material("Arcade marquee", marquee, .53, emission=.16)
    for panel, finish, roughness in (
        ("Backglass", "Pinball backglass artwork", .37),
        ("Playfield", "Pinball playfield artwork", .42),
        ("Side", "Pinball side artwork", .55),
    ):
        path = maps / f"SpaceRacePinball{panel}.png"
        pinball_art(path, panel)
        make_texture_material(finish, path, roughness)

    for name, asset, model, size, target in (
        ("Walnut Foosball Table", "Walnut_Foosball_Table", foosball_table, 1.89, (0, 0, .47)),
        ("Blue Laminate Foosball Table", "Blue_Laminate_Foosball_Table",
         partial(foosball_table, laminate=True), 1.89, (0, 0, .47)),
        ("Woodgrain CRT Arcade Cabinet", "Woodgrain_CRT_Arcade_Cabinet", arcade_cabinet, 1.94, (0, 0, .92)),
        ("Bright Painted Arcade Cabinet", "Bright_Painted_Arcade_Cabinet",
         partial(arcade_cabinet, painted=True), 1.94, (0, 0, .92)),
        ("Chrome Space-Race Pinball", "Chrome_Space_Race_Pinball", pinball_machine, 2.10, (0, 0, .89)),
        ("Neon City Pinball", "Neon_City_Pinball", partial(pinball_machine, neon=True),
         2.10, (0, 0, .89)),
        ("White-and-Blue Air Hockey", "White_Blue_Air_Hockey_Table", air_hockey_table, 2.20, (0, 0, .65)),
        ("Low Black Air Hockey Table", "Low_Black_Air_Hockey_Table", low_black_air_hockey_table,
         2.00, (0, 0, .43)),
    ):
        scene = bpy.data.scenes.new(name)
        bpy.context.window.scene = scene
        model()
        render_icon(scene, asset, size=size, target=target)
        scene.render.filepath = "//../Furniture/Enterprise Edition Lounges/Icons/" + asset + ".png"

    bpy.context.window.scene = bpy.data.scenes["Walnut Foosball Table"]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Lounge Game Drafts.blend"))


if __name__ == "__main__":
    if "--" in sys.argv and "--arcade-only" in sys.argv[sys.argv.index("--") + 1:]:
        rebuild_arcade()
    else:
        build()
