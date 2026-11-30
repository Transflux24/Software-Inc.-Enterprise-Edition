"""Build the original tabletop award bodies and plinths in Blender 4.2."""

from math import cos, pi, sin
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_station_clutter import FURNITURE, SOURCE, box, disc, drafts, game_obj, tube


PACKAGE = FURNITURE / "Enterprise Edition Awards"
CATEGORIES = ("Employer", "Product", "Designer", "Profits")
FINISHES = {
    "Award metal": ("D4AC64", .31, .55),
    "Walnut": ("73503B", .60, 0),
    "Walnut accent": ("936D4E", .58, 0),
    "Charcoal": ("3C4449", .57, 0),
    "Dark trim": ("262D30", .66, 0),
    "Plaque": ("514A44", .50, 0),
    "Neutral stage": ("A7AFB1", .82, 0),
}


def badge(group, category, face_y, center_z, scale=1):
    def line(name, points, radius=.0046):
        tube(group, name, [(x * scale, face_y, center_z + z * scale) for x, z in points],
             radius * scale, "Award metal", 1)

    if category == "Employer":
        for x, offset in ((-.037, -.011), (0, 0), (.037, -.011)):
            disc(group, "Team emblem head", (x * scale, face_y, center_z + (.026 + offset) * scale),
                 .010 * scale, .008, "Award metal", angle=pi / 2, sides=12)
            line("Team emblem shoulders", [(x - .013, -.015 + offset), (x - .009, -.005 + offset),
                 (x, 0 + offset), (x + .009, -.005 + offset), (x + .013, -.015 + offset)], .0038)
    elif category == "Product":
        top, left, right = (0, .050), (-.047, .023), (.047, .023)
        bottom, low_left, low_right = (0, -.05), (-.047, -.022), (.047, -.022)
        joint = (0, -.002)
        line("Isometric product cube", [top, left, low_left, bottom, low_right, right, top])
        for point in (left, right, bottom):
            line("Product cube crease", [point, joint])
    elif category == "Designer":
        disc(group, "Drafting compass pivot", (0, face_y, center_z + .046 * scale),
             .010 * scale, .008, "Award metal", angle=pi / 2, sides=14)
        line("Drafting compass legs", [(-.046, -.048), (0, .037), (.046, -.048)], .006)
        line("Drafting compass crossbar", [(-.026, -.010), (.026, -.010)])
    else:
        for x, height in ((-.036, .031), (0, .054), (.036, .077)):
            box(group, "Profit emblem bar",
                (x * scale, face_y, center_z + (-.045 + height / 2) * scale),
                (.018 * scale, .009, height * scale), "Award metal", .0016)
        line("Profit emblem baseline", [(-.057, -.050), (.057, -.050)], .0036)


def leaf(group, x, z, angle):
    # Each tapered leaf has a raised center ridge that catches the tier finish.
    outline = ((-.011, 0), (-.004, -.005), (.008, -.004), (.015, 0), (.005, .005), (-.006, .005))
    rings = []
    for depth, scale in ((-.050, 1.0), (-.058, .47)):
        rings.append([(x + (u * cos(angle) - v * sin(angle)) * scale, depth,
                       z + (u * sin(angle) + v * cos(angle)) * scale) for u, v in outline])
    drafts.loft(group, "Raised laurel leaf", rings, "Award metal")


def medallion(group, category):
    center = .294
    rings = [
        [(radius * cos(i * pi / 32), depth, center + radius * sin(i * pi / 32)) for i in range(64)]
        for radius, depth in ((.133, .035), (.142, .023), (.142, -.031), (.138, -.047),
                              (.128, -.052), (.119, -.042))
    ]
    drafts.loft(group, "Turned medal with a bevelled rim", rings, "Award metal")
    box(group, "Medal pedestal post", (0, .010, .153), (.078, .076, .078), "Award metal", .009)
    for side in (-1, 1):
        arc = [(-1.33 + .105 * i) for i in range(20)]
        tube(group, "Raised laurel stem",
             [(side * .099 * cos(a), -.047, center + .099 * sin(a)) for a in arc], .0033, "Award metal", 1)
        for index, a in enumerate(arc[2::2]):
            direction = a + 1.47 - (index % 2) * .82
            radius = .101 if index % 2 == 0 else .088
            leaf(group, side * radius * cos(a), center + radius * sin(a),
                 direction if side > 0 else pi - direction)
    badge(group, category, -.048, center + .009, .92)


