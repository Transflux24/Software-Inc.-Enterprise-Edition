"""Build the workstation desk and chair styles with Blender 4.2."""

from math import copysign, cos, pi, radians, sin
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy


SOURCE = Path(__file__).resolve().parent
sys.path.insert(0, str(SOURCE))
sys.dont_write_bytecode = True

import build_office_drafts as drafts
from sync_furniture_meshes import PACKAGE, game_obj


def desk_markers(group):
    for x in (-.5, 0, .5):
        drafts.marker(group, "OnTable", (x, 0, .64))
    drafts.marker(group, "OnDesk", (0, 0, .64))
    drafts.marker(group, "AtTable", (0, -.60, 0), pi)


def build_cubicle_panel_desk(group):
    laminate = "Off-white laminate"
    edge = "Laminate edge"
    frame = "Bench frame"
    drafts.box(group, "Laminate worktop", (0, 0, .607), (1.598, .798, .046), laminate, .009)
    drafts.box(group, "Worktop edge band", (0, 0, .582), (1.580, .779, .016), edge, .005)
    for x in (-.734, .734):
        drafts.box(group, "Full end panel", (x, .012, .300), (.092, .719, .568), laminate, .010)
        drafts.box(group, "Recessed panel base", (x, .012, .030), (.082, .692, .044), frame, .006)
        drafts.box(group, "Floor glide", (x, .012, .008), (.066, .656, .016), "Black rubber", .003)

    drafts.box(group, "Recessed modesty panel", (0, .322, .386), (1.388, .047, .364), frame, .006)
    drafts.box(group, "Cable rail", (0, .281, .519), (1.310, .052, .038), frame, .005)
    drafts.box(group, "Inset cable slot", (0, .280, .521), (.330, .056, .014), "Black rubber", .003)
    desk_markers(group)


def build_writing_desk(group):
    top = "Oak face"
    frame = "Dull bronze"
    drafts.loft(group, "Thin writing worktop", [
        drafts.ring(1.564, -.382, .382, .051, .590),
        drafts.ring(1.598, -.399, .399, .052, .601),
        drafts.ring(1.598, -.399, .399, .052, .623),
        drafts.ring(1.584, -.392, .392, .051, .630),
    ], top)
    for x in (-.683, .683):
        drafts.box(group, "Side apron", (x, 0, .575), (.065, .633, .046), frame, .006)
        for y in (-.309, .309):
            leg = []
            for height, width, splay in ((.014, .043, .014), (.071, .050, .012), (.582, .084, 0)):
                cx = x + copysign(splay, x)
                cy = y + copysign(splay, y)
                leg.append([(vx + cx, vy + cy, z)
                            for vx, vy, z in drafts.ring(width, -width / 2, width / 2, .006, height)])
            drafts.loft(group, "Tapered square leg", leg, frame)
            foot = (x + copysign(.014, x), y + copysign(.014, y), .008)
            drafts.box(group, "Glide", foot, (.043, .043, .016), "Black rubber", .003)
    drafts.box(group, "Rear apron", (0, .294, .573), (1.335, .052, .047), frame, .005)
    drafts.box(group, "Front apron", (0, -.317, .575), (1.335, .055, .043), frame, .004)
    drafts.box(group, "Pencil drawer reveal", (0, -.347, .569), (.409, .012, .042), "Graphite detail", .003)
    drafts.box(group, "Pencil drawer front", (0, -.358, .569), (.396, .019, .035), "Oak laminate", .006)
    drafts.box(group, "Recessed pull", (0, -.368, .568), (.091, .003, .007), "Drawer hardware", .002)
    desk_markers(group)


