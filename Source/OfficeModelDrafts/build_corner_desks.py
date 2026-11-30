"""Build left- and right-return variants of the office workstation desks."""

from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy
from mathutils import Matrix


SOURCE = Path(__file__).resolve().parent
sys.path.insert(0, str(SOURCE))
sys.dont_write_bytecode = True

import build_office_drafts as drafts
import build_workstation_furniture as workstation
from sync_furniture_meshes import PACKAGE, game_obj


# Main half-width and depth, and the return's inside edge, outside edge, and reach.
COMPACT = (.799, .399, .26, .799, 1.025)
BENCH = (.990, .499, .76, 1.27, 1.15)
MIRROR = Matrix.Diagonal((-1, 1, 1, 1))


def worktop(group, dimensions, material, edge, top, thickness):
    width, depth, inside, outside, reach = dimensions

    def ring(height, inset):
        return [
            (-width + inset, -depth + inset, height),
            (inside + inset, -depth + inset, height),
            (inside + inset, -reach + inset, height),
            (outside - inset, -reach + inset, height),
            (outside - inset, depth - inset, height),
            (-width + inset, depth - inset, height),
        ]

    bottom = top - thickness
    drafts.loft(group, "Continuous edge band",
                [ring(bottom, .008), ring(bottom + .008, 0), ring(top - .019, 0)],
                edge, cap_end=False)
    drafts.loft(group, "Continuous L worktop",
                [ring(top - .019, 0), ring(top - .006, 0), ring(top, .007)],
                material, cap_start=False)


def pedestal_return(group, x, y):
    frame = "Dull bronze"
    drafts.box(group, "Return header", (x, y, .538), (.406, .057, .062), frame, .005)
    drafts.box(group, "Return foot", (x, y, .032), (.408, .061, .047), frame, .005)
    for dx in (-.172, .172):
        drafts.box(group, "Return upright", (x + dx, y, .278), (.054, .054, .480), frame, .004)
        drafts.box(group, "Return glide", (x + dx, y, .007), (.064, .063, .014), "Black rubber", .002)


def cubicle_return(group, x, y):
    drafts.box(group, "Return end panel", (x, y, .306), (.456, .074, .556),
               "Off-white laminate", .010)
    drafts.box(group, "Return panel base", (x, y, .028), (.441, .065, .041),
               "Bench frame", .005)
    drafts.box(group, "Return floor glide", (x, y, .008), (.427, .059, .016),
               "Black rubber", .003)
    drafts.box(group, "Return privacy panel", (x + .203, y + .272, .391), (.044, .544, .365),
               "Bench frame", .005)


def writing_return(group, x, y):
    frame = "Dull bronze"
    drafts.box(group, "Return apron", (x, y, .575), (.411, .061, .046), frame, .005)
    drafts.box(group, "Return side apron", (x + .173, y + .274, .575), (.049, .553, .044),
               frame, .005)
    for side in (-1, 1):
        legs = []
        for height, width, splay in ((.014, .043, .014), (.071, .050, .012), (.582, .078, 0)):
            center_x, center_y = x + side * (.166 + splay), y - splay
            legs.append([(center_x + px, center_y + py, pz)
                         for px, py, pz in drafts.ring(width, -width / 2, width / 2, .006, height)])
        drafts.loft(group, "Tapered return leg", legs, frame)
        drafts.box(group, "Return glide", (x + side * .180, y - .014, .008),
                   (.043, .043, .016), "Black rubber", .003)


def crank_return(group, x, y):
    frame = "Bench frame"
    drafts.box(group, "Return T-foot", (x, y, .039), (.417, .104, .052), frame, .010)
    drafts.box(group, "Return telescoping sleeve", (x, y, .203), (.116, .097, .297), frame, .007)
    drafts.box(group, "Return sleeve collar", (x, y, .348), (.124, .104, .028), "Graphite detail", .005)
    drafts.box(group, "Return sliding leg", (x, y, .458), (.091, .071, .234), "Fixed silver", .005)
    drafts.box(group, "Return mounting bracket", (x, y, .566), (.403, .114, .041), frame, .005)
    for dx in (-.160, .160):
        drafts.box(group, "Return leveling glide", (x + dx, y, .009),
                   (.077, .089, .018), frame, .005)


