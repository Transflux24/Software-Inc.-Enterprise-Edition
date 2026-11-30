"""Build meeting-room projector and screen models with Blender 4.2."""

from math import pi
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy


SOURCE = Path(__file__).resolve().parent
sys.path.insert(0, str(SOURCE))
sys.dont_write_bytecode = True

import build_office_drafts as drafts
from sync_furniture_meshes import PACKAGE, game_obj


def overhead_projector_cart(group):
    box, disc = drafts.box, drafts.disc
    for x in (-.260, .260):
        for y in (-.201, .201):
            wheel = disc(group, "Rubber cart caster", (x, y, .040), .040, .032, "Black rubber", sides=12)
            wheel.rotation_euler.y = pi / 2
            box(group, "Caster fork", (x, y, .088), (.055, .049, .041), "Fixed silver", .005)
            box(group, "Squared cart upright", (x, y, .424), (.039, .042, .667), "Bench frame", .004)
    box(group, "Lower accessory shelf", (0, 0, .224), (.577, .445, .035), "Bench frame", .009)
    box(group, "Cart worktop", (0, 0, .777), (.602, .477, .044), "Bench frame", .010)
    box(group, "Cart front handle", (0, -.255, .796), (.226, .039, .024), "Fixed silver", .006)
    for x in (-.095, .095):
        box(group, "Handle bracket", (x, -.239, .794), (.026, .055, .027), "Bench frame", .004)
    box(group, "Spare transparency sleeve", (-.086, .025, .255), (.208, .155, .025), "Paper", .003)

    box(group, "Lower projector shell", (-.016, -.005, .867), (.500, .394, .120), "Warm ivory", .014)
    box(group, "Upper projector shell", (-.020, -.005, .941), (.510, .400, .066), "Warm ivory", .010)
    box(group, "Top window surround", (-.044, -.028, .979), (.372, .273, .017), "Dark tobacco", .005)
    box(group, "Light bed backing", (-.044, -.028, .984), (.331, .232, .007), "Frosted ivory", .003)
    bed = drafts.mesh_object(group, "Glass transparency bed",
        [(-.1685, -.119, 0), (.1685, -.119, 0), (.1685, .119, 0), (-.1685, .119, 0)],
        [(0, 1, 2, 3)], "Showcase glass", (-.044, -.028, .992))
    bed["export_part"] = "bed"
    box(group, "Blank transparency corner", (-.149, -.096, .996), (.110, .098, .002), "Paper", .001)
    box(group, "Front controls", (-.106, -.207, .880), (.221, .017, .044), "Tobacco trim", .003)
    box(group, "Lamp rocker switch", (-.145, -.219, .881), (.038, .012, .024), "Fixed silver", .003)
    box(group, "Lamp indicator", (-.095, -.219, .883), (.021, .008, .011), "Indicator mint", .002)
    for y in (-.076, -.047, -.018, .011, .040, .069, .098, .127):
        box(group, "Side cooling slot", (.236, y, .902), (.005, .014, .049), "Tobacco trim", .0015)

    box(group, "Mirror arm foot", (.178, .122, .988), (.096, .088, .030), "Tobacco trim", .005)
    drafts.beam(group, "Rising focus arm", (.178, .122, .999), (.178, .069, 1.392),
                (.045, .052), "Fixed silver")
    drafts.beam(group, "Offset head arm", (.178, .069, 1.392), (-.039, .026, 1.392),
                (.045, .052), "Warm ivory")
    knob = disc(group, "Focus adjustment knob", (.205, .089, 1.265), .034, .029, "Tobacco trim", sides=14)
    knob.rotation_euler.y = pi / 2
    box(group, "Beveled mirror head", (-.044, .018, 1.381), (.188, .145, .107), "Warm ivory", .010,
        rotation=(.09, 0, 0))
    disc(group, "Downward lens ring", (-.044, .014, 1.319), .049, .026, "Dark tobacco", sides=14)
    disc(group, "Reflector hood", (-.044, .088, 1.378), .051, .020, "Dark tobacco", angle=-pi / 2, sides=14)
    disc(group, "Wall-facing glass lens", (-.044, .100, 1.378), .036, .006, "CRT inner shield",
         angle=-pi / 2, sides=14)


