"""Build one-tile ceiling and exterior HVAC duct modules in Blender 4.2."""

import math
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy
from mathutils import Vector

from build_temperature_drafts import PACKAGE, SOURCE, drafts, game_obj


PALETTE = {
    "Duct casing": ("ADB8BD", .45, 0),
    "Duct fittings": ("626D74", .58, 0),
    "Duct cavity": ("252C30", .83, 0),
    "Fastener steel": ("8D979A", .46, 0),
    "Neutral stage": ("A7AFB1", .82, 0),
}
MODULES = {
    "Straight": (25, "Extends a duct run across one tile."),
    "Elbow": (30, "Turns a duct run through 90 degrees."),
    "Tee": (40, "Branches a straight run at a right angle."),
    "End Cap": (20, "Closes the end of a duct run."),
    "Grille": (35, "Finishes a duct run with a vent."),
}
PORTS = {
    "Straight": ((0, -.5, 0, -1), (0, .5, 0, 1)),
    "Elbow": ((0, -.5, 0, -1), (.5, 0, 1, 0)),
    "Tee": ((0, -.5, 0, -1), (0, .5, 0, 1), (.5, 0, 1, 0)),
    "End Cap": ((0, -.5, 0, -1),),
    "Grille": ((0, -.5, 0, -1),),
}
INTERIOR_AXIS = 1.790
EXTERIOR_AXIS = .279


def ring(point, profile, height, size=1):
    x, y, dx, dy = point
    return [(x - dy * u * size, y + dx * u * size, height + v * size) for u, v in profile]


def sweep(group, name, path, profile, height, material, *, smooth=False, cap_start=False, cap_end=False, scales=None):
    scales = scales or (1,) * len(path)
    rings = [ring(point, profile, height, size) for point, size in zip(path, scales)]
    obj = drafts.loft(group, name, rings, material, cap_start=cap_start, cap_end=cap_end)
    if smooth:
        for face in obj.data.polygons:
            face.use_smooth = len(face.vertices) == 4


def elbow_path():
    path = []
    for step in range(13):
        turn = step * math.pi / 24
        s, c = math.sin(turn), math.cos(turn)
        path.append((.5 - .5 * c, -.5 + .5 * s, s, c))
    return path


def port_collar(group, port, profile, height, smooth):
    x, y, dx, dy = port
    # Both ends stop at the tile seam. Recess the flange to avoid overlapping the next piece.
    sections = ((.001, 1), (.003, 1.09), (.022, 1.1), (.029, 1), (.001, 1))
    points = [(x - dx * offset, y - dy * offset, -dx, -dy) for offset, _ in sections]
    sweep(group, "Folded connector flange", points, profile, height, "Duct fittings", smooth=smooth,
          scales=[scale for _, scale in sections])
    sleeve = ((.001, .936), (.033, .936), (.057, .99), (.001, .99), (.001, .936))
    points = [(x - dx * offset, y - dy * offset, -dx, -dy) for offset, _ in sleeve]
    sweep(group, "Lapped inner liner", points, profile, height, "Duct cavity", smooth=smooth,
          scales=[scale for _, scale in sleeve])


def round_profile(radius):
    return [(radius * math.cos(i * math.tau / 24), radius * math.sin(i * math.tau / 24))
            for i in range(24)]


def rectangular_profile():
    x, z, bevel = .190, .143, .012
    return [(x, -z + bevel), (x, z - bevel), (x - bevel, z), (-x + bevel, z),
            (-x, z - bevel), (-x, -z + bevel), (-x + bevel, -z), (x - bevel, -z)]


def ceiling_hanger(group, x, y, yaw=0):
    for offset in (-.150, .150):
        drafts.box(group, "Suspension rod", (x + offset * math.cos(yaw), y + offset * math.sin(yaw), 1.909),
                   (.013, .013, .168), "Fastener steel", .002)
    drafts.box(group, "Ceiling anchor bar", (x, y, 1.985), (.350, .045, .026), "Duct fittings",
               .003, rotation=(0, 0, yaw))


def outdoor_support(group, x, y, yaw=0):
    drafts.box(group, "Rubber isolation pad", (x, y, .018), (.450, .080, .036), "Duct cavity",
               .007, rotation=(0, 0, yaw))
    drafts.box(group, "Raised steel curb", (x, y, .083), (.412, .066, .102), "Duct fittings",
               .005, rotation=(0, 0, yaw))


def spiral_rib(group):
    points = []
    for step in range(89):
        angle = step * math.tau / 22
        points.append((.1385 * math.cos(angle), -.438 + step * .010, INTERIOR_AXIS + .1385 * math.sin(angle)))
    drafts.tube(group, "Spiral lock seam", points, .0026, "Fastener steel")


