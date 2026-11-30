"""Build two wall camera styles around the vanilla mount and camera-head pivots."""

import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy

SOURCE = Path(__file__).resolve().parent
PACKAGE = SOURCE.parent / "Furniture" / "Enterprise Edition Security"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SOURCE.parent / "TemperatureModelDrafts"))
from build_temperature_drafts import circle, drafts, elliptical_loft, game_obj


PALETTE = {
    "Box housing": ("D8CFBB", .63, 0),
    "Box hardware": ("25292A", .57, 0),
    "Dome housing": ("E2E4E2", .56, 0),
    "Smoked glazing": ("56595C", .25, 0),
    "Lens bezel": ("303235", .45, 0),
    "Optical glass": ("233C43", .28, 0),
    "Lens reflection": ("63817C", .29, 0),
    "Deep recess": ("212423", .81, 0),
    "Screw steel": ("9BA3A4", .36, 0),
    "Recording lamp": ("B64032", .51, .5),
    "Neutral stage": ("A7AFB1", .82, 0),
    "Yoke housing": ("E1E0D4", .57, 0),
    "Yoke hardware": ("42484B", .65, 0),
}
FRONT = (math.pi / 2, 0, 0)


def vintage_box_camera(group):
    housing, trim = "Box housing", "Box hardware"
    box = drafts.box
    mount = [
        box(group, "Narrow wall mounting plate", (0, -.105, 1.722), (.082, .013, .090), trim, .005),
        box(group, "Stamped metal support arm", (-.015, -.167, 1.701), (.025, .118, .023), trim, .004),
        box(group, "Upturned lens support", (-.015, -.222, 1.723), (.025, .027, .069), trim, .005),
        box(group, "Tilt shoe", (0, -.234, 1.750), (.064, .043, .015), trim, .003),
    ]
    for z in (1.688, 1.756):
        mount.append(elliptical_loft(group, "Recessed plate screw", circle(.005, (0, .0025)),
                     "Screw steel", location=(0, -.112, z), rotation=FRONT, segments=12))
    for item in mount:
        item["export_part"] = "mount"

    box(group, "Short powder-coated camera shell", (0, -.268, 1.791), (.084, .116, .082), housing, .006)
    box(group, "Rear pressed-metal cap", (0, -.206, 1.791), (.083, .014, .077), trim, .006)
    box(group, "Black lens plate", (0, -.326, 1.789), (.075, .012, .075), trim, .004)
    for x in (-.0415, .0415):
        for row in range(5):
            box(group, "Stamped side ventilation slot", (x, -.238 - row * .011, 1.799),
                (.003, .004, .035), trim, .001)
    # Both rings frame the exposed glass at the end of the short lens barrel.
    elliptical_loft(group, "Finned lens barrel", [(.026, .026, 0), (.027, .027, .010),
                    (.0245, .0245, .023), (.0275, .0275, .027), (.0275, .0275, .034),
                    (.022, .022, .033), (.021, .021, .026)],
                    trim, location=(.004, -.333, 1.788), rotation=FRONT, segments=36, capped=False)
    elliptical_loft(group, "Recessed lens glass", [(.020, .020, 0), (.018, .018, .003),
                    (.013, .013, .005)], "Optical glass",
                    location=(.004, -.359, 1.788), rotation=FRONT, segments=28)
    elliptical_loft(group, "Lens coating highlight", circle(.006, (0, .0007)), "Lens reflection",
                    location=(.011, -.364, 1.793), rotation=FRONT, segments=18)
    elliptical_loft(group, "Recording status lamp", circle(.004, (0, .003)), "Recording lamp",
                    location=(-.027, -.333, 1.816), rotation=FRONT, segments=16)