def pull_down_projection_screen(group):
    box = drafts.box
    box(group, "Mounted roller case", (0, -.149, .435), (1.469, .115, .100), "Off-white laminate", .010)
    for x in (-.718, .718):
        box(group, "Wall anchor plate", (x, -.100, .435), (.061, .032, .096), "Fixed silver", .004)
        box(group, "Dark roller end cap", (x, -.157, .434), (.036, .109, .086), "Bench frame", .006)
    box(group, "Recessed cloth exit", (0, -.168, .383), (1.363, .042, .014), "Graphite detail", .002)
    box(group, "Black-bordered fabric", (0, -.169, -.130), (1.354, .010, 1.019), "Bench frame", .003)
    box(group, "Matte projection surface", (0, -.175, -.119), (1.289, .004, .967), "Paper", .001)
    box(group, "Weighted drawbar", (0, -.169, -.649), (1.387, .035, .037), "Bench frame", .005)
    box(group, "Pull cord", (0, -.176, -.682), (.006, .006, .051), "Graphite detail", .001)
    drafts.tube(group, "Pull ring", [(.017 * x, -.177, -.710 + .013 * z) for x, z in (
        (0, 1), (.7, .7), (1, 0), (.7, -.7), (0, -1), (-.7, -.7), (-1, 0), (-.7, .7), (0, 1),
    )], .0025, "Fixed silver")


def portable_tabletop_projector(group):
    box, disc, ring = drafts.box, drafts.disc, drafts.ring
    for x in (-.142, .142):
        box(group, "Rear rubber foot", (x, -.102, .005), (.042, .047, .010), "Black rubber", .003)
    box(group, "Extended front tilt foot", (-.052, .096, .014), (.060, .067, .028), "Graphite detail", .004)
    box(group, "Dark lower chassis", (0, -.009, .041), (.360, .256, .035), "Bench frame", .006)
    drafts.loft(group, "Beveled silver upper housing", [
        ring(.357, -.133, .128, .019, .050),
        ring(.389, -.142, .134, .025, .073),
        ring(.387, -.149, .136, .024, .119),
        ring(.362, -.133, .124, .020, .140),
    ], "Silver plastic")
    box(group, "Dark front lens fascia", (0, .133, .090), (.331, .027, .082), "Bench frame", .005,
        rotation=(-.14, 0, 0))
    disc(group, "Recessed focus ring", (-.096, .150, .093), .043, .027, "Graphite detail",
         angle=-pi / 2 + .14, sides=16)
    disc(group, "Metallic lens collar", (-.096, .164, .095), .036, .010, "Fixed silver",
         angle=-pi / 2 + .14, sides=16)
    disc(group, "Dark lens surround", (-.096, .170, .096), .031, .006, "Black rubber",
         angle=-pi / 2 + .14, sides=16)
    disc(group, "Blue-green lens", (-.096, .174, .096), .025, .005, "CRT inner shield",
         angle=-pi / 2 + .14, sides=16)
    for x in (.020, .049, .078, .107, .136):
        box(group, "Forward exhaust slot", (x, .148, .088), (.012, .007, .038), "Graphite detail", .001)
    for y in (-.077, -.052, -.027, -.002, .023):
        box(group, "Side exhaust slot", (.193, y, .086), (.006, .012, .034), "Graphite detail", .001)
    box(group, "Inset top controls", (.052, -.056, .140), (.160, .082, .008), "Bench frame", .004)
    for x in (.025, .060, .095):
        box(group, "Top control key", (x, -.052, .146), (.022, .025, .006), "Fixed silver", .002)
    box(group, "Status light", (-.010, -.057, .145), (.011, .018, .005), "Indicator mint", .001)
    box(group, "Rear socket panel", (.013, -.149, .084), (.256, .011, .048), "Graphite detail", .003)
    for x in (-.074, -.010, .057):
        box(group, "Rear socket", (x, -.156, .086), (.042, .006, .018), "Fixed silver", .001)


