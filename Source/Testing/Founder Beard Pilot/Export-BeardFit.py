import struct
import sys
from pathlib import Path

import bpy
from mathutils.bvhtree import BVHTree


beard = bpy.data.objects["Close-cropped beard"].data
head = bpy.data.meshes["Vanilla neutral masculine head"]
head_vertices = [vertex.co.copy() for vertex in head.vertices]
head_triangles = [tuple(face.vertices) for face in head.polygons]
assert all(len(face) == 3 for face in head_triangles)
surface = BVHTree.FromPolygons(head_vertices, head_triangles, all_triangles=True)
beard.calc_loop_triangles()


def anchor(point):
    _, _, index, _ = surface.find_nearest(point)
    a, b, c = head_triangles[index]
    first, second, third = (head_vertices[i] for i in (a, b, c))
    u, v = second - first, third - first
    offset = point - first
    uu, uv, vv = u.dot(u), u.dot(v), v.dot(v)
    denominator = uu * vv - uv * uv
    assert denominator > 1e-21
    along_u = (vv * offset.dot(u) - uv * offset.dot(v)) / denominator
    along_v = (uu * offset.dot(v) - uv * offset.dot(u)) / denominator
    length = (uu + vv) ** 0.5
    normal = u.cross(v).normalized()
    return a, b, c, along_u, along_v, offset.dot(normal) / length


def topology_hash(indices):
    value = 2166136261
    for index in indices:
        value = ((value ^ index) * 16777619) & 0xFFFFFFFF
    return value


target = Path(sys.argv[sys.argv.index("--") + 1])
target.mkdir(parents=True, exist_ok=True)
triangles = [tuple(triangle.vertices) for triangle in beard.loop_triangles]
outer_count = sum(triangle.polygon_index < 1020 for triangle in beard.loop_triangles)
assert outer_count == 2040 and len(beard.vertices) == 1252
expected_head_order = [index for a, b, c in head_triangles for index in (a, c, b)]

with (target / "close-cropped-beard.bin").open("wb") as output:
    output.write(struct.pack("<4s5I", b"EEB1", len(head_vertices), topology_hash(expected_head_order),
                             len(beard.vertices), len(triangles), outer_count))
    for vertex in beard.vertices:
        output.write(struct.pack("<3I3f", *anchor(vertex.co)))
    for a, b, c in triangles:
        output.write(struct.pack("<3I", a, c, b))

# The icon is rendered directly from the original mesh in frontal projection.
icon_size = 96
pixels = [0.0] * (icon_size * icon_size * 4)
beard_surface = BVHTree.FromPolygons([v.co for v in beard.vertices], triangles,
                                    all_triangles=True)
for row in range(icon_size):
    z = 1.094 + row / (icon_size - 1) * .125
    for column in range(icon_size):
        x = -.076 + column / (icon_size - 1) * .152
        position, normal, _, _ = beard_surface.ray_cast((x, -.3, z), (0, 1, 0), .5)
        if position is None:
            continue
        brightness = .42 + .30 * max(0, -normal.y) + .17 * max(0, normal.z)
        offset = (row * icon_size + column) * 4
        pixels[offset:offset + 4] = [brightness * .66, brightness * .50, brightness * .36, 1]

icon = bpy.data.images.new("Close-cropped beard icon", width=icon_size, height=icon_size, alpha=True)
icon.pixels.foreach_set(pixels)
icon.filepath_raw = str(target / "close-cropped-beard.png")
icon.file_format = "PNG"
icon.save()
print(f"Exported {len(beard.vertices)} beard vertices and {len(triangles)} triangles.")
