"""Build the first office lighting styles in Blender 4.2."""

from math import cos, sin, tau
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.path.insert(0, str(SOURCE))
sys.dont_write_bytecode = True

import build_office_drafts as drafts
from sync_furniture_meshes import PACKAGE, game_obj


def oval_layer(height, width, depth, y):
    return [(width * cos(tau * i / 24) / 2, y + depth * sin(tau * i / 24) / 2, height)
            for i in range(24)]


def build_bankers_desk_lamp(group):
    metal, glass = "Dull bronze", "Sage plastic"
    drafts.loft(group, "Weighted oval base", [
        oval_layer(.000, .250, .284, .024),
        oval_layer(.009, .270, .300, .024),
        oval_layer(.028, .268, .298, .024),
        oval_layer(.046, .222, .248, .024),
    ], metal)
    arm = [(0, .089, .039), (0, .089, .427), (0, .084, .494), (0, .063, .549),
           (0, .031, .584), (0, -.012, .604), (0, -.075, .606)]
    drafts.tube(group, "Curved brass arm", arm, .016, metal, bevel_resolution=2)
    drafts.disc(group, "Stepped arm socket", (0, .089, .056), .033, .040, metal)
    drafts.disc(group, "Base cable grommet", (0, .171, .023), .012, .009,
                "Black rubber", angle=tau / 4)
    drafts.box(group, "Shade trunnion", (0, -.086, .606), (.110, .044, .050), metal, .010)

    # The curved green shell surrounds the original emitter at (.0, -.160, .572).
    drafts.loft(group, "Curved green glass shade", [
        drafts.ring(.307, -.248, -.069, .025, .554),
        drafts.ring(.308, -.249, -.071, .025, .574),
        drafts.ring(.301, -.230, -.080, .025, .611),
        drafts.ring(.284, -.201, -.088, .027, .643),
        drafts.ring(.248, -.170, -.102, .025, .656),
    ], glass, cap_start=False)
    drafts.loft(group, "Rolled shade edge", [
        drafts.ring(.305, -.245, -.072, .025, .552),
        drafts.ring(.306, -.246, -.072, .025, .561),
        drafts.ring(.279, -.234, -.082, .020, .562),
    ], "Sage shadow", cap_start=False, cap_end=False)

    for index in range(7):
        drafts.disc(group, "Pull chain bead", (.105, -.180, .549 - index * .014),
                    .0045, .008, metal, sides=8)
    drafts.box(group, "Pull chain end", (.105, -.180, .442), (.014, .014, .031), metal, .006)
    diffuser = drafts.box(group, "Recessed opal lens", (0, -.158, .565),
                          (.272, .150, .013), "Frosted ivory", .006)
    diffuser["export_part"] = "diffuser"


def build_suspended_louver_strip(group):
    sheet, support = "Off-white laminate", "Bench frame"
    drafts.box(group, "Folded channel top", (0, 0, 1.817), (.169, 1.566, .025), sheet, .006)
    for x in (-.075, .075):
        drafts.box(group, "Folded channel side", (x, 0, 1.771),
                   (.019, 1.568, .083), sheet, .004)
    for y in (-.771, .771):
        drafts.box(group, "Channel end cap", (0, y, 1.770),
                   (.154, .025, .081), sheet, .003)
    for index in range(17):
        drafts.box(group, "Recessed louver", (0, (index - 8) * .084, 1.743),
                   (.133, .019, .040), support, .003)

    for y in (-.586, .586):
        drafts.box(group, "Ceiling canopy", (0, y, 1.987), (.117, .172, .026), support, .006)
        drafts.disc(group, "Drop rod", (0, y, 1.896), .010, .173, support)
        drafts.disc(group, "Rod collar", (0, y, 1.835), .019, .031, support)

    diffuser = drafts.box(group, "Opal insert behind louvers", (0, 0, 1.771),
                          (.134, 1.512, .020), "Frosted ivory", .003)
    diffuser["export_part"] = "diffuser"


def circular_layer(height, radius, sides=48, flute_depth=0):
    return [
        ((radius - flute_depth * (i % 2)) * cos(tau * i / sides),
         (radius - flute_depth * (i % 2)) * sin(tau * i / sides), height)
        for i in range(sides)
    ]