def ceiling_conference_projector(group):
    box, disc, ring = drafts.box, drafts.disc, drafts.ring
    drafts.loft(group, "Wide white conference housing", [
        ring(.443, -.154, .139, .032, 1.687),
        ring(.492, -.174, .157, .035, 1.711),
        ring(.492, -.174, .157, .035, 1.791),
        ring(.459, -.159, .143, .032, 1.821),
    ], "Off-white laminate")
    box(group, "Contrast lens fascia", (0, .149, 1.752), (.421, .026, .086), "Bench frame", .008,
        rotation=(.12, 0, 0))
    disc(group, "Deep lens well", (-.113, .162, 1.751), .051, .028, "Graphite detail",
         angle=-pi / 2 - .12, sides=18)
    disc(group, "Broad lens ring", (-.113, .178, 1.749), .045, .014, "Fixed silver",
         angle=-pi / 2 - .12, sides=18)
    disc(group, "Dark lens gasket", (-.113, .186, 1.748), .037, .007, "Black rubber",
         angle=-pi / 2 - .12, sides=18)
    disc(group, "Conference lens", (-.113, .191, 1.747), .030, .004, "CRT inner shield",
         angle=-pi / 2 - .12, sides=18)
    for x in (.021, .049, .077, .105, .133, .161):
        box(group, "Front grille opening", (x, .164, 1.752), (.013, .008, .042), "Graphite detail", .001)
    for x in (-.245, .245):
        for y in (-.104, -.078, -.052, -.026, 0, .026):
            box(group, "Side cooling slot", (x, y, 1.754), (.005, .011, .041), "Bench frame", .001)
    box(group, "Underside maintenance seam", (.021, -.028, 1.687), (.264, .174, .008),
        "Bench frame", .004)
    box(group, "Underside service cover", (.021, -.028, 1.683), (.234, .147, .006),
        "Off-white laminate", .003)
    box(group, "Ready light", (.162, .095, 1.692), (.026, .012, .003), "Indicator mint", .001)
    box(group, "Rear I/O inset", (0, -.174, 1.754), (.302, .010, .061), "Graphite detail", .004)
    for x in (-.090, -.026, .044, .107):
        box(group, "Rear socket", (x, -.180, 1.753), (.039, .008, .021), "Fixed silver", .002)

    box(group, "Housing mount saddle", (0, -.028, 1.825), (.223, .136, .026), "Bench frame", .005)
    disc(group, "Swivel bracket joint", (0, -.028, 1.852), .048, .039, "Graphite detail", sides=16)
    box(group, "Short drop bracket", (0, -.028, 1.910), (.056, .055, .120), "Bench frame", .006)
    box(group, "Ceiling mounting plate", (0, -.028, 1.982), (.172, .158, .036),
        "Off-white laminate", .008)
    for x in (-.055, .055):
        box(group, "Mount plate fastener", (x, -.028, 1.963), (.014, .014, .007), "Fixed silver", .002)


def ultra_short_throw_projector(group):
    box, disc, ring = drafts.box, drafts.disc, drafts.ring
    for x in (-.132, .132):
        box(group, "Low rubber runner", (x, .004, .005), (.059, .232, .010), "Black rubber", .003)
    drafts.loft(group, "Low cabinet housing", [
        ring(.366, -.151, .151, .018, .009),
        ring(.392, -.163, .164, .022, .029),
        ring(.392, -.158, .160, .022, .084),
        ring(.379, -.149, .154, .023, .103),
    ], "Off-white laminate", cap_end=False)
    box(group, "Matte front top cover", (0, -.048, .100), (.364, .204, .012), "Off-white laminate", .007)
    box(group, "Angled optical well backing", (0, .098, .088), (.347, .111, .023), "Graphite detail", .004,
        rotation=(-.13, 0, 0))
    for x in (-.167, .167):
        box(group, "Optical well shoulder", (x, .097, .103), (.035, .100, .020), "Off-white laminate", .004)
    for x in (-.179, .179):
        box(group, "Top case edge", (x, -.048, .099), (.026, .202, .009), "Off-white laminate", .002)
    box(group, "Low wall-side rim", (0, .145, .103), (.311, .019, .014), "Bench frame", .003)
    box(group, "Recessed forward grille", (0, -.161, .052), (.340, .010, .037), "Bench frame", .003)
    for x in (-.139, -.116, -.093, -.070, -.047, .047, .070, .093, .116, .139):
        box(group, "Front grille slot", (x, -.167, .052), (.009, .004, .019), "Graphite detail", .001)
    box(group, "Front indicator slit", (0, -.167, .054), (.031, .004, .006), "Indicator mint", .001)
    for y in (-.073, -.052, -.031, -.010, .011, .032):
        box(group, "Side intake slot", (.194, y, .051), (.006, .009, .026), "Bench frame", .001)
    box(group, "Wall-side cable plate", (-.071, .161, .051), (.182, .009, .033), "Graphite detail", .003)
    for x in (-.121, -.072, -.021):
        box(group, "Rear connector", (x, .167, .051), (.026, .006, .013), "Fixed silver", .001)
    box(group, "Flush control key", (.135, -.099, .107), (.023, .018, .004), "Bench frame", .001)

    tilt = .76 - pi / 2
    disc(group, "Oblique lens recess", (0, .079, .093), .036, .017, "Black rubber", angle=tilt, sides=16)
    disc(group, "Reflecting lens collar", (0, .087, .100), .029, .007, "Fixed silver", angle=tilt, sides=16)
    disc(group, "Recessed lens surface", (0, .091, .104), .023, .004, "CRT inner shield", angle=tilt, sides=16)