def build_crank_frame_desk(group):
    frame = "Bench frame"
    drafts.box(group, "Laminate worktop", (0, 0, .610), (1.598, .798, .040), "Off-white laminate", .009)
    drafts.box(group, "Inset edge band", (0, .004, .583), (1.556, .757, .018), "Laminate edge", .004)
    for x in (-.650, .650):
        drafts.box(group, "T-foot", (x, .018, .039), (.109, .676, .052), frame, .011)
        for y in (-.262, .298):
            drafts.box(group, "Leveling glide", (x, y, .009), (.090, .074, .018), "Black rubber", .004)
        drafts.box(group, "Telescoping sleeve", (x, .037, .203), (.097, .119, .297), frame, .008)
        drafts.box(group, "Column collar", (x, .037, .348), (.105, .127, .028), "Graphite detail", .005)
        drafts.box(group, "Sliding leg", (x, .037, .458), (.071, .092, .234), "Fixed silver", .005)
        drafts.box(group, "Worktop bracket", (x, .019, .566), (.114, .555, .041), frame, .006)
    drafts.box(group, "Rear crank linkage", (0, .228, .508), (1.296, .052, .054), frame, .006)
    drafts.box(group, "Crank gearbox", (.566, -.289, .551), (.114, .120, .046), frame, .007)
    crank = drafts.tube(group, "Folded crank", [
        (.565, -.310, .534), (.565, -.373, .534), (.576, -.385, .534),
        (.627, -.385, .533), (.641, -.378, .527), (.641, -.378, .498),
    ], .009, "Fixed silver", 2)
    crank.data.splines[0].use_smooth = True
    drafts.box(group, "Crank grip", (.641, -.378, .499), (.026, .029, .055), "Graphite detail", .009)
    desk_markers(group)


def build_steel_loop_bench(group):
    frame = "Bench frame"
    drafts.box(group, "Thin laminate worktop", (0, 0, .6135), (1.980, .998, .038), "Off-white laminate", .009)
    drafts.box(group, "Inset laminate edge", (0, .003, .590), (1.942, .957, .014), "Laminate edge", .005)
    for x in (-.880, .880):
        outer = [(-.420, .020), (.420, .020), (.420, .583), (-.420, .583)]
        inner = [(-.370, .069), (.370, .069), (.370, .540), (-.370, .540)]
        # Each end frame is a single square-tube loop with a continuous rim.
        vertices = [(x + side * .026, y, z) for side in (-1, 1) for y, z in (*outer, *inner)]
        faces = []
        for i in range(4):
            next_i = (i + 1) % 4
            faces.extend((
                (i, i + 4, next_i + 4, next_i),
                (i + 8, next_i + 8, next_i + 12, i + 12),
                (i, next_i, next_i + 8, i + 8),
                (i + 4, i + 12, next_i + 12, next_i + 4),
            ))
        loop = drafts.mesh_object(group, "Welded rectangular steel loop", vertices, faces, frame)
        bevel = loop.modifiers.new("Square tube edge radius", "BEVEL")
        bevel.width = .005
        bevel.segments = 2
        for y in (-.320, .320):
            drafts.box(group, "Leveling glide", (x, y, .010), (.057, .077, .020), "Black rubber", .004)
    drafts.box(group, "Rear cross rail", (0, .343, .505), (1.735, .059, .055), frame, .005)
    drafts.box(group, "Under-top cable raceway", (0, .291, .553), (1.475, .110, .048), frame, .007)
    drafts.box(group, "Inset raceway opening", (0, .235, .552), (1.380, .010, .019), "Black rubber", .002)
    for x in (-.5, .5):
        drafts.box(group, "Rear cable slot", (x, .390, .632), (.093, .034, .003), "Black rubber", .003)
        drafts.marker(group, "OnTable", (x, 0, .64))
    drafts.marker(group, "OnDesk", (0, 0, .64))
    for x in (-.5, 0, .5):
        drafts.marker(group, "AtTable", (x, -.70, 0), pi)