def build_ribbed_opal_drum(group):
    rim, mount = "Off-white laminate", "Bench frame"
    drafts.loft(group, "Pressed lower rim", [
        circular_layer(1.666, .188),
        circular_layer(1.675, .208),
        circular_layer(1.692, .213),
        circular_layer(1.708, .208),
        circular_layer(1.708, .194),
    ], rim, cap_start=False, cap_end=False)
    flutes = drafts.loft(group, "Opal glass flutes", [
        circular_layer(1.702, .200),
        circular_layer(1.716, .204, flute_depth=.009),
        circular_layer(1.795, .204, flute_depth=.009),
        circular_layer(1.812, .198),
    ], "Frosted ivory", cap_start=False, cap_end=False)
    flutes.data.materials.append(drafts.MATERIALS["Light silver"])
    for face in flutes.data.polygons:
        # Tint one side of each flute so its relief reads in the room view.
        face.material_index = face.index % 2
    drafts.loft(group, "Stepped upper rim", [
        circular_layer(1.810, .204),
        circular_layer(1.824, .207),
        circular_layer(1.838, .192),
        circular_layer(1.848, .097),
    ], rim, cap_start=False)
    drafts.disc(group, "Ceiling stem", (0, 0, 1.889), .033, .086, mount, sides=16)
    drafts.loft(group, "Ceiling canopy", [
        circular_layer(1.924, .064, sides=24),
        circular_layer(1.937, .085, sides=24),
        circular_layer(1.952, .085, sides=24),
    ], mount)
    diffuser = drafts.loft(group, "Recessed opal lens", [
        circular_layer(1.674, .179),
        circular_layer(1.678, .188),
        circular_layer(1.686, .192),
    ], "Frosted ivory")
    diffuser["export_part"] = "diffuser"


def capsule_layer(depth, width, height):
    radius = width / 2
    shoulder = height / 2 - radius
    return [(radius * cos(angle), depth, end * shoulder + radius * sin(angle))
            for end, start in ((1, 0), (-1, tau / 2))
            for angle in (start + tau / 2 * i / 12 for i in range(13))]


def build_capsule_wall_sconce(group):
    metal = "Bench frame"
    drafts.loft(group, "Rounded wall backplate", [
        capsule_layer(-.089, .169, .285),
        capsule_layer(-.102, .193, .292),
        capsule_layer(-.130, .193, .292),
        capsule_layer(-.143, .175, .278),
    ], metal)
    drafts.loft(group, "Opal surround", [
        capsule_layer(-.141, .146, .254),
        capsule_layer(-.177, .174, .270),
        capsule_layer(-.211, .160, .255),
        capsule_layer(-.227, .124, .218),
    ], "Frosted ivory", cap_end=False)
    for z in (-.112, .112):
        drafts.box(group, "Metal retaining tab", (0, -.181, z),
                   (.045, .062, .018), metal, .005)
    diffuser = drafts.loft(group, "Opal face", [
        capsule_layer(-.226, .124, .218),
        capsule_layer(-.235, .108, .203),
        capsule_layer(-.239, .072, .174),
    ], "Frosted ivory", cap_start=False)
    diffuser["export_part"] = "diffuser"


def build_twin_post_floor_lamp(group):
    frame = "Bench frame"
    drafts.box(group, "Weighted plinth", (0, 0, .027),
               (.410, .308, .054), frame, .025).modifiers[0].segments = 3
    drafts.box(group, "Inset plinth cover", (0, 0, .057),
               (.376, .274, .018), frame, .008)
    for x in (-.126, .126):
        drafts.disc(group, "Post socket", (x, 0, .079), .026, .036, frame, sides=12)
        drafts.disc(group, "Slender steel upright", (x, 0, .764), .017, 1.375,
                    frame, sides=12)
        drafts.disc(group, "Shade seat", (x, 0, 1.444), .024, .036, frame, sides=12)
    drafts.box(group, "Recessed crossbar", (0, 0, 1.465),
               (.292, .045, .026), frame, .006)

    drafts.loft(group, "Oval linen shade", [
        oval_layer(1.415, .438, .331, 0),
        oval_layer(1.438, .445, .333, 0),
        oval_layer(1.621, .373, .284, 0),
        oval_layer(1.647, .365, .275, 0),
    ], "Frosted ivory", cap_start=False, cap_end=False)
    for name, height, width, depth in (("Lower shade bead", 1.413, .444, .334),
                                       ("Upper shade bead", 1.646, .369, .280)):
        drafts.loft(group, name, [
            oval_layer(height, width - .007, depth - .007, 0),
            oval_layer(height + .005, width, depth, 0),
            oval_layer(height + .011, width - .008, depth - .008, 0),
            oval_layer(height + .012, width - .021, depth - .021, 0),
        ], frame, cap_start=False, cap_end=False)
    diffuser = drafts.loft(group, "Recessed oval diffuser", [
        oval_layer(1.442, .406, .296, 0),
        oval_layer(1.452, .415, .304, 0),
        oval_layer(1.463, .410, .299, 0),
    ], "Frosted ivory")
    diffuser["export_part"] = "diffuser"


