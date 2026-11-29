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
}
MATERIALS = {}
HINGE = Vector((-.33661, -.15230, 0))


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


def fridge_cabinet():
    # Each front-facing ring defines the shell, reveal, liner, and rear wall of the cavity.
    profiles = [
        (.620, 1.410, .055, .776, -.432),
        (.652, 1.455, .060, .780, -.403),
        (.652, 1.455, .060, .780, .108),
        (.626, 1.425, .052, .780, .135),
        (.568, 1.334, .038, .780, .135),
        (.538, 1.301, .032, .780, .111),
        (.522, 1.280, .029, .780, -.349),
    ]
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
    for name in ("Mint enamel", "Porcelain liner", "Interior shadow"):
        mesh.materials.append(MATERIALS[name])
    for face in mesh.polygons:
        face.material_index = 2 if face.index == len(faces) - 1 else int(face.index > 4 * count)
        face.use_smooth = 0 < face.index <= 3 * count
    cabinet.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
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
        box("Chrome pull mount", .209, .217, height, .065, .046, .052, .009, "Chrome", 2)
    box("Vertical chrome pull", .209, .241, 1.079, .045, .033, .257, .014, "Chrome", 3)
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
    fridge = bpy.context.scene
    fridge.name = "Rounded Enamel Fridge"
    fridge_cabinet()
    body_parts = set(fridge.objects)
    export(list(fridge.objects), "Rounded_Enamel_Fridge_Cabinet")
    fridge_door()
    export([obj for obj in fridge.objects if obj not in body_parts], "Rounded_Enamel_Fridge_Door", HINGE)
    render_icon(fridge, "Rounded_Enamel_Fridge", (0, .095, .76), 1.77)
    stove = bpy.data.scenes.new("Stainless Commercial Electric Range")
    bpy.context.window.scene = stove
    commercial_range()
    burners = [obj for obj in stove.objects if obj.name.startswith(("Burner bezel", "Cast electric hotplate"))]
    export(burners, "Stainless_Range_Burners")
    export([obj for obj in stove.objects if obj not in burners], "Stainless_Range_Body")
    render_icon(stove, "Stainless_Commercial_Electric_Range", (0, .1, .49), 1.38)
    bpy.context.window.scene = fridge
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Kitchen Model Drafts.blend"))


if __name__ == "__main__":
    build()