def build_tubular_sled_chair(group):
    frame = "Perforated aluminum"
    # Front faces Blender -Y. The stock chair's seated anchor is at Z = .395.
    for x in (-.172, .172):
        runner = drafts.tube(group, "Bent steel runner", [(x, y, z) for y, z in (
            (.035, .377), (-.080, .377), (-.111, .366), (-.129, .346),
            (-.156, .063), (-.151, .040), (-.135, .025), (-.111, .020),
            (.142, .020), (.167, .026), (.183, .041), (.187, .064),
            (.153, .366), (.164, .478), (.198, .642),
        )], .014, frame, bevel_resolution=2)
        runner.data.splines[0].use_smooth = True
        for y in (-.099, .135):
            drafts.box(group, "Runner glide", (x, y, .008), (.038, .054, .016), "Black rubber", .004)

    drafts.tube(group, "Seat cross tube", [(-.171, .112, .342), (.171, .112, .342)], .012, frame, 2)
    drafts.loft(group, "Seat shell", [
        drafts.ring(.329, -.111, .143, .034, .338),
        drafts.ring(.353, -.125, .149, .036, .353),
        drafts.ring(.349, -.121, .146, .036, .364),
    ], "Graphite detail")
    seat_rings = [
        drafts.ring(.339, -.118, .145, .036, .357),
        drafts.ring(.356, -.128, .153, .040, .368),
        drafts.ring(.327, -.111, .138, .040, .383),
    ]
    # Pitch the cushion to follow the stock seat surface under the working pose.
    drafts.loft(group, "Seat pad", [[(x, y, z - .075 * y) for x, y, z in ring]
                                    for ring in seat_rings], "Sage plastic")
    tilt = (radians(-12), 0, 0)
    drafts.box(group, "Back shell", (0, .169, .540), (.354, .029, .200), "Graphite detail", .014, tilt)
    drafts.box(group, "Back pad", (0, .146, .540), (.330, .046, .188), "Sage plastic", .018, tilt)
    drafts.marker(group, "Stock seated anchor", (0, .070, .395))


def build_molded_shell_chair(group):
    frame = "Graphite plastic"
    shell_rows = (
        (-.139, .345, .330, .002, .005),
        (-.118, .352, .388, -.006, .013),
        (-.025, .343, .394, .003, .024),
        (.098, .339, .368, -.004, .032),
        (.172, .380, .354, -.019, .031),
        (.202, .454, .367, -.023, .016),
        (.217, .560, .401, -.022, .006),
        (.228, .682, .407, -.019, -.007),
        (.230, .731, .344, -.014, -.016),
        (.231, .747, .247, -.010, -.012),
    )
    spans = (-1.0, -.60, 0.0, .60, 1.0)
    vertices = [(span * width / 2, y + sweep * span ** 2, z + lift * span ** 2)
                for y, z, width, sweep, lift in shell_rows for span in spans]
    stride = len(spans)
    faces = [(i, i + 1, i + stride + 1, i + stride)
             for i in range(len(vertices) - stride) if i % stride < stride - 1]
    shell = drafts.mesh_object(group, "Continuous molded seat and back", vertices, faces, "Frosted ivory")
    for face in shell.data.polygons:
        face.use_smooth = True
    solidify = shell.modifiers.new("Shell thickness", "SOLIDIFY")
    solidify.thickness = .017
    edge = shell.modifiers.new("Soft shell rim", "BEVEL")
    edge.width = .004
    edge.segments = 2

    cushion_rings = [
        drafts.ring(.301, -.108, .137, .038, .348),
        drafts.ring(.326, -.119, .147, .044, .368),
        drafts.ring(.305, -.104, .133, .047, .383),
    ]
    drafts.loft(group, "Inset upholstered pad", [[(x, y, z - .075 * y) for x, y, z in ring]
                                               for ring in cushion_rings], "Oxblood plastic")
    for x in (-1, 1):
        for top_y, foot_y in ((-.092, -.157), (.094, .173)):
            foot_x = x * .176
            leg = drafts.tube(group, "Splayed tubular leg",
                              [(x * .113, top_y, .331), (foot_x, foot_y, .018)], .014, frame, 2)
            leg.data.splines[0].use_smooth = True
            drafts.box(group, "Leg glide", (foot_x, foot_y, .009), (.034, .037, .018), "Black rubber", .005)
    drafts.box(group, "Shell mounting plate", (0, .002, .318), (.237, .225, .023), frame, .009)
    drafts.marker(group, "Stock seated anchor", (0, .070, .395))