def outdoor_panel(group):
    # Shallow diagonal breaks give the sheet-metal panel the profile of a reinforced duct.
    for x in (-.178, .178):
        for y in (-.283, .283):
            drafts.tube(group, "Cross-break in cover panel",
                        [(x, y, .423), (0, 0, .454)], .0035, "Fastener steel")
    drafts.box(group, "Weatherproof inspection panel", (0, 0, .433), (.350, .566, .033), "Duct casing", .010)


def interior_grille(group):
    drafts.box(group, "Diffuser neck", (0, .112, 1.724), (.255, .274, .190), "Duct casing", .019)
    drafts.box(group, "Diffuser flange", (0, .112, 1.642), (.342, .334, .034), "Duct fittings", .013)
    drafts.box(group, "Recessed diffuser opening", (0, .112, 1.624), (.283, .278, .013), "Duct cavity", .006)
    for i in range(-3, 4):
        drafts.box(group, "Down-facing diffuser blade", (0, .112 + i * .037, 1.622),
                   (.267, .018, .013), "Duct casing", .002)


def exterior_grille(group):
    drafts.box(group, "Weather louver bezel", (0, .209, EXTERIOR_AXIS), (.447, .060, .333), "Duct fittings", .017)
    drafts.box(group, "Weather louver intake", (0, .244, EXTERIOR_AXIS), (.376, .028, .245), "Duct cavity", .006)
    for i in range(-2, 3):
        drafts.box(group, "Slanted rain louver", (0, .262, EXTERIOR_AXIS + i * .041),
                   (.355, .057, .019), "Duct casing", .004, rotation=(-.38, 0, 0))
    drafts.box(group, "Drip edge", (0, .247, .448), (.464, .133, .032), "Duct casing", .009)


def build_module(group, indoor, kind):
    height = INTERIOR_AXIS if indoor else EXTERIOR_AXIS
    profile = round_profile(.138) if indoor else rectangular_profile()
    support = ceiling_hanger if indoor else outdoor_support
    capped = kind in ("End Cap", "Grille")
    if kind == "Elbow":
        sweep(group, "Formed 90-degree elbow", elbow_path(), profile, height, "Duct casing", smooth=indoor)
        support(group, .146, -.146, -math.pi / 4)
        if indoor:
            mid = elbow_path()[6]
            offsets = (0, .010, .026, .030, 0)
            path = [(mid[0] + offset * mid[2], mid[1] + offset * mid[3], mid[2], mid[3])
                    for offset in offsets]
            sweep(group, "Pressed elbow seam", path, profile, height, "Duct fittings", smooth=True,
                  scales=(1, 1.025, 1.025, 1, 1))
    else:
        end = .246 if kind == "End Cap" else (.124 if indoor else .222) if kind == "Grille" else .5
        sweep(group, "Main duct body", [(0, -.5, 0, 1), (0, end, 0, 1)], profile, height,
              "Duct casing", smooth=indoor, cap_end=capped)
        if kind == "Tee":
            sweep(group, "Branch takeoff", [(.012, 0, 1, 0), (.180, 0, 1, 0), (.405, 0, 1, 0), (.5, 0, 1, 0)],
                  profile, height, "Duct casing", smooth=indoor, scales=(.90, .92, 1, 1))
        if kind == "Straight":
            spiral_rib(group) if indoor else outdoor_panel(group)
        if kind == "End Cap":
            sweep(group, "Removable blanking plate", [(0, .237, 0, 1), (0, .247, 0, 1), (0, .265, 0, 1)],
                  profile, height, "Duct fittings", smooth=indoor, cap_start=True, cap_end=True, scales=(1.07, 1.10, 1.04))
        if kind == "Grille":
            interior_grille(group) if indoor else exterior_grille(group)
        support(group, 0, -.243)
        if not capped:
            support(group, 0, .243)
    for port in PORTS[kind]:
        port_collar(group, port, profile, height, indoor)


BOUNDARY = """[
            [ -0.492; -0.492 ]
            [ 0.492; -0.492 ]
            [ 0.492; 0.492 ]
            [ -0.492; 0.492 ]
        ]"""


