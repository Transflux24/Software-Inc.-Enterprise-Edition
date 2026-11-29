"""Build the office plant styles in Blender 4.2."""

from math import cos, pi, sin, tau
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


PALETTE = {
    "Glazed ceramic": ("39787A", .24, 0),
    "Glazed rim": ("2E6163", .21, 0),
    "Terracotta": ("B27656", .71, 0),
    "Terracotta lip": ("9A654B", .64, 0),
    "Soil": ("4D3A2D", .89, 0),
    "Pebble": ("A38F73", .76, 0),
    "Jade stalk": ("6B6941", .65, 0),
    "Jade leaf": ("448555", .37, 0),
    "Young jade leaf": ("67A465", .39, 0),
    "Split-leaf stem": ("65814C", .64, 0),
    "Split leaf": ("2E7045", .47, 0),
    "Young split leaf": ("46854F", .50, 0),
    "Leaf underside": ("39684A", .60, 0),
    "Leaf midrib": ("76A062", .56, 0),
    "Neutral stage": ("A7AFB1", .82, 0),
    "Cactus rib": ("659050", .60, 0),
    "Cactus groove": ("476B42", .63, 0),
    "Golden spines": ("DAC89A", .72, 0),
    "Square planter": ("535B5B", .66, 0),
    "Square planter edge": ("464D4E", .56, 0),
    "ZZ stalk": ("5A7548", .64, 0),
    "ZZ leaflet": ("36714F", .33, 0),
    "Young ZZ leaflet": ("5B9254", .36, 0),
    "Palm planter": ("ADA58F", .67, 0),
    "Palm planter rim": ("89816C", .56, 0),
    "Palm cane": ("9C9257", .60, 0),
    "Palm cane node": ("7B7950", .65, 0),
    "Palm crest": ("829648", .55, 0),
    "Palm leaflet": ("3B784C", .42, 0),
    "Young palm leaflet": ("639C53", .45, 0),
}
PAINT = {
    "Glazed ceramic": "FF0000",
    "Glazed rim": "D40000",
    "Terracotta": "FF0000",
    "Terracotta lip": "DB0000",
    "Square planter": "FF0000",
    "Square planter edge": "DB0000",
    "Palm planter": "FF0000",
    "Palm planter rim": "CD0000",
}


def pot_layer(height, radius, depth=1, *, sides=24):
    return [(radius * cos(tau * i / sides), radius * depth * sin(tau * i / sides), height)
            for i in range(sides)]


def build_jade_pot(group):
    drafts.loft(group, "Glazed ceramic bowl", [
        pot_layer(0, .088, .89), pot_layer(.015, .096, .89),
        pot_layer(.033, .120, .89), pot_layer(.079, .132, .89),
        pot_layer(.124, .131, .89), pot_layer(.138, .124, .89),
    ], "Glazed ceramic", cap_end=False)
    drafts.loft(group, "Turned glazed lip", [
        pot_layer(.126, .130, .89), pot_layer(.137, .129, .89),
        pot_layer(.141, .122, .89), pot_layer(.135, .111, .89),
        pot_layer(.121, .112, .89),
    ], "Glazed rim", cap_start=False, cap_end=False)
    drafts.loft(group, "Soil surface", [pot_layer(.108, .113, .89), pot_layer(.121, .113, .89)], "Soil")
    for x, y, size in ((-.058, -.051, .010), (.031, -.061, .009), (.060, -.026, .007)):
        drafts.disc(group, "Fine top dressing", (x, y, .123), size, .005, "Pebble", sides=7)

    drafts.tube(group, "Short jade trunk", [(0, .006, .118), (.010, .005, .171), (-.005, .006, .222)],
                .018, "Jade stalk", bevel_resolution=1)
    branches = (
        ((-.004, .008, .168), (-.071, .021, .244), (-.121, .015, .370), -.92, .101),
        ((.005, .002, .194), (.016, -.026, .301), (.005, -.029, .447), .14, .116),
        ((.012, .028, .174), (.089, .042, .250), (.121, .043, .360), .67, .099),
        ((0, -.004, .169), (-.032, -.061, .230), (-.043, -.086, .318), -.08, .078),
        ((.003, .018, .179), (.038, .066, .260), (.050, .089, .375), .12, .071),
    )
    for start, elbow, tip, twist, span in branches:
        drafts.tube(group, "Forked jade stalk", (start, elbow, tip), .009, "Jade stalk", bevel_resolution=1)
        for tier, fraction in enumerate((.06, .32, .63, .96)):
            root = Vector(elbow).lerp(Vector(tip), fraction)
            angle = twist + tier * 1.22
            for side in (-1, 1):
                length = span - .010 * tier
                rise = .024 + .006 * tier
                end = root + Vector((side * length * cos(angle), side * length * sin(angle), rise))
                young = tier == 3
                width = (.62 if young else .86) + (end - root).length * 2.2
                add_oval_leaf(group, root, end, "Young jade leaf" if young else "Jade leaf", width, 1)