def ultra_short_throw_ceiling_mount(group):
    box = drafts.box
    # Instanced in the editable preview. The game uses the same housing mesh with a half turn.
    body = bpy.data.objects.new("Shared inverted projector housing", None)
    group.objects.link(body)
    body.instance_type = "COLLECTION"
    body.instance_collection = bpy.data.collections["Ultra_Short_Throw_Projector"]
    body.location.z = 1.880
    body.rotation_euler.y = pi
    box(group, "Mount saddle", (0, -.014, 1.884), (.345, .204, .018), "Bench frame", .005)
    for x in (-.163, .163):
        box(group, "Short saddle clamp", (x, -.014, 1.863), (.040, .118, .040), "Bench frame", .004)
    box(group, "Drop post", (0, -.014, 1.929), (.061, .063, .083), "Bench frame", .007)
    box(group, "Ceiling plate", (0, -.014, 1.983), (.185, .165, .034), "Off-white laminate", .008)
    for x in (-.062, .062):
        box(group, "Mount fastener", (x, -.014, 1.965), (.013, .013, .006), "Fixed silver", .002)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    drafts.create_palette()
    models = (
        ("Overhead_Projector_Cart", "Overhead Projector Cart", overhead_projector_cart,
         (0, 0, .71), (1.55, -3.78, 1.68), 1.65, 0),
        ("Pull_Down_Projection_Screen", "Pull-Down Projection Screen", pull_down_projection_screen,
         (0, -.146, -.12), (.83, -4.30, .85), 1.78, -.726),
        ("Portable_Tabletop_Projector", "Portable Tabletop Projector", portable_tabletop_projector,
         (0, 0, .072), (-.88, 2.70, 1.59), .58, 0),
        ("Ceiling_Conference_Projector", "Ceiling-Mounted Conference Projector", ceiling_conference_projector,
         (0, 0, 1.84), (-.92, 2.48, -.88), .72, 1.680),
        ("Ultra_Short_Throw_Projector", "Ultra-Short-Throw Projector", ultra_short_throw_projector,
         (0, 0, .057), (-.92, 2.64, 2.01), .54, 0),
        ("Ultra_Short_Throw_Ceiling_Mount", "Ceiling Ultra-Short-Throw Projector", ultra_short_throw_ceiling_mount,
         (0, 0, 1.88), (-.94, 2.51, -1.46), .59, 1.843),
    )
    with TemporaryDirectory(prefix="siee-projectors-") as directory:
        drafts.EXPORTS = Path(directory)
        for filename, title, make, center, view, width, bottom in models:
            scene, group = drafts.create_asset(title, filename, make)
            drafts.export_asset(scene, group, filename, bottom_height=bottom)
            parts = [filename]
            if make is overhead_projector_cart:
                glass = filename + "_Bed"
                drafts.export_asset(scene, group, glass, part="bed")
                parts.append(glass)
            for part in parts:
                obj = drafts.EXPORTS / (part + ".obj")
                (PACKAGE / "Models" / obj.name).write_text(game_obj(obj), encoding="utf-8")

            drafts.studio(scene, center, view, width, (128, 128))
            scene.render.film_transparent = True
            scene.render.image_settings.color_mode = "RGBA"
            for fixture in scene.collection.children[scene.name + " lighting"].objects:
                if fixture.type == "MESH":
                    fixture.hide_render = True
            scene.render.filepath = str(PACKAGE / "Icons" / (filename + ".png"))
            bpy.ops.render.render(write_still=True, scene=scene.name)
            scene.render.filepath = "//../Furniture/Enterprise Edition Office/Icons/" + filename + ".png"

    bpy.context.window.scene = bpy.data.scenes["Ultra-Short-Throw Projector"]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Office Projection Drafts.blend"))


if __name__ == "__main__":
    build()