def column(group, category):
    rings = []
    for width, front, rear, bevel, height, lean in (
        (.090, -.058, .055, .013, .111, 0),
        (.108, -.071, .069, .018, .151, 0),
        (.101, -.061, .061, .019, .187, 0),
        (.084, -.051, .053, .017, .450, .25),
        (.069, -.040, .041, .013, .496, .25),
    ):
        profile = [
            (-width + bevel, front), (width - bevel, front), (width, front + bevel),
            (width, rear - bevel), (width - bevel, rear), (-width + bevel, rear),
            (-width, rear - bevel), (-width, front + bevel),
        ]
        rings.append([(x, y, height + lean * x) for x, y in profile])
    drafts.loft(group, "Chamfered column with a raked crown", rings, "Award metal")
    # The emblem is set below the two raised edges of the front channel.
    for x in (-.070, .070):
        tube(group, "Raised edge of the recessed emblem channel",
             [(x * 1.16, -.070, .176), (x, -.066, .316), (x * .82, -.055, .417)],
             .0058, "Award metal", 1)
    badge(group, category, -.060, .313, .88)


def plinth(group, style):
    if style == "LaurelMedallion":
        box(group, "Inset walnut foot", (0, .003, .013), (.270, .268, .026), "Dark trim", .009)
        box(group, "Solid walnut plinth", (0, .001, .064), (.290, .282, .094), "Walnut", .012)
        box(group, "Walnut cap", (0, 0, .106), (.294, .287, .016), "Walnut accent", .007)
        box(group, "Recess for the native year plate", (0, -.1415, .060), (.223, .016, .098), "Plaque", .006)
    else:
        box(group, "Inset charcoal foot", (0, .002, .014), (.271, .269, .028), "Dark trim", .007)
        box(group, "Machined graphite plinth", (0, 0, .064), (.294, .286, .098), "Charcoal", .011)
        box(group, "Recess for the native year plate", (0, -.142, .060), (.218, .015, .097), "Dark trim", .004)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    for directory in ("Models", "Icons", "Textures"):
        (PACKAGE / directory).mkdir(parents=True, exist_ok=True)
    drafts.PALETTE = FINISHES
    drafts.write_palette(PACKAGE / "Textures/AwardPlinths.png", (entry[0] for entry in FINISHES.values()))
    with TemporaryDirectory(prefix="siee-awards-") as scratch:
        drafts.EXPORTS = Path(scratch)
        for style, draw in (("LaurelMedallion", medallion), ("FacetedColumn", column)):
            for category in CATEGORIES:
                def model(group):
                    draw(group, category)
                    for obj in group.objects:
                        obj["export_part"] = "body"
                    plinth(group, style)

                asset = f"{style}_{category}"
                drafts.create_palette()
                scene, group = drafts.create_asset(f"{style} {category}", asset, model)
                body_floor = .114 if style == "LaurelMedallion" else .111
                exports = [(asset, "body", body_floor)]
                if category == CATEGORIES[0]:
                    exports.append((f"{style}_Plinth", None, 0))
                for name, part, bottom in exports:
                    drafts.export_asset(scene, group, name, part=part, bottom_height=bottom)
                    model_obj = game_obj(drafts.EXPORTS / f"{name}.obj")
                    vertices = [tuple(map(float, line[2:].split())) for line in model_obj.splitlines() if line.startswith("v ")]
                    assert all(abs(x) < .15 and abs(z) < .151 and 0 <= y < .54 for x, y, z in vertices), name
                    (PACKAGE / "Models" / f"{name}.obj").write_text(model_obj, encoding="utf-8")
                for name in FINISHES:
                    drafts.MATERIALS[name].name = f"{name}.{asset}"
                if category == CATEGORIES[0]:
                    drafts.studio(scene, (0, 0, .25), (.27, -1.04, .53), .65, (192, 192))
                    scene.cycles.samples = 24
                    scene.render.film_transparent = True
                    scene.render.image_settings.color_mode = "RGBA"
                    scene.render.filepath = str(PACKAGE / "Icons" / f"{style}.png")
                    bpy.ops.render.render(write_still=True, scene=scene.name)
                    scene.render.filepath = f"//../Furniture/{PACKAGE.name}/Icons/{style}.png"
        bpy.context.window.scene = bpy.data.scenes["LaurelMedallion Employer"]
        bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Award Styles Drafts.blend"))


if __name__ == "__main__":
    build()