def smoked_dome_camera(group):
    housing, glass = "Dome housing", "Smoked glazing"
    box = drafts.box
    mount = [
        box(group, "Inset wall mount", (0, -.106, 1.756), (.078, .015, .099), housing, .010),
        box(group, "Short overhanging wall arm", (0, -.170, 1.795), (.052, .124, .028), housing, .010),
        box(group, "Dome suspension block", (0, -.228, 1.787), (.056, .042, .027), housing, .006),
    ]
    for z in (1.719, 1.778):
        mount.append(elliptical_loft(group, "Small wall fastener", circle(.0045, (0, .002)),
                     "Screw steel", location=(0, -.114, z), rotation=FRONT, segments=12))
    for item in mount:
        item["export_part"] = "mount"

    center = (0, -.242, 0)
    elliptical_loft(group, "Low upper dome housing", [(.046, .047, 1.755), (.052, .053, 1.769),
                    (.052, .053, 1.779), (.048, .049, 1.787), (.041, .040, 1.790)],
                    housing, location=center, segments=48)
    elliptical_loft(group, "Smoked hemispherical lower cover", [(.011, .011, 1.696),
                    (.024, .024, 1.699), (.037, .038, 1.708), (.046, .047, 1.722),
                    (.050, .052, 1.739), (.051, .053, 1.758), (.049, .051, 1.767)],
                    glass, location=center, segments=56)
    elliptical_loft(group, "Dome clamp ring", [(.051, .053, 1.757), (.053, .055, 1.763),
                    (.053, .055, 1.772), (.051, .053, 1.778)], housing, location=center, segments=48, capped=False)
    # The tinted lower cover carries a recessed optical window and a coated lens.
    lens = (0, -.288, 1.737)
    aim = (math.radians(102), 0, 0)
    elliptical_loft(group, "Inset optical window", [(.023, .023, 0), (.022, .022, .007),
                    (.016, .016, .010)], "Deep recess", location=lens, rotation=aim, segments=32)
    elliptical_loft(group, "Recessed dome lens", [(.013, .013, .009), (.010, .010, .012),
                    (.005, .005, .014)], "Optical glass", location=lens, rotation=aim, segments=28)
    elliptical_loft(group, "Optical glint", circle(.004, (.013, .015)), "Lens reflection",
                    location=(-.003, lens[1], lens[2] + .003), rotation=aim, segments=16)
    elliptical_loft(group, "Recording status lamp", circle(.0038, (0, .0025)), "Recording lamp",
                    location=(.026, -.289, 1.766), rotation=FRONT, segments=16)