def write_furniture(title, asset, indoor, cost, description, *, bounds=BOUNDARY, collider=None):
    mount = "Ceiling-mounted round duct." if indoor else "Rectangular duct for outdoor paving and roof terraces."
    bottom, top, offset = ("1.608", "2", "0") if indoor else ("0", "0.48", "0.24")
    inside, outside = ("True", "False") if indoor else ("False", "True")
    nav_boundary = "[]" if indoor else bounds
    if collider is None:
        collider = ("0; 1.804; 0", "0.984; 0.392; 0.984") if indoor else ("0; 0.24; 0", "0.984; 0.48; 0.984")
    center, size = collider
    name = "EE_" + asset.replace("_", "")
    desc = f"{mount} {description} Decorative."
    furniture = f"""Furniture
{{
    Name {name}
    Base "Thin Hanging Lamp"
    Thumbnail Icons/{asset}.png
    Models
    [
        {{
            File Models/{asset}.obj
            ComponentName DuctBody
            Material EE_DuctPaint
            Position [ 0; 0; 0 ]
            Rotation [ 0; 0; 0 ]
            Scale [ 1; 1; 1 ]
        }}
    ]
    LampScript
    {{
        RemoveComponent True
    }}
    Upgradable
    {{
        RemoveComponent True
    }}
    InteractionPoints []
    Furniture
    {{
        LocalizedName "{title}"
        ButtonDescription "{desc}"
        Type "HVAC Duct"
        Category [ Common ]
        FunctionCategory Temperature
        UnlockYear 0
        Cost {cost}
        CanAssign False
        Environment 0
        Lighting 0
        Wattage 0
        Noisiness 0
        TempControlType None
        HeatCoolArea 0
        TemperatureModifyUsage False
        AlwaysOn False
        DefaultOn False
        TurnOnOccupants False
        UseEffects {{}}
        ValidIndoors {inside}
        ValidOutdoors {outside}
        ValidOutside {outside}
        IsSnapping False
        CanRotate True
        OnXEdge False
        OnYEdge False
        Height1 {bottom}
        Height2 {top}
        YOffset {offset}
        BuildBoundary {bounds}
        NavBoundary {nav_boundary}
        ColorPrimaryEnabled True
        ColorSecondaryEnabled True
        ColorTertiaryEnabled False
        PrimaryColorName Casing
        SecondaryColorName Fittings
        ColorPrimaryDefault "#ADB8BD"
        ColorSecondaryDefault "#626D74"
        AltStyles
        [
            {{
                Color1 "#42494D"
                Color2 "#929B9C"
            }}
        ]
    }}
    BoxCollider
    {{
        center [ {center} ]
        size [ {size} ]
    }}
}}
"""
    (PACKAGE / f"{title}.tyd").write_text(furniture, encoding="utf-8")


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    drafts.PALETTE = PALETTE
    drafts.create_palette()
    drafts.write_palette(PACKAGE / "Textures/DuctPaint.png",
                         ("FF0000", "00FF00", PALETTE["Duct cavity"][0], PALETTE["Fastener steel"][0]))
    drafts.write_palette(PACKAGE / "Textures/DuctExtra.png", ("6600FF", "4900FF", "1E0000", "720000"))
    with TemporaryDirectory(prefix="siee-ducts-") as scratch:
        drafts.EXPORTS = Path(scratch)
        for indoor in (True, False):
            mounting = "Interior" if indoor else "Exterior"
            for kind, (cost, description) in MODULES.items():
                title = f"{mounting} Duct {kind}"
                asset = title.replace(" ", "_")
                scene, group = drafts.create_asset(title, asset, lambda group: build_module(group, indoor, kind))
                bottom = 1.6155 if indoor and kind == "Grille" else 1.6382 if indoor else 0
                drafts.export_asset(scene, group, asset, bottom_height=bottom)
                mesh = drafts.EXPORTS / f"{asset}.obj"
                (PACKAGE / "Models" / mesh.name).write_text(game_obj(mesh), encoding="utf-8")
                view = (-1.8, -2.9, -1.42) if indoor else (-1.75, -2.86, 2.36)
                target = Vector((0, 0, INTERIOR_AXIS if indoor else EXTERIOR_AXIS))
                drafts.studio(scene, target, view, 1.27, (256, 256))
                scene.render.film_transparent = True
                scene.render.image_settings.color_mode = "RGBA"
                for light in scene.collection.children[scene.name + " lighting"].objects:
                    if light.type == "MESH":
                        light.hide_render = True
                    elif indoor:
                        light.location.z = 2 * INTERIOR_AXIS - light.location.z
                        light.rotation_euler = (target - light.location).to_track_quat("-Z", "Y").to_euler()
                scene.render.filepath = str(PACKAGE / "Icons" / f"{asset}.png")
                bpy.ops.render.render(write_still=True, scene=scene.name)
                scene.render.filepath = f"//../Furniture/Enterprise Edition Temperature/Icons/{asset}.png"
                write_furniture(title, asset, indoor, cost, description)
    bpy.context.window.scene = bpy.data.scenes["Interior Duct Elbow"]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "HVAC Duct Modules.blend"))


if __name__ == "__main__":
    build()
