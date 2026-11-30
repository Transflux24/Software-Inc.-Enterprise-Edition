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


def build_flexible_gooseneck_desk_lamp(group):
    enamel, hardware = "Off-white laminate", "Bench frame"
    drafts.loft(group, "Low nonslip foot", [
        oval_layer(.000, .199, .235, .020),
        oval_layer(.007, .223, .253, .020),
    ], "Black rubber")
    drafts.loft(group, "Rounded white base", [
        oval_layer(.006, .217, .244, .020),
        oval_layer(.012, .234, .260, .020),
        oval_layer(.027, .229, .253, .020),
        oval_layer(.037, .183, .206, .023),
    ], enamel)
    drafts.disc(group, "Recessed touch button", (-.039, -.042, .037), .017, .003, hardware, sides=16)
    drafts.disc(group, "Ivory touch button cap", (-.039, -.042, .039), .012, .002, enamel, sides=16)
    drafts.disc(group, "Neck socket", (.050, .067, .041), .018, .014, hardware)

    points = [(.050, .067, .046), (.048, .064, .111), (.054, .043, .163),
              (.073, .010, .211), (.101, -.026, .260), (.121, -.061, .312),
              (.121, -.087, .370), (.108, -.108, .427), (.091, -.127, .483),
              (.089, -.148, .542), (.102, -.171, .607)]
    drafts.tube(group, "Flexible S-curve stem", points, .010, enamel, bevel_resolution=2)

    origin = (0, -.159, .595)
    rotation = (-.30, -.23, 0)
    shell = drafts.loft(group, "Tilted oval LED head", [
        oval_layer(-.013, .239, .102, 0),
        oval_layer(-.007, .251, .111, 0),
        oval_layer(.006, .244, .106, 0),
        oval_layer(.015, .210, .089, 0),
    ], enamel)
    shell.location = origin
    shell.rotation_euler = rotation
    diffuser = drafts.loft(group, "Oval opal LED lens", [
        oval_layer(-.019, .214, .080, 0),
        oval_layer(-.014, .228, .092, 0),
        oval_layer(-.009, .214, .081, 0),
    ], "Frosted ivory")
    diffuser.location = origin
    diffuser.rotation_euler = rotation
    diffuser["export_part"] = "diffuser"


def build_clamp_swing_arm_desk_lamp(group):
    case, hardware = "Off-white laminate", "Bench frame"
    x, y = -.095, .085
    drafts.box(group, "Clamp foot", (x, y, .009), (.082, .071, .018), hardware, .004)
    drafts.box(group, "Clamp upright", (x, .111, .039), (.056, .019, .065), case, .004)
    drafts.box(group, "Upper clamp jaw", (x, .085, .068), (.067, .065, .017), case, .004)
    drafts.disc(group, "Clamp thumbscrew", (x, .063, .031), .016, .022, hardware, sides=12)

    lower = Vector((-.095, .087, .084))
    elbow = Vector((.106, .010, .330))
    hinge = Vector((-.109, -.154, .593))
    for start, stop in ((lower, elbow), (elbow, hinge)):
        axis = stop - start
        offset = Vector((axis.z, 0, -axis.x)).normalized() * .011
        for side in (-1, 1):
            drafts.box(group, "Paired swing-arm rail", (start + stop) / 2 + side * offset,
                       (.011, .014, axis.length), case, .002, rotation=axis.to_track_quat("Z", "Y").to_euler())
    for index, joint in enumerate((lower, elbow, hinge)):
        drafts.disc(group, "Circular pivot housing", joint, .023 if index == 1 else .020,
                    .030, case, angle=tau / 4, sides=16)
        drafts.disc(group, "Exposed pivot pin", joint + Vector((0, -.016, 0)), .009,
                    .005, hardware, angle=tau / 4, sides=12)
    spring_start = lower.lerp(elbow, .18) + Vector((0, -.018, 0))
    travel = (elbow - lower) * .54
    radius_axis = Vector((travel.z, 0, -travel.x)).normalized()
    turns, steps = 9, 36
    spring = [spring_start + travel * (i / steps) + .0048 * (
        radius_axis * cos(tau * turns * i / steps) + Vector((0, sin(tau * turns * i / steps), 0)))
        for i in range(steps + 1)]
    drafts.tube(group, "Counterbalance spring", spring, .0016, hardware, bevel_resolution=1)

    drafts.box(group, "Lamp-head pivot collar", (-.117, -.157, .595), (.058, .055, .031), hardware, .006)
    drafts.box(group, "Slim black light bar", (.004, -.160, .591), (.300, .067, .030), case, .007)
    diffuser = drafts.box(group, "Recessed full-length LED strip", (.008, -.160, .576),
                          (.278, .052, .009), "Frosted ivory", .003)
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


def half_round_layer(height, width, shoulder, projection, back):
    half = width / 2
    arc = [(-half * cos(tau * i / 36), -shoulder - projection * sin(tau * i / 36), height)
           for i in range(19)]
    return arc + [(half, -back, height), (-half, -back, height)]


def build_frosted_cylinder_wall_sconce(group):
    metal = "Bench frame"
    drafts.box(group, "Slim rectangular backplate", (0, -.104, 0),
               (.118, .031, .291), metal, .003)
    for z in (-.124, .124):
        drafts.box(group, "Concealed cap bracket", (0, -.128, z), (.093, .021, .029), metal, .002)
        cap = drafts.loft(group, "Curved metal end cap", [
            half_round_layer(z - .019, .118, .148, .079, .126),
            half_round_layer(z - .016, .125, .148, .084, .123),
            half_round_layer(z + .016, .125, .148, .084, .123),
            half_round_layer(z + .019, .118, .148, .079, .126),
        ], metal)
        for face in cap.data.polygons:
            face.use_smooth = len(face.vertices) == 4

    diffuser = drafts.loft(group, "Frosted half-cylinder", [
        half_round_layer(-.111, .108, .146, .074, .128),
        half_round_layer(-.105, .115, .146, .080, .127),
        half_round_layer(.105, .115, .146, .080, .127),
        half_round_layer(.111, .108, .146, .074, .128),
    ], "Frosted ivory")
    for face in diffuser.data.polygons:
        face.use_smooth = len(face.vertices) == 4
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