def yoke_mount_camera(group):
    housing, hardware = "Yoke housing", "Yoke hardware"
    mount = [
        drafts.box(group, "Cast wall plate", (0, -.107, 1.714), (.085, .017, .110), housing, .007),
        drafts.box(group, "Reinforced wall standoff", (0, -.167, 1.720), (.057, .105, .030), housing, .006),
        drafts.box(group, "Crosspiece behind the fork", (0, -.213, 1.736), (.094, .034, .027), hardware, .006),
    ]
    fork = ((-.198, 1.728), (-.233, 1.728), (-.254, 1.739), (-.265, 1.755),
            (-.264, 1.771), (-.253, 1.775), (-.243, 1.765), (-.225, 1.747), (-.200, 1.749))
    for x in (-.045, .045):
        shaped_arm = drafts.loft(group, "Cast fork arm", [[(x + offset, y, z) for y, z in fork]
                                                        for offset in (-.0055, .0055)], hardware)
        bevel = shaped_arm.modifiers.new("Rounded cast edges", "BEVEL")
        bevel.width = .0018
        bevel.segments = 2
        mount.append(shaped_arm)
        side = -1 if x < 0 else 1
        mount.append(elliptical_loft(group, "Exposed tilt joint", circle(.012, (-.006, .009)),
                     housing, location=(x, -.256, 1.758), rotation=(0, side * math.pi / 2, 0), segments=24))
        mount.append(elliptical_loft(group, "Tilt pin cap", circle(.005, (.008, .011)),
                     "Screw steel", location=(x, -.256, 1.758), rotation=(0, side * math.pi / 2, 0), segments=14))
    for z in (1.672, 1.755):
        mount.append(elliptical_loft(group, "Wall plate screw", circle(.0046, (0, .0025)), "Screw steel",
                     location=(0, -.115, z), rotation=FRONT, segments=14))
    for item in mount:
        item["export_part"] = "mount"

    center = (0, -.259, 1.758)
    aim = (math.radians(101), 0, 0)
    elliptical_loft(group, "Rounded camera head", [(.015, .015, -.042), (.028, .028, -.033),
                    (.034, .034, -.020), (.036, .036, -.005), (.036, .036, .008),
                    (.033, .033, .023), (.0315, .0315, .031), (.032, .032, .036)],
                    housing, location=center, rotation=aim, segments=48, capped=False)
    elliptical_loft(group, "Deep recessed lens barrel", [(.0315, .0315, .031), (.033, .033, .037),
                    (.033, .033, .050), (.028, .028, .053), (.023, .023, .047), (.020, .020, .036)],
                    hardware, location=center, rotation=aim, segments=44, capped=False)
    elliptical_loft(group, "Recessed dark optical glass", [(.019, .019, .037), (.017, .017, .041),
                    (.011, .011, .044)], "Optical glass", location=center, rotation=aim, segments=32)
    elliptical_loft(group, "Lens glint", circle(.004, (0, .001)), "Lens reflection",
                    location=(-.008, -.301, 1.754), rotation=aim, segments=16)
    elliptical_loft(group, "Recording status lamp", circle(.0036, (0, .0026)), "Recording lamp",
                    location=(.018, -.293, 1.779), rotation=aim, segments=16)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    drafts.PALETTE = PALETTE
    drafts.create_palette()
    for folder in ("Models", "Icons", "Textures"):
        (PACKAGE / folder).mkdir(parents=True, exist_ok=True)
    # The stock camera reserves its secondary channel for its power state.
    paint = {"Box housing": "FF0000", "Box hardware": "0000FF",
             "Dome housing": "FF0000", "Smoked glazing": "0000FF",
             "Yoke housing": "FF0000", "Yoke hardware": "0000FF"}
    drafts.write_palette(PACKAGE / "Textures/CameraPaint.png",
                         (paint.get(name, swatch[0]) for name, swatch in PALETTE.items()))
    drafts.write_palette(PACKAGE / "Textures/CameraExtra.png",
                         ("1EFF00" if name == "Recording lamp" else "AB00FF" if name == "Smoked glazing" else
                          "3500FF" if name in paint else "A40000" if name == "Optical glass" else "1E0000"
                          for name in PALETTE))
    styles = (
        ("Vintage Box Camera", vintage_box_camera, 1.750, (1.65, -4.1, 1.8), .326),
        ("Smoked Dome Camera", smoked_dome_camera, 1.696, (1.7, -4.0, 1.3), .244),
        ("Yoke-Mount Camera", yoke_mount_camera, 1.716, (2.02, -4.0, 1.39), .262),
    )
    with TemporaryDirectory(prefix="siee-security-cameras-") as scratch:
        drafts.EXPORTS = Path(scratch)
        for title, model, bottom, view, width in styles:
            name = title.replace(" ", "_")
            scene, group = drafts.create_asset(title, name, model)
            drafts.export_asset(scene, group, name, bottom_height=bottom)
            drafts.export_asset(scene, group, name + "_Mount", part="mount")
            for asset in (name, name + "_Mount"):
                mesh = drafts.EXPORTS / f"{asset}.obj"
                (PACKAGE / "Models" / mesh.name).write_text(game_obj(mesh), encoding="utf-8")
            drafts.studio(scene, (0, -.204, 1.759), view, width, (256, 256))
            scene.render.film_transparent = True
            scene.render.image_settings.color_mode = "RGBA"
            for fixture in scene.collection.children[scene.name + " lighting"].objects:
                if fixture.type == "MESH":
                    fixture.hide_render = True
            scene.render.filepath = str(PACKAGE / "Icons" / f"{name}.png")
            bpy.ops.render.render(write_still=True, scene=scene.name)
            scene.render.filepath = f"//../Furniture/Enterprise Edition Security/Icons/{name}.png"
    bpy.context.window.scene = bpy.data.scenes[styles[0][0]]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Security Camera Drafts.blend"))


if __name__ == "__main__":
    build()
