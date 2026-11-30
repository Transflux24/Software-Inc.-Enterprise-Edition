"""Build the matching ceiling and wall smoke alarms."""

from math import cos, pi, sin, tau
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy
from mathutils import Matrix

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_station_clutter import FIXED_COLORS, PACKAGES, SOURCE, box, disc, drafts, game_obj


def smoke_alarm(group, plate_name="Shallow twist-lock ceiling plate"):
    def ring(z, radius):
        return [(radius * cos(tau * i / 48), radius * sin(tau * i / 48), z) for i in range(48)]

    drafts.loft(group, plate_name, [
        ring(1.973, .137), ring(1.978, .148), ring(1.993, .148), ring(2.000, .143),
    ], "Trim")
    disc(group, "Recessed intake channel", (0, 0, 1.952), .124, .053, "Black", sides=48)
    drafts.loft(group, "Rounded white face and outer lip", [
        ring(1.917, .112), ring(1.922, .129), ring(1.934, .142), ring(1.945, .143),
        ring(1.949, .134),
    ], "Trim")
    for index in range(24):
        angle = tau * index / 24
        box(group, "Molded intake grille rib", (.131 * cos(angle), .131 * sin(angle), 1.960),
            (.021, .012, .033), "Trim", .002, (0, 0, angle))
    disc(group, "Recessed test button ring", (0, -.022, 1.917), .039, .003, "Black", sides=28)
    disc(group, "Test and silence button", (0, -.022, 1.915), .033, .005, "Trim", sides=28)
    for index in range(3):
        box(group, "Recessed sounder slot", ((index - 1) * .022, .045, 1.916), (.011, .029, .002), "Black", .002)
    disc(group, "Indicator bezel", (.058, -.044, 1.917), .013, .006, "Black", sides=20)
    lens = disc(group, "Red alarm indicator", (.058, -.044, 1.912), .008, .005, "Status", sides=20)
    lens["export_part"] = "indicator"


def wall_smoke_alarm(group):
    smoke_alarm(group, "Shallow twist-lock wall plate")
    # Keep the same housing and put the rear plate on the room's inside wall face.
    wall_mount = Matrix.Translation((0, -2.10, 0)) @ Matrix.Rotation(-pi / 2, 4, "X")
    for part in group.objects:
        part.matrix_basis = wall_mount @ part.matrix_basis


def build():
    package = PACKAGES["Staff"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    drafts.PALETTE = {**FIXED_COLORS, "Body": ("E7E5DC", .57, 0), "Trim": ("E7E5DC", .57, 0),
                      "Status": ("EB4338", .43, 0)}
    drafts.create_palette()
    for name, pixel in (
        ("SmokeAlarmIndicator", (.73, .075, .045, 1)),
        ("SmokeAlarmIndicatorExtra", (30 / 255, .28, 0, 1)),
    ):
        texture = bpy.data.images.new(name, width=8, height=8, alpha=True)
        texture.colorspace_settings.name = "Non-Color"
        texture.pixels = pixel * 64
        texture.filepath_raw = str(package / "Textures" / f"{name}.png")
        texture.file_format = "PNG"
        texture.save()
        bpy.data.images.remove(texture)
    with TemporaryDirectory(prefix="siee-smoke-alarm-") as scratch:
        drafts.EXPORTS = Path(scratch)
        for title, model, bottom, y_limits, z_limits, target, view in (
            ("Ceiling Smoke Alarm", smoke_alarm, 1.9125, (1.905, 2.001), (-.152, .152),
             (0, 0, 1.954), (1.05, -3.2, -2.3)),
            ("Wall Smoke Alarm", wall_smoke_alarm, -.148, (-.152, .152), (.099, .192),
             (0, -.146, 0), (1.05, -3.2, .7)),
        ):
            asset = title.replace(" ", "_")
            scene, group = drafts.create_asset(title, asset, model)
            for part, name in ((None, asset), ("indicator", asset + "_Indicator")):
                drafts.export_asset(scene, group, name, part, bottom_height=bottom)
                source = drafts.EXPORTS / f"{name}.obj"
                output = game_obj(source)
                vertices = [tuple(map(float, line[2:].split())) for line in output.splitlines() if line.startswith("v ")]
                assert all(abs(x) <= .152 and y_limits[0] <= y <= y_limits[1] and z_limits[0] <= z <= z_limits[1]
                           for x, y, z in vertices), name
                (package / "Models" / source.name).write_text(output, encoding="utf-8")
            drafts.studio(scene, target, view, .35, (192, 192))
            scene.cycles.samples = 16
            scene.render.film_transparent = True
            scene.render.image_settings.color_mode = "RGBA"
            for fixture in scene.collection.children[f"{scene.name} lighting"].objects:
                if fixture.type == "MESH":
                    fixture.hide_render = True
            scene.render.filepath = str(package / "Icons" / f"{asset}.png")
            bpy.ops.render.render(write_still=True, scene=scene.name)
            scene.render.filepath = f"//../Furniture/{package.name}/Icons/{asset}.png"
    bpy.context.window.scene = bpy.data.scenes["Ceiling Smoke Alarm"]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Ceiling Smoke Alarm Draft.blend"))


if __name__ == "__main__":
    build()
