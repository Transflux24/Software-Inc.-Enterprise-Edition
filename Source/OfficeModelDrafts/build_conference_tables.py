"""Build the modular office conference tables with Blender 4.2."""

from math import cos, pi, sin
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy


SOURCE = Path(__file__).resolve().parent
sys.path.insert(0, str(SOURCE))
sys.dont_write_bytecode = True

import build_office_drafts as drafts
from sync_furniture_meshes import PACKAGE, game_obj


HALF_WIDTH = .498
JOIN_EDGE = .5
HEIGHT = .63


def outline(style, end, inset):
    # Keep the outer bevels while the joining faces meet at the tile boundary.
    side = HALF_WIDTH - inset
    if not end:
        return [(-JOIN_EDGE, -side), (JOIN_EDGE, -side), (JOIN_EDGE, side), (-JOIN_EDGE, side)]
    if style == "Racetrack Laminate":
        curve = [
            (side * cos(-pi / 2 + i * pi / 16), side * sin(-pi / 2 + i * pi / 16))
            for i in range(17)
        ]
        return [(-JOIN_EDGE, -side), *curve, (-JOIN_EDGE, side)]
    cut = .245 if style == "Chamfered Timber" else .110
    return [(-JOIN_EDGE, -side), (side - cut, -side), (side, -side + cut),
            (side, side - cut), (side - cut, side), (-JOIN_EDGE, side)]


def tabletop(group, style, end):
    def ring(height, inset):
        return [(x, y, height) for x, y in outline(style, end, inset)]

    if style == "Racetrack Laminate":
        drafts.loft(group, "Rounded dark edge band",
                    [ring(.584, .004), ring(.589, 0), ring(.624, 0)],
                    "Bench frame", cap_end=False)
        drafts.loft(group, "Laminate surface",
                    [ring(.624, 0), ring(HEIGHT, .005)],
                    "Off-white laminate", cap_start=False)
    elif style == "Chamfered Timber":
        drafts.loft(group, "Undercut oak edge",
                    [ring(.573, .021), ring(.593, .003), ring(.598, 0)],
                    "Oak edge", cap_end=False)
        drafts.loft(group, "Beveled oak surface",
                    [ring(.598, 0), ring(.616, 0), ring(HEIGHT, .014)],
                    "Oak face", cap_start=False)
    else:
        drafts.loft(group, "Clipped laminate top",
                    [ring(.592, .006), ring(.598, 0), ring(.625, 0), ring(HEIGHT, .004)],
                    "Off-white laminate")


def racetrack_support(group, end):
    x = -.155 if end else 0
    drafts.box(group, "Inset steel mounting plate", (x, 0, .567),
               (.376, .373, .038), "Bench frame", .009)
    drafts.box(group, "Laminate slab pedestal", (x, 0, .306),
               (.126, .318, .534), "Off-white laminate", .013)
    drafts.box(group, "Low pedestal shoe", (x, 0, .022),
               (.383, .325, .044), "Bench frame", .011)


def steel_support(group, end):
    first, last = (-.298, .105) if end else (-.300, .300)
    for x in (first, last):
        drafts.box(group, "Welded cross tube", (x, 0, .568),
                   (.047, .394, .052), "Bench frame", .004)
        for y in (-.175, .175):
            drafts.box(group, "Inset square tube leg", (x, y, .294),
                       (.043, .043, .550), "Bench frame", .004)
            drafts.box(group, "Glide foot", (x, y, .010),
                       (.045, .045, .020), "Black rubber", .002)
    for y in (-.175, .175):
        drafts.box(group, "Upper frame rail", ((first + last) / 2, y, .571),
                   (last - first, .038, .044), "Bench frame", .004)


def timber_support(group, end):
    x = -.155 if end else 0
    drafts.box(group, "Oak trestle head", (x, 0, .550),
               (.142, .402, .050), "Oak edge", .009)
    for side in (-1, 1):
        rings = []
        for center, height, thickness, width in ((.194, .035, .105, .081),
                                                  (.135, .540, .089, .097)):
            y = side * center
            rings.append([(x + dx * thickness / 2, y + dy * width / 2, height)
                          for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        leg = drafts.loft(group, "Splayed solid oak leg", rings, "Oak laminate")
        bevel = leg.modifiers.new("Softened oak edges", "BEVEL")
        bevel.width = .008
        bevel.segments = 2
    drafts.box(group, "Oak trestle foot", (x, 0, .028),
               (.166, .503, .045), "Oak edge", .012)
    drafts.box(group, "Recessed foot pad", (x, 0, .005),
               (.142, .471, .010), "Dull bronze", .004)
    drafts.box(group, "Inset trestle stretcher", (x, 0, .210),
               (.067, .371, .054), "Oak laminate", .007)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    drafts.create_palette()

    with TemporaryDirectory(prefix="siee-conference-") as directory:
        drafts.EXPORTS = Path(directory)
        for style, support in (("Racetrack Laminate", racetrack_support),
                               ("Steel-Frame Project Table", steel_support),
                               ("Chamfered Timber", timber_support)):
            for part in ("End", "Middle"):
                title = f"{style} {part}"
                filename = title.replace("-", " ").replace(" ", "_")
                end = part == "End"

                def model(group):
                    tabletop(group, style, end)
                    support(group, end)

                scene, group = drafts.create_asset(title, filename, model)
                drafts.export_asset(scene, group, filename)
                mesh = drafts.EXPORTS / (filename + ".obj")
                (PACKAGE / "Models" / mesh.name).write_text(game_obj(mesh), encoding="utf-8")

                drafts.studio(scene, (0, 0, .31), (2.5, -3.6, 2.4), 1.64, (128, 128))
                scene.render.film_transparent = True
                scene.render.image_settings.color_mode = "RGBA"
                icon = filename + ".png"
                scene.render.filepath = str(PACKAGE / "Icons" / icon)
                for fixture in scene.collection.children[scene.name + " lighting"].objects:
                    if fixture.type == "MESH":
                        fixture.hide_render = True
                bpy.ops.render.render(write_still=True, scene=scene.name)
                scene.render.filepath = "//../Furniture/Enterprise Edition Office/Icons/" + icon

        bpy.context.window.scene = bpy.data.scenes["Chamfered Timber End"]
        bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Conference Table Drafts.blend"))


if __name__ == "__main__":
    build()