def add_oval_leaf(group, root, tip, material, width_scale, thickness_scale):
    forward = (tip - root).normalized()
    across = Vector((0, 0, 1)).cross(forward).normalized()
    up = forward.cross(across)
    rings = []
    for fraction, width, thickness in ((0, .006, .003), (.32, .024, .008),
                                       (.68, .029, .010), (.92, .017, .006), (1, .004, .003)):
        center = root.lerp(tip, fraction)
        rings.append([
            tuple(center + across * (width_scale * width * cos(tau * i / 6)) +
                  up * (thickness_scale * thickness * sin(tau * i / 6)))
            for i in range(6)
        ])
    drafts.loft(group, material, rings, material)


def build_split_leaf_planter(group):
    drafts.loft(group, "Tapered terracotta pot", [
        pot_layer(0, .148), pot_layer(.013, .162), pot_layer(.141, .190), pot_layer(.180, .205),
    ], "Terracotta", cap_end=False)
    drafts.loft(group, "Rolled terracotta lip", [
        pot_layer(.148, .197), pot_layer(.160, .211), pot_layer(.189, .213),
        pot_layer(.202, .203), pot_layer(.194, .184), pot_layer(.169, .183),
    ], "Terracotta lip", cap_start=False, cap_end=False)
    drafts.loft(group, "Recessed soil", [pot_layer(.151, .185), pot_layer(.168, .185)], "Soil")
    fronds = (
        (-1.60, .116, .323, .219, .118, -.18),
        (-2.58, .108, .393, .212, .117, .12),
        (-.39, .118, .386, .212, .115, -.02),
        (.46, .104, .457, .196, .109, .25),
        (2.69, .102, .497, .190, .101, .21),
        (1.56, .078, .502, .184, .098, .36),
        (.97, .096, .306, .178, .087, -.10),
        (-2.05, .065, .499, .155, .074, .26),
    )
    for index, (angle, reach, height, length, width, rise) in enumerate(fronds):
        radial = Vector((cos(angle), sin(angle), 0))
        base = radial * reach + Vector((0, 0, height))
        drafts.tube(group, "Arched petiole", [
            radial * .025 + Vector((0, 0, .165)),
            radial * (reach * .43) + Vector((0, 0, height * .63 + .051)),
            base,
        ], .008, "Split-leaf stem", bevel_resolution=1)
        add_split_blade(group, base, radial, length, width, rise,
                        "Young split leaf" if index in (4, 5, 7) else "Split leaf")


def add_split_blade(group, base, radial, length, width, rise, material):
    forward = (radial + Vector((0, 0, rise))).normalized()
    across = Vector((-radial.y, radial.x, 0))
    up = forward.cross(across)
    profile = (
        (0, .05, .04), (.12, .51, .48), (.26, .97, 1), (.32, .18, .86),
        (.39, .90, .20), (.48, .98, .93), (.55, .20, .82), (.60, .81, .17),
        (.66, .84, .80), (.73, .20, .69), (.78, .58, .22), (.86, .49, .49),
        (.95, .25, .23), (1, .013, .013),
    )
    ridge = [base + forward * (length * fraction) + up * (.014 * sin(pi * fraction))
             for fraction, _, _ in profile]
    top = [tuple(point) for middle, (_, left, right) in zip(ridge, profile) for point in (
        middle - across * (width * left) - up * (.014 * left),
        middle,
        middle + across * (width * right) - up * (.014 * right),
    )]
    faces = []
    for i in range(0, len(top) - 3, 3):
        faces.extend(((i, i + 3, i + 4, i + 1), (i + 1, i + 4, i + 5, i + 2)))
    count = len(top)
    vertices = top + [tuple(Vector(point) - up * .0018) for point in top]
    blade = drafts.mesh_object(group, "Split monstera blade", vertices,
                              faces + [tuple(i + count for i in reversed(face)) for face in faces], material)
    blade.data.materials.append(drafts.MATERIALS["Leaf underside"])
    for face in list(blade.data.polygons)[len(faces):]:
        face.material_index = 1
    drafts.tube(group, "Raised leaf midrib", [point + up * .001 for point in ridge[::3]],
                .0028, "Leaf midrib")


