"""Build the cubicle wall styles with Blender 4.2."""

from math import cos, hypot, pi, sin
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy


SOURCE = Path(__file__).resolve().parent
sys.path.insert(0, str(SOURCE))
sys.dont_write_bytecode = True

import build_office_drafts as drafts
from sync_furniture_meshes import PACKAGE, game_obj


def stitch_outline(group, side):
    half_width, half_height, radius = .404, .517, .051
    depth = side * .074
    points = []
    for quadrant, (x, z) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for step in range(5):
            angle = (quadrant + step / 4) * pi / 2
            points.append((x * (half_width - radius) + radius * cos(angle),
                           .768 + z * (half_height - radius) + radius * sin(angle)))

    vertices, faces = [], []
    for (x0, z0), (x1, z1) in zip(points, points[1:] + points[:1]):
        length = hypot(x1 - x0, z1 - z0)
        count = max(1, round(length / .051))
        dx, dz = x1 - x0, z1 - z0
        px, pz = -.0021 * dz / length, .0021 * dx / length
        for index in range(count):
            a = (index + .27) / count
            b = (index + .73) / count
            start = len(vertices)
            vertices.extend((x0 + dx * t + px * edge, depth, z0 + dz * t + pz * edge)
                            for t, edge in ((a, 1), (b, 1), (b, -1), (a, -1)))
            face = tuple(range(start, start + 4))
            faces.append(face if side > 0 else face[::-1])
    drafts.mesh_object(group, "Sewn border", vertices, faces, "Light silver")


def build_rounded_tackboard(group):
    frame = "Bench frame"
    drafts.box(group, "Recessed kickplate", (0, 0, .079), (.960, .105, .158), frame, .012)
    outer = drafts.box(group, "Rounded perimeter frame", (0, 0, .752),
                       (.999, .126, 1.296), frame, .038)
    outer.modifiers[0].segments = 4
    for side in (-1, 1):
        panel = drafts.box(group, "Padded fabric face", (0, side * .053, .768),
                           (.873, .041, 1.110), "Sage plastic", .049)
        panel.modifiers[0].segments = 5
        stitch_outline(group, side)


def build_frosted_transom(group):
    frame = "Bench frame"
    drafts.box(group, "Bottom plinth", (0, 0, .066), (.994, .126, .132), frame, .009)
    for x in (-.476, .476):
        drafts.box(group, "Glazing post", (x, 0, .741), (.047, .145, 1.310), frame, .005)
        drafts.box(group, "Post cap", (x, 0, 1.385), (.047, .148, .026), "Fixed silver", .004)
    drafts.box(group, "Upper cap rail", (0, 0, 1.374), (.946, .140, .048), frame, .006)
    drafts.box(group, "Transom sill", (0, 0, .958), (.949, .149, .064), frame, .006)
    drafts.box(group, "Solid lower panel", (0, 0, .525), (.931, .104, .842), "Off-white laminate", .011)
    for side in (-1, 1):
        drafts.box(group, "Glazing bead", (0, side * .037, 1.343), (.901, .016, .025), "Fixed silver", .003)
    glass = drafts.box(group, "Frosted glazing", (0, 0, 1.168), (.920, .024, .376),
                       "Frosted mouse plastic", .004)
    glass["export_part"] = "glass"


def build_recessed_rail_panel(group):
    frame = "Bench frame"
    for x in (-.4745, .4745):
        drafts.box(group, "Squared end post", (x, 0, .680), (.050, .146, 1.360), frame, .005)
        drafts.box(group, "Flush top cap", (x, 0, 1.380), (.050, .146, .040), "Fixed silver", .003)
    drafts.box(group, "Cap rail", (0, 0, 1.374), (.904, .132, .052), frame, .004)
    drafts.box(group, "Dark kickplate", (0, 0, .061), (.913, .128, .122), frame, .006)

    drafts.box(group, "Lower laminate panel", (0, 0, .371), (.901, .113, .504),
               "Laminate edge", .008)
    drafts.box(group, "Upper laminate panel", (0, 0, 1.038), (.901, .113, .601),
               "Off-white laminate", .008)
    drafts.box(group, "Recessed channel back", (0, 0, .675), (.905, .045, .110),
               "Graphite detail", .004)
    for z in (.618, .730):
        drafts.box(group, "Rolled rail lip", (0, 0, z), (.908, .149, .028), frame, .004)

    for side in (-1, 1):
        for index in range(-6, 7):
            drafts.box(group, "Slotted rail web", (index * .067, side * .037, .675),
                       (.055, .031, .063), frame, .002)
        drafts.box(group, "Rail edge trim", (0, side * .057, .713), (.902, .009, .014),
                   "Fixed silver", .002)


def export_mesh(scene, group, filename, part=None):
    drafts.export_asset(scene, group, filename, part)
    mesh = drafts.EXPORTS / (filename + ".obj")
    (PACKAGE / "Models" / mesh.name).write_text(game_obj(mesh), encoding="utf-8")


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    drafts.create_palette()
    styles = (
        ("Rounded_Fabric_Tackboard", "Rounded Fabric Tackboard", build_rounded_tackboard),
        ("Frosted_Glass_Transom", "Frosted-Glass Transom", build_frosted_transom),
        ("Recessed_Rail_Panel", "Recessed Rail Panel", build_recessed_rail_panel),
    )
    with TemporaryDirectory(prefix="siee-cubicle-") as directory:
        drafts.EXPORTS = Path(directory)
        for filename, title, model in styles:
            scene, group = drafts.create_asset(title, filename, model)
            export_mesh(scene, group, filename)
            if model is build_frosted_transom:
                export_mesh(scene, group, filename + "_Pane", "glass")
            drafts.studio(scene, (0, 0, .698), (-1.55, -4.2, 1.7), 1.67, (128, 128))
            scene.render.film_transparent = True
            scene.render.image_settings.color_mode = "RGBA"
            scene.render.filepath = str(PACKAGE / "Icons" / (filename + ".png"))
            for fixture in scene.collection.children[scene.name + " lighting"].objects:
                if fixture.type == "MESH":
                    fixture.hide_render = True
            bpy.ops.render.render(write_still=True, scene=scene.name)
            scene.render.filepath = "//../Furniture/Enterprise Edition Office/Icons/" + filename + ".png"
        bpy.context.window.scene = bpy.data.scenes["Rounded Fabric Tackboard"]
        bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Cubicle Wall Drafts.blend"))


if __name__ == "__main__":
    build()