def bench_return(group, x, y):
    frame = "Bench frame"
    drafts.box(group, "Return frame header", (x, y, .545), (.395, .066, .054), frame, .006)
    for side in (-1, 1):
        drafts.beam(group, "Splayed return leg", (x + side * .168, y, .022),
                    (x + side * .128, y, .544), (.049, .048), frame)
        drafts.box(group, "Return rubber foot", (x + side * .168, y, .012),
                   (.058, .066, .024), "Black rubber", .004)


def loop_return(group, x, y):
    frame = "Bench frame"
    for height in (.043, .552):
        drafts.box(group, "Return loop crossbar", (x, y, height), (.393, .051, .050), frame, .004)
    for dx in (-.171, .171):
        drafts.box(group, "Return loop upright", (x + dx, y, .297), (.051, .051, .510), frame, .004)
        drafts.box(group, "Return rubber pad", (x + dx, y, .010),
                   (.056, .057, .020), "Black rubber", .003)


STYLES = (
    ("Pedestal", drafts.build_pedestal, ("Oak worktop", "Chamfered front edge"),
     "Oak laminate", "Oak edge", .630, .060, COMPACT, pedestal_return),
    ("Cubicle Panel", workstation.build_cubicle_panel_desk, ("Laminate worktop", "Worktop edge band"),
     "Off-white laminate", "Laminate edge", .630, .055, COMPACT, cubicle_return),
    ("Writing", workstation.build_writing_desk, ("Thin writing worktop",),
     "Oak face", "Oak laminate", .630, .040, COMPACT, writing_return),
    ("Crank-Frame", workstation.build_crank_frame_desk, ("Laminate worktop", "Inset edge band"),
     "Off-white laminate", "Laminate edge", .630, .048, COMPACT, crank_return),
    ("Bench", drafts.build_bench, ("Worktop", "Inset underside edge"),
     "Off-white laminate", "Laminate edge", .630, .063, BENCH, bench_return),
    ("Steel Loop", workstation.build_steel_loop_bench, ("Thin laminate worktop", "Inset laminate edge"),
     "Off-white laminate", "Laminate edge", .6325, .048, BENCH, loop_return),
)


def mirror(group):
    for obj in group.objects:
        obj.location.x *= -1
        obj.rotation_euler = (MIRROR @ obj.rotation_euler.to_matrix().to_4x4() @ MIRROR).to_euler()
        if obj.type in {"MESH", "CURVE"}:
            obj.data.transform(MIRROR)
        if obj.type == "MESH":
            obj.data.flip_normals()


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    drafts.create_palette()
    with TemporaryDirectory(prefix="siee-corner-desks-") as directory:
        drafts.EXPORTS = Path(directory)
        for style, main, tops, material, edge, top, thickness, dimensions, support in STYLES:
            for hand in ("Right", "Left"):
                title = f"{style} Corner Desk ({hand})"
                filename = f"{style.replace('-', ' ').replace(' ', '_')}_Corner_Desk_{hand}"

                def model(group):
                    main(group)
                    for obj in tuple(group.objects):
                        if obj.name.split(".")[0] in tops:
                            bpy.data.objects.remove(obj, do_unlink=True)
                    worktop(group, dimensions, material, edge, top, thickness)
                    _, depth, inside, outside, reach = dimensions
                    x, y = (inside + outside) / 2, -(depth + reach) / 2
                    support(group, x, -reach + .104)
                    drafts.marker(group, "OnTable Return", (x, y, .64))
                    if hand == "Left":
                        mirror(group)

                scene, group = drafts.create_asset(title, filename, model)
                drafts.export_asset(scene, group, filename)
                mesh = drafts.EXPORTS / (filename + ".obj")
                (PACKAGE / "Models" / mesh.name).write_text(game_obj(mesh), encoding="utf-8")

                width = 2.96 if dimensions == BENCH else 2.42
                angle = -2.5 if hand == "Right" else 2.5
                drafts.studio(scene, (0, -.30, .32), (angle, -3.6, 2.9), width, (128, 128))
                scene.render.film_transparent = True
                scene.render.image_settings.color_mode = "RGBA"
                icon = filename + ".png"
                scene.render.filepath = str(PACKAGE / "Icons" / icon)
                for fixture in scene.collection.children[scene.name + " lighting"].objects:
                    if fixture.type == "MESH":
                        fixture.hide_render = True
                bpy.ops.render.render(write_still=True, scene=scene.name)
                scene.render.filepath = "//../Furniture/Enterprise Edition Office/Icons/" + icon

        bpy.context.window.scene = bpy.data.scenes["Pedestal Corner Desk (Right)"]
        bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Office Corner Desk Drafts.blend"))


if __name__ == "__main__":
    build()