def build_brass_ring_floor_puck(group):
    metal = "Dull bronze"
    drafts.loft(group, "Sealed floor gasket", [
        circular_layer(0, .077, sides=32),
        circular_layer(.007, .086, sides=32),
        circular_layer(.018, .086, sides=32),
    ], "Black rubber")
    drafts.loft(group, "Chamfered brass retaining ring", [
        circular_layer(.011, .084, sides=40),
        circular_layer(.018, .098, sides=40),
        circular_layer(.047, .098, sides=40),
        circular_layer(.063, .085, sides=40),
        circular_layer(.063, .070, sides=40),
        circular_layer(.052, .066, sides=40),
    ], metal, cap_start=False, cap_end=False)
    for angle in (0, tau / 3, tau * 2 / 3):
        screw = (.077 * cos(angle), .077 * sin(angle), .064)
        drafts.disc(group, "Recessed face screw", screw, .004, .002,
                    "Fixed tobacco", sides=10)
    diffuser = drafts.loft(group, "Frosted floor lens", [
        circular_layer(.045, .066, sides=32),
        circular_layer(.055, .069, sides=32),
        circular_layer(.058, .062, sides=32),
    ], "Frosted ivory")
    diffuser["export_part"] = "diffuser"


def write_diffuser_textures():
    # Ceiling and desk lamps map light color to blue (tertiary). The stock
    # wall and floor lamps use red (primary). Green in the extra map enables emission.
    textures = (
        ("OfficeLampDiffuser", (0, 0, 1, 1)),
        ("OfficeWallLampDiffuser", (1, 0, 0, 1)),
        ("OfficeLampDiffuserExtra", (30 / 255, 1, 1, 1)),
    )
    for name, pixel in textures:
        texture = bpy.data.images.new(name, width=8, height=8, alpha=True)
        texture.colorspace_settings.name = "Non-Color"
        texture.pixels = pixel * 64
        texture.filepath_raw = str(PACKAGE / "Textures" / (name + ".png"))
        texture.file_format = "PNG"
        texture.save()
        bpy.data.images.remove(texture)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    drafts.create_palette()
    for name, hex_color in (("Sage plastic", "116A4B"), ("Sage shadow", "0B4A35"), ("Dull bronze", "B69559")):
        material = drafts.MATERIALS[name]
        color = (*map(drafts.linear, drafts.rgb(hex_color)), 1)
        material.diffuse_color = color
        shader = material.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Base Color"].default_value = color
        shader.inputs["Roughness"].default_value = .30

    models = (
        ("Bankers_Desk_Lamp", "Banker's Desk Lamp", build_bankers_desk_lamp,
         0, (0, -.052, .341), (1.20, -3.25, 1.35), .81),
        ("Suspended_Louver_Strip", "Suspended Louver Strip", build_suspended_louver_strip,
         1.723, (0, 0, 1.858), (2.8, -1.48, -1.45), 1.79),
        ("Ribbed_Opal_Drum", "Ribbed Opal Drum", build_ribbed_opal_drum,
         1.666, (0, 0, 1.804), (2.1, -3.3, -1.7), .58),
        ("Capsule_Wall_Sconce", "Capsule Wall Sconce", build_capsule_wall_sconce,
         -.146, (0, -.151, 0), (2.2, -3.5, .88), .43),
        ("Twin_Post_Floor_Lamp", "Twin-Post Floor Lamp", build_twin_post_floor_lamp,
         0, (0, 0, .84), (1.4, -3.8, 1.38), 1.89),
        ("Brass_Ring_Floor_Puck", "Brass-Ring Floor Puck", build_brass_ring_floor_puck,
         0, (0, 0, .033), (1.1, -2.6, 2.40), .24),
    )
    with TemporaryDirectory(prefix="siee-lamps-") as directory:
        drafts.EXPORTS = Path(directory)
        for filename, title, model, bottom, center, view, size in models:
            scene, group = drafts.create_asset(title, filename, model)
            for part, asset in ((None, filename), ("diffuser", filename + "_Diffuser")):
                drafts.export_asset(scene, group, asset, part, bottom_height=bottom)
                mesh = drafts.EXPORTS / (asset + ".obj")
                (PACKAGE / "Models" / mesh.name).write_text(game_obj(mesh), encoding="utf-8")
            drafts.studio(scene, center, view, size, (128, 128))
            fixtures = scene.collection.children[scene.name + " lighting"].objects
            for fixture in fixtures:
                if fixture.type == "MESH":
                    fixture.hide_render = True
            if model in (build_suspended_louver_strip, build_ribbed_opal_drum):
                fill = next(fixture for fixture in fixtures if fixture.name.split(".")[0] == "Fill")
                fill.location = (2.7, -1.7, .14)
                fill.rotation_euler = (Vector(center) - fill.location).to_track_quat("-Z", "Y").to_euler()
            scene.render.film_transparent = True
            scene.render.image_settings.color_mode = "RGBA"
            scene.render.filepath = str(PACKAGE / "Icons" / (filename + ".png"))
            bpy.ops.render.render(write_still=True, scene=scene.name)
            scene.render.filepath = "//../Furniture/Enterprise Edition Office/Icons/" + filename + ".png"
    write_diffuser_textures()
    bpy.context.window.scene = bpy.data.scenes["Twin-Post Floor Lamp"]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Office Lighting Drafts.blend"))


if __name__ == "__main__":
    build()