def build_split_back_mesh_chair(group):
    frame = "Graphite plastic"
    fabric = "Navy plastic"
    drafts.disc(group, "Swivel hub", (0, .048, .092), .060, .044, frame)
    for index in range(5):
        angle = index * 2 * pi / 5
        x, y = sin(angle), cos(angle)
        end = (x * .194, .048 + y * .194, .053)
        drafts.beam(group, "Swivel base spoke", (x * .046, .048 + y * .046, .092), end,
                    (.042, .028), frame)
        drafts.box(group, "Caster", (end[0], end[1], .023), (.033, .036, .046), "Black rubber", .007,
                   (0, 0, -angle))
    drafts.disc(group, "Seat lift", (0, .048, .221), .032, .223, "Fixed silver")
    drafts.disc(group, "Lift sleeve", (0, .048, .184), .042, .136, frame)
    drafts.box(group, "Seat mount", (0, .050, .326), (.265, .229, .044), frame, .006)
    seat_rings = [
        drafts.ring(.325, -.103, .151, .042, .339),
        drafts.ring(.381, -.122, .162, .052, .358),
        drafts.ring(.380, -.122, .162, .052, .371),
        drafts.ring(.348, -.108, .149, .055, .383),
    ]
    drafts.loft(group, "Woven seat pad",
                [[(x, y, z - .075 * y) for x, y, z in ring] for ring in seat_rings], fabric)
    drafts.beam(group, "Back support", (0, .133, .329), (0, .217, .563), (.062, .047), frame)
    drafts.box(group, "Lumbar support", (0, .199, .528), (.302, .048, .070), frame, .016,
               (radians(-9), 0, 0))

    def back_point(x, z):
        return x, .229 + .105 * (z - .680), z

    for center in (-.099, .099):
        left, right = center - .076, center + .076
        bottom, top = .559, .871
        profile = [
            (left + .017, bottom), (right - .017, bottom), (right, bottom + .020),
            (right, top - .023), (right - .020, top), (left + .020, top),
            (left, top - .023), (left, bottom + .020), (left + .017, bottom),
        ]
        drafts.tube(group, "Separate mesh frame", [back_point(x, z) for x, z in profile], .012, frame, 2)
        for step in range(6):
            x = left + .013 + step * .025
            drafts.tube(group, "Vertical mesh strand", [back_point(x, bottom + .016), back_point(x, top - .016)],
                        .0038, fabric)
        for step in range(11):
            z = bottom + .026 + step * .026
            drafts.tube(group, "Horizontal mesh strand", [back_point(left + .005, z), back_point(right - .005, z)],
                        .0038, fabric)
    drafts.marker(group, "Stock seated anchor", (0, .070, .395))


