"""Build the office acoustic panel models and icons in Blender 4.2."""

from math import cos, sin, tau
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.path.insert(0, str(SOURCE))
sys.dont_write_bytecode = True

import build_office_drafts as drafts
from sync_furniture_meshes import PACKAGE, game_obj


PALETTE = {
    "Oak": ("B58C5E", .72, 0),
    "Oak shadow": ("9D7951", .75, 0),
    "Charcoal felt": ("3A4244", .95, 0),
    "Felt edge": ("283234", .94, 0),
    "Blue-green fabric": ("577C79", .89, 0),
    "Oat fabric": ("AC9F8C", .91, 0),
    "Piping": ("464F4C", .9, 0),
    "Neutral stage": ("A7AFB1", .82, 0),
    "Satin steel": ("8C9CA4", .56, 0),
    "Steel perforation edge": ("617076", .69, 0),
    "Steel backing felt": ("283237", .95, 0),
    "Cork face": ("BA8C59", .9, 0),
    "Cork edge": ("9A7249", .91, 0),
    "Cork grain": ("9D784E", .92, 0),
    "Hex felt": ("485B55", .95, 0),
}
PAINT = {
    "Oak": "FF0000",
    "Oak shadow": "DC0000",
    "Charcoal felt": "00FF00",
    "Blue-green fabric": "FF0000",
    "Oat fabric": "00FF00",
    "Satin steel": "FF0000",
    "Steel perforation edge": "AE0000",
    "Steel backing felt": "00FF00",
    "Cork face": "FF0000",
    "Cork edge": "D20000",
    "Cork grain": "DB0000",
    "Hex felt": "00FF00",
}


def build_slatted_felt_tile(group):
    drafts.box(group, "Recessed mounting plate", (0, -.105, 0),
               (.463, .020, .472), "Felt edge", .004)
    backing = drafts.box(group, "Wrapped felt backing", (0, -.121, 0),
                         (.482, .025, .490), "Charcoal felt", .009)
    backing.modifiers[0].segments = 3
    for index in range(9):
        drafts.box(group, "Radiused oak slat", ((index - 4) * .051, -.136, 0),
                   (.028, .018, .444), "Oak shadow" if index in (2, 6) else "Oak", .003)


def contour(points, depth, scale=1):
    center = sum(points, Vector((0, 0))) / len(points)
    return [(x, depth, z) for x, z in (center.lerp(point, scale) for point in points)]


def build_perforated_steel_tile(group):
    drafts.box(group, "Folded steel cassette", (0, -.107, 0),
               (.463, .024, .476), "Steel perforation edge", .005)
    drafts.box(group, "Recessed felt behind perforations", (0, -.121, 0),
               (.442, .012, .457), "Steel backing felt", .004)
    pitch = .043
    grid_half = pitch * 4.5
    width, height = .482, .490
    for side in (-1, 1):
        drafts.box(group, "Folded side margin", (side * (width / 2 + grid_half) / 2, -.132, 0),
                   (width / 2 - grid_half, .026, height), "Satin steel", .003)
        drafts.box(group, "Folded end margin", (0, -.132, side * (height / 2 + grid_half) / 2),
                   (2 * grid_half, .026, height / 2 - grid_half), "Satin steel")

    sides = 8
    directions = [(cos(tau * i / sides), sin(tau * i / sides)) for i in range(sides)]
    vertices, faces, bore_faces = [], [], []
    for row in range(-4, 5):
        for column in range(-4, 5):
            start = len(vertices)
            center_x, center_z = column * pitch, row * pitch
            for radius, depth in ((None, -.145), (.011, -.145), (.009, -.141), (.009, -.135)):
                for x, z in directions:
                    distance = pitch / 2 / max(abs(x), abs(z)) if radius is None else radius
                    vertices.append((center_x + x * distance, depth, center_z + z * distance))
            for layer in range(3):
                inner = start + (layer + 1) * sides
                outer = start + layer * sides
                for i in range(sides):
                    following = (i + 1) % sides
                    if layer:
                        bore_faces.append(len(faces))
                    faces.append((outer + i, outer + following, inner + following, inner + i))
    face = drafts.mesh_object(group, "Punched steel face", vertices, faces, "Satin steel")
    face.data.materials.append(drafts.MATERIALS["Steel perforation edge"])
    for index in bore_faces:
        face.data.polygons[index].material_index = 1


