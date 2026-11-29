import math
import struct
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def read_positions(stream, expected=None):
    count, = struct.unpack("<I", stream.read(4))
    if expected is not None and count != expected:
        raise ValueError(f"Expected {expected} vertices, found {count}")
    positions = [Vector((-x, -z, y)) for x, y, z in struct.iter_unpack("<3f", stream.read(count * 12))]
    if len(positions) != count or not all(math.isfinite(v) for p in positions for v in p):
        raise ValueError("Incomplete or nonfinite mesh capture")
    return positions


def read_triangles(stream, vertex_count):
    count, = struct.unpack("<I", stream.read(4))
    triangles = [(a, c, b) for a, b, c in struct.iter_unpack("<3I", stream.read(count * 4))]
    if len(triangles) * 3 != count or not all(i < vertex_count for face in triangles for i in face):
        raise ValueError("Invalid alternate head triangles")
    return triangles


def clearances(head, triangles, beard):
    surface = BVHTree.FromPolygons(head, triangles, all_triangles=True)
    depth = []
    for triangle in beard_triangles:
        a, b, c = (beard[index] for index in triangle)
        # Sample the face interior as well as its boundaries. The inset rim is excluded.
        for i in range(6):
            for j in range(6 - i):
                point = (a * i + b * j + c * (5 - i - j)) / 5
                closest, normal, _, _ = surface.find_nearest(point)
                depth.append((point - closest).dot(normal) * 1000)
    return depth


arguments = sys.argv[sys.argv.index("--") + 1:]
output = Path(arguments[0])
mode = arguments[1] if len(arguments) > 1 else "founder"
source_head = bpy.data.meshes["Vanilla neutral masculine head"]
head_triangles = [tuple(face.vertices) for face in source_head.polygons]
source_beard = bpy.data.objects["Close-cropped beard"].data
source_beard.calc_loop_triangles()
beard_triangles = [tuple(face.vertices) for face in source_beard.loop_triangles if face.polygon_index < 1020]

if mode == "office":
    captures = sorted(output.glob("*-geometry.bin"))
    expected = {"walk", "walk-stride", "reloaded-as-opened"}
    expected.update(f"{stage}-{zoom}" for stage in ("save", "reload")
                    for zoom in ("close", "office", "back-to-close"))
    if {capture.stem.removesuffix("-geometry") for capture in captures} != expected:
        raise RuntimeError("Missing or unexpected office actor captures")
elif mode == "founder":
    captures = sorted((output / "geometry").glob("*.bin"))
    if len(captures) != 22:
        raise RuntimeError(f"Expected 22 captures, found {len(captures)}")
else:
    raise ValueError(f"Unknown geometry capture mode: {mode}")

lines = [f"Founder beard fit ({mode}) from live geometry, in game units scaled to mm",
         "Case                         Min   Max   Samples below -0.15 mm", ""]
failed = []
beards = {}
for capture in captures:
    label = capture.stem.removesuffix("-geometry") if mode == "office" else capture.stem
    alternate = mode == "office" and label.endswith("-office")
    with capture.open("rb") as stream:
        head = read_positions(stream, None if alternate else len(source_head.vertices))
        beard = read_positions(stream, len(source_beard.vertices))
        triangles = read_triangles(stream, len(head)) if alternate else head_triangles
        if stream.read(1):
            raise ValueError("Unexpected trailing capture data")
    beards[label] = beard
    if any(max(p[axis] for p in beard) - min(p[axis] for p in beard) < .01 for axis in range(3)):
        failed.append(f"{label} collapsed beard mesh")
    depth = clearances(head, triangles, beard)
    if min(depth) < -.15:
        failed.append(label)
    lines.append(f"{label:27} {min(depth):5.2f} {max(depth):5.2f} "
                 f"{sum(value < -.15 for value in depth):6}/{len(depth)}")

if mode == "office":
    lines.extend(["", "Maximum beard vertex movement, in mm"])
    for before, after in (("save-close", "reload-close"), ("save-office", "reload-office"),
                          ("save-close", "save-back-to-close"), ("reload-close", "reload-back-to-close"),
                          ("walk", "walk-stride")):
        movement = max((a - b).length for a, b in zip(beards[before], beards[after])) * 1000
        lines.append(f"{before:21} to {after:21} {movement:7.3f}")
        if (before == "walk" and movement < 1) or (before != "walk" and movement > .15):
            failed.append(f"{before} to {after}")

result = "\n".join(lines) + "\n"
(output / "fit-results.txt").write_text(result, encoding="utf-8")
print(result)
if failed:
    raise RuntimeError("Geometry check failed: " + ", ".join(failed))
