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
MATERIALS = {}


def create_materials():
    def linear(value):
        scale = value / 255
        return scale / 12.92 if scale <= .04045 else ((scale + .055) / 1.055) ** 2.4

    for name, (rgb, _, gloss) in (PALETTE | WOVEN_PALETTE | LEATHER_PALETTE).items():
        material = bpy.data.materials.new(name)
        material.diffuse_color = tuple(map(linear, bytes.fromhex(rgb))) + (1,)
        material.use_nodes = True
        shader = material.node_tree.nodes["Principled BSDF"]
        shader.inputs["Base Color"].default_value = material.diffuse_color
        shader.inputs["Roughness"].default_value = 1 - gloss / 255
        if name == "Polished chrome":
            shader.inputs["Metallic"].default_value = .75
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
            for vertex in mesh.vertices:
                x, y, z = matrix @ vertex.co
                vertices.append(f"v {-x:.6f} {z:.6f} {-y:.6f}")
                nx, ny, nz = (normal_matrix @ vertex.normal).normalized()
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


def render_icon(scene, asset):
    target = Vector((0, 0, .40))
    camera = bpy.data.objects.new("Icon camera", bpy.data.cameras.new("Icon camera"))
    scene.collection.objects.link(camera)
    camera.location = (1.55, -3.7, 2.08)
    camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 2.18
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


def write_palette_maps(directory, name, palette):
    write_png(directory / f"{name}.png", [bytes((paint, 0, 0, 255)) if paint else bytes.fromhex(rgb) + b"\xff"
                                       for rgb, paint, _ in palette.values()])
    write_png(directory / f"{name}Extra.png",
              [bytes((gloss, 0, 255 if paint else 0, 255)) for _, paint, gloss in palette.values()])


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    for name in ("Models", "Textures", "Icons"):
        (PACKAGE / name).mkdir(parents=True, exist_ok=True)
    create_materials()
    maps = PACKAGE / "Textures"
    write_palette_maps(maps, "LoungeUpholstery", PALETTE)
    write_palette_maps(maps, "LoungeLeather", LEATHER_PALETTE)
    write_woven_maps(maps)
    styles = (
        ("Tufted Fabric Sofa", "Tufted_Fabric_Sofa", tufted_sofa, PALETTE),
        ("Mid-Century Wood-Frame Sofa", "Mid_Century_Wood_Frame_Sofa", wood_frame_sofa, PALETTE),
        ("Square-Arm Woven Sofa", "Square_Arm_Woven_Sofa", square_arm_sofa, WOVEN_PALETTE),
        ("Deep-Button Club Sofa", "Deep_Button_Club_Sofa", deep_button_club_sofa, LEATHER_PALETTE),
        ("Chrome-Frame Ribbed Leather Sofa", "Chrome_Frame_Ribbed_Leather_Sofa", chrome_ribbed_sofa, LEATHER_PALETTE),
        ("Saddle-Stitched Leather Sofa", "Saddle_Stitched_Leather_Sofa", saddle_stitched_sofa, LEATHER_PALETTE),
    )
    for name, asset, model, palette in styles:
        scene = bpy.data.scenes.new(name)
        bpy.context.window.scene = scene
        model()
        export_mesh(list(scene.objects), asset, palette, woven=palette is WOVEN_PALETTE)
        render_icon(scene, asset)
    bpy.context.window.scene = bpy.data.scenes[styles[0][0]]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Lounge Model Drafts.blend"))


if __name__ == "__main__":
    build()