def build_ribbed_executive_chair(group):
    frame = "Perforated aluminum"
    leather = "Oxblood plastic"
    piping = "Oxblood shadow"
    drafts.disc(group, "Swivel hub", (0, .056, .109), .073, .059, frame, sides=12)
    for index in range(5):
        angle = index * 2 * pi / 5
        x, y = sin(angle), cos(angle)
        drafts.beam(group, "Swivel base spoke", (x * .050, .056 + y * .050, .107),
                    (x * .238, .056 + y * .238, .061), (.049, .040), frame)
        position = (x * .237, .056 + y * .237, .028)
        drafts.box(group, "Recessed caster", position, (.048, .045, .056), "Black rubber", .009,
                   (0, 0, -angle))
    drafts.disc(group, "Gas lift", (0, .056, .219), .033, .224, frame)
    drafts.disc(group, "Lift sleeve", (0, .056, .182), .043, .125, "Graphite detail")
    drafts.box(group, "Seat support", (0, .040, .328), (.268, .241, .044), "Graphite detail", .009)
    seat_rings = [
        drafts.ring(.354, -.117, .180, .046, .339),
        drafts.ring(.418, -.137, .184, .057, .359),
        drafts.ring(.426, -.138, .185, .058, .381),
        drafts.ring(.388, -.122, .168, .054, .402),
    ]
    drafts.loft(group, "Sewn seat cushion",
                [[(x, y, z - .079 * y) for x, y, z in ring] for ring in seat_rings], leather)

    back = ((0, .227, .707), radians(-8))
    back_panel = drafts.framed_box(group, "Upholstered back shell", back, (0, .035, 0),
                                  (.411, .058, .548), piping, .026)
    back_panel.modifiers[0].segments = 2
    for height, width, depth in ((-.221, .376, .065), (-.114, .434, .071), (-.007, .451, .077),
                                 (.100, .441, .080), (.207, .406, .087)):
        roll = drafts.framed_box(group, "Horizontal leather rib", back, (0, -.013, height),
                                 (width, depth, .103), leather, .023)
        roll.modifiers[0].segments = 2
    drafts.framed_box(group, "Backplate spine", back, (0, .068, -.090), (.097, .015, .309), frame, .008)

    for x in (-.229, .229):
        arm = drafts.tube(group, "Slim steel loop arm", [(x, y, z) for y, z in (
            (.160, .373), (.191, .403), (.207, .542), (.201, .562), (.185, .572),
            (-.059, .572), (-.081, .561), (-.091, .542), (-.069, .398), (-.046, .374),
        )], .012, frame, bevel_resolution=2)
        arm.data.splines[0].use_smooth = True
        drafts.box(group, "Inset arm pad", (x, .051, .578), (.041, .192, .025), piping, .009)
    drafts.marker(group, "Stock seated anchor", (0, .070, .410))


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    drafts.create_palette()
    assets = (
        ("Cubicle_Panel_Desk", "Cubicle Panel Desk", build_cubicle_panel_desk, .34, 2.11),
        ("Tubular_Sled_Chair", "Tubular Sled Chair", build_tubular_sled_chair, .31, .89),
        ("Writing_Desk", "Writing Desk", build_writing_desk, .34, 2.11),
        ("Molded_Shell_Chair", "Molded Shell Chair", build_molded_shell_chair, .36, 1.02),
        ("Crank_Frame_Desk", "Crank-Frame Desk", build_crank_frame_desk, .34, 2.11),
        ("Split_Back_Mesh_Chair", "Split-Back Mesh Chair", build_split_back_mesh_chair, .42, 1.12),
        ("Steel_Loop_Bench", "Steel Loop Bench", build_steel_loop_bench, .34, 2.55),
        ("Ribbed_Executive_Chair", "Ribbed Executive Chair", build_ribbed_executive_chair, .48, 1.25),
    )
    with TemporaryDirectory(prefix="siee-workstation-") as temporary:
        drafts.EXPORTS = Path(temporary)
        for asset, title, model, center_height, framing in assets:
            scene, group = drafts.create_asset(title, asset, model)
            drafts.export_asset(scene, group, asset)
            path = PACKAGE / "Models" / (asset + ".obj")
            path.write_text(game_obj(drafts.EXPORTS / path.name), encoding="utf-8")

            drafts.studio(scene, (0, 0, center_height), (-2, -3, 2.3), framing, (128, 128))
            scene.render.film_transparent = True
            scene.render.image_settings.color_mode = "RGBA"
            scene.render.filepath = str(PACKAGE / "Icons" / (asset + ".png"))
            for obj in scene.collection.children[scene.name + " lighting"].objects:
                if obj.type == "MESH":
                    obj.hide_render = True
            bpy.ops.render.render(write_still=True, scene=scene.name)
            scene.render.filepath = "//../Furniture/Enterprise Edition Office/Icons/" + asset + ".png"

        bpy.context.window.scene = bpy.data.scenes["Cubicle Panel Desk"]
        bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Workstation Furniture.blend"))


if __name__ == "__main__":
    build()