def build_barrel_cactus(group):
    drafts.loft(group, "Terracotta cup", [
        pot_layer(0, .081), pot_layer(.014, .087),
        pot_layer(.131, .112), pot_layer(.150, .113),
    ], "Terracotta", cap_end=False)
    drafts.loft(group, "Folded terracotta lip", [
        pot_layer(.122, .110), pot_layer(.132, .119), pot_layer(.153, .120),
        pot_layer(.166, .112), pot_layer(.157, .101), pot_layer(.143, .100),
    ], "Terracotta lip", cap_start=False, cap_end=False)
    drafts.loft(group, "Gravel soil", [pot_layer(.135, .103), pot_layer(.148, .103)], "Soil")
    for x, y, size in ((-.078, -.034, .012), (.081, -.043, .008), (.041, .088, .011)):
        drafts.disc(group, "Gravel chip", (x, y, .149), size, .007, "Pebble", sides=6)

    rings = []
    for z, radius in ((.145, .043), (.171, .077), (.223, .102), (.284, .111),
                      (.344, .097), (.389, .071), (.413, .035), (.419, .012)):
        rings.append([(radius * (1, .955, .871, .955)[i % 4] * cos(tau * i / 48),
                       radius * (1, .955, .871, .955)[i % 4] * sin(tau * i / 48), z)
                      for i in range(48)])
    globe = drafts.loft(group, "Twelve ribbed faces", rings, "Cactus rib")
    globe.data.materials.append(drafts.MATERIALS["Cactus groove"])
    for face in list(globe.data.polygons)[1:-1]:
        face.material_index = int((face.index - 1) % 4 in (1, 2))

    vertices, faces = [], []
    for z, radius in ((.223, .102), (.284, .111), (.344, .097), (.389, .071)):
        for i in range(12):
            angle = tau * i / 12
            point = Vector((radius * cos(angle), radius * sin(angle), z))
            outward = Vector((cos(angle), sin(angle), 0))
            sideways = Vector((-sin(angle), cos(angle), 0))
            for direction in (sideways * .68 + Vector((0, 0, .77)),
                              -sideways * .62 + Vector((0, 0, .77)), Vector((0, 0, -1))):
                origin = point + outward * .001
                tip = origin + outward * .009 + direction * .011
                a = len(vertices)
                vertices.extend(tuple(v) for v in (origin - sideways * .0021,
                                                     origin + sideways * .0021, tip))
                faces.extend(((a, a + 1, a + 2), (a + 2, a + 1, a)))
    drafts.mesh_object(group, "Small golden spine clusters", vertices, faces, "Golden spines")