def preview_finishes(group, colors):
    # The game meshes retain the paint masks exported before this pass.
    finishes = {}
    for key, hex_color in colors.items():
        material = drafts.MATERIALS[key].copy()
        material.name = f"{group.name} {key} preview"
        color = (*map(drafts.linear, drafts.rgb(hex_color)), 1)
        material.diffuse_color = color
        material.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = color
        finishes[key] = material
    for part in group.objects:
        material = part.data.materials[0]
        if material.name in finishes:
            part.data.materials[0] = finishes[material.name]


def export_compact_lamp(group, asset, part):
    # One smooth normal per vertex avoids duplicate vertices at every small bevel and bend.
    points, normals, faces = [], [], []
    swatches = list(drafts.PALETTE)
    uv = [f"vt {(index % 8 + .5) / 8:.6f} {(index // 8 + .5) / 8:.6f}"
          for index in range(len(swatches))]
    dependencies = bpy.context.evaluated_depsgraph_get()
    for obj in group.objects:
        if obj.get("export_part") != part:
            continue
        evaluated = obj.evaluated_get(dependencies)
        mesh = evaluated.to_mesh()
        matrix = evaluated.matrix_world
        normal_matrix = matrix.to_3x3().inverted().transposed()
        offset = len(points) + 1
        try:
            for vertex in mesh.vertices:
                x, y, z = matrix @ vertex.co
                nx, ny, nz = (normal_matrix @ vertex.normal).normalized()
                points.append(f"v {-x:.6f} {z:.6f} {-y:.6f}")
                normals.append(f"vn {-nx:.6f} {nz:.6f} {-ny:.6f}")
            mesh.calc_loop_triangles()
            for triangle in mesh.loop_triangles:
                swatch = swatches.index(mesh.materials[triangle.material_index].name) + 1
                indices = [offset + index for index in reversed(triangle.vertices)]
                faces.append("f " + " ".join(f"{index}/{swatch}/{index}" for index in indices))
        finally:
            evaluated.to_mesh_clear()
    if not 0 < len(points) <= 800:
        raise ValueError(f"{asset} has {len(points)} vertices, expected at most 800 per game mesh")
    model = "\n".join([f"o {asset}", *points, *normals, *uv, *faces, ""])
    (PACKAGE / "Models" / (asset + ".obj")).write_text(model, encoding="utf-8")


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
        ("Flexible_Gooseneck_Desk_Lamp", "Flexible Gooseneck Desk Lamp", build_flexible_gooseneck_desk_lamp,
         0, (0, -.052, .321), (1.25, -3.25, .75), .77),
        ("Clamp_Swing_Arm_Desk_Lamp", "Clamp Swing-Arm Desk Lamp", build_clamp_swing_arm_desk_lamp,
         0, (0, -.035, .306), (1.13, -3.45, .60), .73),
        ("Suspended_Louver_Strip", "Suspended Louver Strip", build_suspended_louver_strip,
         1.723, (0, 0, 1.858), (2.8, -1.48, -1.45), 1.79),
        ("Ribbed_Opal_Drum", "Ribbed Opal Drum", build_ribbed_opal_drum,
         1.666, (0, 0, 1.804), (2.1, -3.3, -1.7), .58),
        ("Capsule_Wall_Sconce", "Capsule Wall Sconce", build_capsule_wall_sconce,
         -.146, (0, -.151, 0), (2.2, -3.5, .88), .43),
        ("Frosted_Cylinder_Wall_Sconce", "Frosted Cylinder Wall Sconce", build_frosted_cylinder_wall_sconce,
         -.146, (0, -.156, 0), (2.05, -3.5, .54), .37),
        ("Twin_Post_Floor_Lamp", "Twin-Post Floor Lamp", build_twin_post_floor_lamp,
         0, (0, 0, .84), (1.4, -3.8, 1.38), 1.89),
        ("Brass_Ring_Floor_Puck", "Brass-Ring Floor Puck", build_brass_ring_floor_puck,
         0, (0, 0, .033), (1.1, -2.6, 2.40), .24),
    )
    with TemporaryDirectory(prefix="siee-lamps-") as directory:
        drafts.EXPORTS = Path(directory)
        for filename, title, model, bottom, center, view, size in models:
            scene, group = drafts.create_asset(title, filename, model)
            bpy.context.window.scene = scene
            for part, asset in ((None, filename), ("diffuser", filename + "_Diffuser")):
                if model in (build_flexible_gooseneck_desk_lamp, build_clamp_swing_arm_desk_lamp):
                    export_compact_lamp(group, asset, part)
                else:
                    drafts.export_asset(scene, group, asset, part, bottom_height=bottom)
                    mesh = drafts.EXPORTS / (asset + ".obj")
                    (PACKAGE / "Models" / mesh.name).write_text(game_obj(mesh), encoding="utf-8")
            if model is build_frosted_cylinder_wall_sconce:
                preview_finishes(group, {"Bench frame": "24282B"})
            elif model is build_flexible_gooseneck_desk_lamp:
                preview_finishes(group, {"Off-white laminate": "EBEAE2", "Bench frame": "C3CBC8"})
            elif model is build_clamp_swing_arm_desk_lamp:
                preview_finishes(group, {"Off-white laminate": "272C30", "Bench frame": "535C63"})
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