def build_stepped_cork_hex(group):
    radius = .200
    outline = tuple(Vector((radius * sin(tau * i / 6), -radius * cos(tau * i / 6))) for i in range(6))
    cork = drafts.loft(group, "Stepped cork surround", [
        contour(outline, -.095, .92),
        contour(outline, -.105),
        contour(outline, -.127),
        contour(outline, -.144, .965),
        contour(outline, -.144, .785),
        contour(outline, -.127, .74),
    ], "Cork face", cap_end=False)
    cork.data.materials.append(drafts.MATERIALS["Cork edge"])
    for polygon in cork.data.polygons[-6:]:
        polygon.material_index = 1

    drafts.loft(group, "Recessed upholstered hexagon", [
        contour(outline, -.119, .78),
        contour(outline, -.128, .752),
        contour(outline, -.132, .709),
    ], "Hex felt")

    rng = Random(19)
    flecks, faces = [], []
    for i, start in enumerate(outline):
        end = outline[(i + 1) % len(outline)]
        for _ in range(12):
            point = start.lerp(end, rng.uniform(.07, .93)) * rng.uniform(.82, .94)
            span = rng.uniform(.0010, .0026)
            start_index = len(flecks)
            flecks.extend((point.x + span * x, -.1443, point.y + span * z) for x, z in
                          ((-1, -.4), (.75, -.6), (.3, .8)))
            faces.append((start_index, start_index + 1, start_index + 2))
    drafts.mesh_object(group, "Cork flecks", flecks, faces, "Cork grain")


def build_seamed_fabric_diamond(group):
    bottom, right, top, left = (Vector(point) for point in
                               ((0, -.374), (.355, 0), (0, .374), (-.355, 0)))
    outline = (bottom, right, top, left)
    drafts.loft(group, "Beveled upholstered perimeter", [
        contour(outline, -.095, .94),
        contour(outline, -.105),
        contour(outline, -.121),
        contour(outline, -.131, .964),
    ], "Piping")

    seam_left, seam_right = left.lerp(top, .37), bottom.lerp(right, .76)
    for name, section, material in (
        ("Upper upholstered section", (seam_right, right, top, seam_left), "Blue-green fabric"),
        ("Lower upholstered section", (bottom, seam_right, seam_left, left), "Oat fabric"),
    ):
        # Stepped contours round the upholstered edges and expose the seam underneath.
        drafts.loft(group, name, [
            contour(section, -.128, .955),
            contour(section, -.134, .955),
            contour(section, -.141, .929),
            contour(section, -.145, .879),
        ], material)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    drafts.PALETTE = PALETTE
    drafts.create_palette()
    drafts.write_palette(PACKAGE / "Textures" / "OfficeAcousticPalette.png",
                         (PAINT.get(name, values[0]) for name, values in PALETTE.items()))
    drafts.write_palette(PACKAGE / "Textures" / "OfficeAcousticExtra.png",
                         (f"{round((1 - values[1]) * 255):02X}00{'FF' if name in PAINT else '00'}"
                          for name, values in PALETTE.items()))
    styles = (
        ("Slatted_Felt_Tile", "Slatted Felt Tile", build_slatted_felt_tile, -.245, .64),
        ("Seamed_Fabric_Diamond", "Seamed Fabric Diamond", build_seamed_fabric_diamond, -.374, .89),
        ("Perforated_Steel_Tile", "Perforated Steel Tile", build_perforated_steel_tile, -.245, .64),
        ("Stepped_Cork_Hex", "Stepped Cork Hex", build_stepped_cork_hex, -.200, .52),
    )
    with TemporaryDirectory(prefix="siee-office-acoustics-") as directory:
        drafts.EXPORTS = Path(directory)
        for filename, title, model, bottom, size in styles:
            scene, group = drafts.create_asset(title, filename, model)
            drafts.export_asset(scene, group, filename, bottom_height=bottom)
            mesh = drafts.EXPORTS / (filename + ".obj")
            (PACKAGE / "Models" / mesh.name).write_text(game_obj(mesh), encoding="utf-8")
            drafts.studio(scene, (0, -.13, 0), (1.4, -4.8, .75), size, (128, 128))
            for fixture in scene.collection.children[scene.name + " lighting"].objects:
                if fixture.type == "MESH":
                    fixture.hide_render = True
            scene.render.film_transparent = True
            scene.render.image_settings.color_mode = "RGBA"
            scene.render.filepath = str(PACKAGE / "Icons" / (filename + ".png"))
            bpy.ops.render.render(write_still=True, scene=scene.name)
            scene.render.filepath = "//../Furniture/Enterprise Edition Office/Icons/" + filename + ".png"
    bpy.context.window.scene = bpy.data.scenes["Perforated Steel Tile"]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Office Acoustic Panel Drafts.blend"))


if __name__ == "__main__":
    build()