def build_square_zz_planter(group):
    drafts.loft(group, "Tapered square planter", [
        drafts.ring(.308, -.146, .146, .024, 0),
        drafts.ring(.321, -.152, .152, .025, .014),
        drafts.ring(.382, -.181, .181, .027, .191),
        drafts.ring(.389, -.184, .184, .027, .213),
    ], "Square planter", cap_end=False)
    drafts.loft(group, "Formed upper rim", [
        drafts.ring(.381, -.180, .180, .026, .186),
        drafts.ring(.400, -.190, .190, .027, .203),
        drafts.ring(.397, -.188, .188, .027, .223),
        drafts.ring(.366, -.171, .171, .025, .220),
        drafts.ring(.357, -.166, .166, .025, .198),
    ], "Square planter edge", cap_start=False, cap_end=False)
    drafts.loft(group, "Recessed soil", [
        drafts.ring(.362, -.168, .168, .025, .180),
        drafts.ring(.362, -.168, .168, .025, .200),
    ], "Soil")
    stems = (
        ((-.025, -.028, .198), (-.068, -.073, .321), (-.139, -.126, .510), -.84),
        ((.023, -.009, .198), (.079, -.040, .374), (.140, -.072, .561), -.25),
        ((-.013, .021, .198), (-.043, .051, .426), (-.073, .082, .619), 2.42),
        ((.025, .025, .198), (.064, .082, .348), (.111, .143, .520), 1.13),
        ((-.033, .001, .198), (-.097, .014, .328), (-.184, .034, .502), 3.02),
    )
    for index, (start, elbow, tip, yaw) in enumerate(stems):
        drafts.tube(group, "Arched ZZ stalk", (start, elbow, tip), .008, "ZZ stalk", bevel_resolution=1)
        transverse = Vector((-sin(yaw), cos(yaw), 0))
        forward = Vector((cos(yaw), sin(yaw), 0))
        for tier, fraction in enumerate((.02, .28, .55, .80)):
            for side in (-1, 1):
                root = Vector(elbow).lerp(Vector(tip), fraction + (.04 if side > 0 else 0))
                end = root + transverse * (side * (.091 - .010 * tier)) + forward * .034 + Vector((0, 0, .035))
                add_oval_leaf(group, root, end, "Young ZZ leaflet" if index == 2 or tier == 3 else "ZZ leaflet",
                              .80, .56)
        crown = Vector(tip)
        end = crown + forward * .060 + Vector((0, 0, .013))
        add_oval_leaf(group, crown, end, "Young ZZ leaflet", .72, .53)


def build_cane_palm(group):
    drafts.loft(group, "Tapered stone planter", [
        pot_layer(0, .145), pot_layer(.012, .153), pot_layer(.035, .155),
        pot_layer(.211, .195), pot_layer(.248, .197),
    ], "Palm planter", cap_end=False)
    drafts.loft(group, "Rounded planter rim", [
        pot_layer(.224, .194), pot_layer(.235, .203), pot_layer(.253, .202),
        pot_layer(.260, .193), pot_layer(.254, .178), pot_layer(.233, .177),
    ], "Palm planter rim", cap_start=False, cap_end=False)
    drafts.loft(group, "Recessed soil", [pot_layer(.213, .178), pot_layer(.236, .178)], "Soil")

    canes = (
        ((-.038, -.017, .231), (-.059, -.030, 1.404), (
            (-.11, .215, .118, .035), (1.34, .208, .147, .025),
            (2.93, .172, .100, .042), (-1.41, .177, .137, .056),
            (.59, .198, .105, .071),
        )),
        ((.049, -.012, .231), (.087, -.033, 1.233), (
            (-.56, .186, .095, .058), (.71, .169, .129, .057),
            (1.74, .165, .090, .031), (-2.34, .194, .075, .073),
            (2.89, .207, .092, .072),
        )),
        ((.001, .057, .231), (.023, .098, 1.066), (
            (1.37, .167, .101, .066), (2.49, .212, .103, .107),
            (-.83, .195, .108, .049), (-2.60, .179, .111, .073),
            (-1.62, .200, .126, .084),
        )),
    )
    for index, (root, crown, fronds) in enumerate(canes):
        bottom, top = Vector(root), Vector(crown)
        rings = []
        for step in range(12):
            t = step / 11
            point = bottom.lerp(top, t)
            point.x -= .022 * sin(pi * t)
            rings.append([(x + point.x, y + point.y, z)
                          for x, y, z in pot_layer(point.z, .017 - .005 * t, sides=10)])
            if step in (1, 2, 4, 5, 7, 8, 10):
                drafts.disc(group, "Cane growth node", point, .019 - .005 * t, .011,
                            "Palm cane node", sides=8)
        drafts.loft(group, "Tapered cane", rings, "Palm cane")
        drafts.tube(group, "Green crownshaft", [top - Vector((0, 0, .083)), top + Vector((0, 0, .023))],
                    .014, "Palm crest", bevel_resolution=1)
        for yaw, reach, rise, fall in fronds:
            add_palm_frond(group, top, yaw, reach, rise, fall,
                           "Young palm leaflet" if index == 0 else "Palm leaflet")


