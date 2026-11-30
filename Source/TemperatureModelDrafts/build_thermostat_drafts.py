"""Build decorative wall thermostats for the Temperature catalog."""

import math
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy

from build_temperature_drafts import PACKAGE, SOURCE, circle, drafts, elliptical_loft, game_obj


PALETTE = {
    "Round housing": ("E3D8BD", .59, 0),
    "Round bezel": ("A88D63", .44, 0),
    "Slider housing": ("C9B697", .62, 0),
    "Slider trim": ("635044", .71, 0),
    "Digital housing": ("E3E6E2", .54, 0),
    "Digital trim": ("536168", .58, 0),
    "Scale plate": ("E1DECC", .66, 0),
    "Dark markings": ("313737", .69, 0),
    "Screen": ("293E3D", .50, 0),
    "Printed digits": ("B2CFB7", .62, 0),
    "Neutral stage": ("A7AFB1", .82, 0),
}
FRONT = (math.pi / 2, 0, 0)


def round_thermostat(group):
    rear = (0, -.074, 0)
    elliptical_loft(group, "Round mounting plate", [(.084, .084, 0), (.102, .102, .005),
                    (.107, .107, .016), (.101, .101, .033)], "Round housing",
                    location=rear, rotation=FRONT, segments=56)
    elliptical_loft(group, "Angled adjustment bezel", [(.097, .097, .025), (.099, .099, .031),
                    (.095, .095, .050), (.085, .085, .056), (.078, .078, .046)],
                    "Round bezel", location=rear, rotation=FRONT, segments=56, capped=False)
    elliptical_loft(group, "Recessed circular scale", circle(.083, (.041, .047)), "Scale plate",
                    location=rear, rotation=FRONT, segments=48)
    for i in range(13):
        theta = math.radians(-42 + 22 * i)
        radius = .069
        drafts.box(group, "Temperature scale graduation",
                   (radius * math.cos(theta), -.123, radius * math.sin(theta)),
                   (.010 if i % 3 == 0 else .006, .002, .0025), "Dark markings", .0005,
                   rotation=(0, -theta, 0))
    elliptical_loft(group, "Raised round adjusting dial", [(.047, .047, .045), (.052, .052, .050),
                    (.052, .052, .055), (.045, .045, .067)], "Round housing",
                    location=rear, rotation=FRONT, segments=40)
    theta = math.radians(68)
    drafts.box(group, "Setting indicator", (.037 * math.cos(theta), -.142, .037 * math.sin(theta)),
               (.015, .003, .0045), "Dark markings", .001, rotation=(0, -theta, 0))


def slider_thermostat(group):
    box = drafts.box
    box(group, "Vertical backplate", (0, -.082, 0), (.162, .019, .190), "Slider trim", .006)
    box(group, "Analog face housing", (0, -.105, 0), (.157, .044, .186), "Slider housing", .011)
    box(group, "Temperature scale surround", (-.031, -.130, .007), (.048, .012, .125), "Slider trim", .005)
    box(group, "Inset ivory temperature scale", (-.031, -.137, .007), (.038, .004, .114), "Scale plate", .004)
    for j in range(9):
        box(group, "Printed horizontal scale tick", (-.035, -.140, -.035 + j * .0105),
            (.019 if j % 2 == 0 else .013, .002, .0024), "Dark markings", .0005)
    box(group, "Recessed vertical lever track", (.038, -.130, .010), (.021, .012, .113), "Dark markings", .005)
    box(group, "Raised lever grip", (.038, -.143, .024), (.033, .017, .025), "Slider trim", .006)
    box(group, "Thumb grip ridge", (.038, -.153, .024), (.022, .005, .003), "Scale plate", .0006)
    for x in (-.040, -.020, 0, .020, .040):
        box(group, "Lower case ventilation slit", (x, -.125, -.073), (.011, .006, .007), "Slider trim", .0015)