def add_palm_frond(group, crown, yaw, reach, rise, fall, material):
    radial = Vector((cos(yaw), sin(yaw), 0))
    side = Vector((-sin(yaw), cos(yaw), 0))
    up = Vector((0, 0, 1))

    def spine(t):
        return crown + radial * (reach * t) + up * (rise * sin(t * pi * .69) - fall * t * t)

    drafts.tube(group, "Arched palm rachis", [spine(i / 8) for i in range(9)],
                .0036, "Palm crest")
    vertices, faces = [], []
    for t, span in ((.19, .065), (.31, .073), (.46, .069), (.61, .057), (.74, .045), (.86, .029)):
        for sign in (-1, 1):
            root = spine(t + (.018 if sign > 0 else 0))
            tip = root + sign * span * side + span * .56 * radial - span * .24 * up
            add_palm_leaflet(vertices, faces, root, tip, .016 * (1 - .55 * t))
    add_palm_leaflet(vertices, faces, spine(.86), spine(1), .011)
    drafts.mesh_object(group, "Paired palm leaflets", vertices, faces, material)


def add_palm_leaflet(vertices, faces, root, tip, width):
    tangent = (tip - root).normalized()
    side = Vector((0, 0, 1)).cross(tangent).normalized()
    normal = tangent.cross(side)
    shoulder = root.lerp(tip, .38)
    taper = root.lerp(tip, .72)
    outline = (root, shoulder - side * width, taper - side * width * .59,
               tip, taper + side * width * .59, shoulder + side * width)
    start = len(vertices)
    vertices.extend(tuple(point) for point in outline)
    vertices.extend(tuple(v) for v in (root.lerp(tip, .45) + normal * .004,
                                      root.lerp(tip, .45) - normal * .002))
    for i in range(6):
        end = start + (i + 1) % 6
        faces.extend(((start + i, end, start + 6), (end, start + i, start + 7)))


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    drafts.PALETTE = PALETTE
    drafts.create_palette()
    drafts.write_palette(PACKAGE / "Textures" / "OfficePlantPalette.png",
                         (PAINT.get(name, info[0]) for name, info in PALETTE.items()))
    drafts.write_palette(PACKAGE / "Textures" / "OfficePlantExtra.png",
                         (f"{round((1 - info[1]) * 255):02X}00{'FF' if name in PAINT else '00'}"
                          for name, info in PALETTE.items()))
    styles = (
        ("Glazed_Jade_Pot", "Glazed Jade Pot", build_jade_pot, .265, .66),
        ("Low_Split_Leaf_Planter", "Low Split-Leaf Planter", build_split_leaf_planter, .304, .92),
        ("Terracotta_Barrel_Cactus", "Terracotta Barrel Cactus", build_barrel_cactus, .222, .51),
        ("Square_ZZ_Planter", "Square ZZ Planter", build_square_zz_planter, .322, .81),
        ("Cane_Palm", "Cane Palm", build_cane_palm, .81, 1.78),
    )
    with TemporaryDirectory(prefix="siee-office-plants-") as directory:
        drafts.EXPORTS = Path(directory)
        for filename, title, model, center, width in styles:
            scene, group = drafts.create_asset(title, filename, model)
            drafts.export_asset(scene, group, filename)
            mesh = drafts.EXPORTS / (filename + ".obj")
            (PACKAGE / "Models" / mesh.name).write_text(game_obj(mesh), encoding="utf-8")
            drafts.studio(scene, (0, 0, center), (-1.65, -3.5, 2.05), width, (128, 128))
            for fixture in scene.collection.children[scene.name + " lighting"].objects:
                if fixture.type == "MESH":
                    fixture.hide_render = True
            scene.render.film_transparent = True
            scene.render.image_settings.color_mode = "RGBA"
            scene.render.filepath = str(PACKAGE / "Icons" / (filename + ".png"))
            bpy.ops.render.render(write_still=True, scene=scene.name)
            scene.render.filepath = "//../Furniture/Enterprise Edition Office/Icons/" + filename + ".png"
        bpy.context.window.scene = bpy.data.scenes["Cane Palm"]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Office Plant Drafts.blend"))


if __name__ == "__main__":
    build()