def digit(group, number, x):
    positions = ((0, .020, True), (.011, .010, False), (.011, -.010, False),
                 (0, -.020, True), (-.011, -.010, False), (-.011, .010, False), (0, 0, True))
    for index in {1: (1, 2), 2: (0, 1, 6, 4, 3)}[number]:
        dx, dz, horizontal = positions[index]
        dimensions = (.019, .002, .0038) if horizontal else (.0038, .002, .016)
        drafts.box(group, "Printed seven-segment digit", (x + dx, -.138, .010 + dz),
                   dimensions, "Printed digits", .001)


def digital_thermostat(group):
    box = drafts.box
    box(group, "Slim rectangular wall plate", (0, -.080, 0), (.246, .016, .143), "Digital trim", .008)
    box(group, "Modern housing", (0, -.107, 0), (.240, .043, .140), "Digital housing", .012)
    box(group, "Recessed screen surround", (-.031, -.130, .009), (.147, .009, .094), "Digital trim", .008)
    box(group, "Static screen", (-.031, -.135, .010), (.123, .003, .075), "Screen", .006)
    digit(group, 2, -.053)
    digit(group, 1, -.020)
    elliptical_loft(group, "Printed degree mark", [(.0042, .0042, 0), (.0042, .0042, .0015),
                    (.0026, .0026, .0015), (.0026, .0026, 0)], "Printed digits",
                    location=(.012, -.137, .030), rotation=FRONT, segments=12, capped=False)
    for height, direction in ((.027, 1), (-.010, -1)):
        box(group, "Temperature adjustment button", (.077, -.135, height),
            (.041, .012, .027), "Digital trim", .006)
        for sign in (-1, 1):
            box(group, "Printed button chevron", (.077 + sign * .003, -.143, height),
                (.008, .0015, .002), "Scale plate", .0004, rotation=(0, direction * sign * .56, 0))
    for x in (-.063, -.043, -.023, -.003, .017):
        box(group, "Sensor slot", (x, -.128, -.051), (.013, .004, .0045), "Digital trim", .0014)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    drafts.PALETTE = PALETTE
    drafts.create_palette()
    paints = {
        "Round housing": "FF0000", "Round bezel": "00FF00",
        "Slider housing": "FF0000", "Slider trim": "00FF00",
        "Digital housing": "FF0000", "Digital trim": "00FF00",
    }
    drafts.write_palette(PACKAGE / "Textures/ThermostatPaint.png",
                         (paints.get(name, data[0]) for name, data in PALETTE.items()))
    drafts.write_palette(PACKAGE / "Textures/ThermostatExtra.png",
                         ("4200FF" if name in paints else "1E0000" for name in PALETTE))

    styles = (
        ("Round Dial Thermostat", round_thermostat, -.107, .275),
        ("Slider Thermostat", slider_thermostat, -.095, .258),
        ("Digital Thermostat", digital_thermostat, -.0715, .310),
    )
    with TemporaryDirectory(prefix="siee-thermostats-") as scratch:
        drafts.EXPORTS = Path(scratch)
        for title, model, bottom, width in styles:
            asset = title.replace(" ", "_")
            scene, group = drafts.create_asset(title, asset, model)
            drafts.export_asset(scene, group, asset, bottom_height=bottom)
            mesh = drafts.EXPORTS / f"{asset}.obj"
            (PACKAGE / "Models" / mesh.name).write_text(game_obj(mesh), encoding="utf-8")
            drafts.studio(scene, (0, -.103, 0), (1.22, -4.0, 1.25), width, (256, 256))
            scene.render.film_transparent = True
            scene.render.image_settings.color_mode = "RGBA"
            for item in scene.collection.children[scene.name + " lighting"].objects:
                if item.type == "MESH":
                    item.hide_render = True
            scene.render.filepath = str(PACKAGE / "Icons" / f"{asset}.png")
            bpy.ops.render.render(write_still=True, scene=scene.name)
            scene.render.filepath = f"//../Furniture/Enterprise Edition Temperature/Icons/{asset}.png"
    bpy.context.window.scene = bpy.data.scenes[styles[0][0]]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Wall Thermostat Drafts.blend"))


if __name__ == "__main__":
    build()
