"""Build the portable AC and the transitions for the existing modular duct kits."""

import math
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy
from mathutils import Vector

from build_duct_modules import (
    EXTERIOR_AXIS, INTERIOR_AXIS, PALETTE as DUCT_PALETTE, ceiling_hanger,
    outdoor_support, port_collar, rectangular_profile, round_profile, sweep, write_furniture,
)
from build_temperature_drafts import PACKAGE, SOURCE, circle, drafts, elliptical_loft, game_obj


PALETTE = {
    **DUCT_PALETTE,
    "Portable AC shell": ("D8DCD7", .59, 0),
    "Portable AC trim": ("57636A", .65, 0),
    "AC rubber": ("272C2E", .87, 0),
    "AC display": ("546983", .53, 0),
    "AC pilot": ("9ECBE1", .52, .28),
}
ROOF_PORT_Y = -.188
STANDARD_PORT = (0, -.5, 0, -1)


def portable_floor_ac(group):
    shell, trim = "Portable AC shell", "Portable AC trim"
    for x in (-.176, .176):
        for y in (-.104, .104):
            drafts.box(group, "Caster fork", (x, y, .060), (.041, .034, .057), trim, .006)
            elliptical_loft(group, "Rubber caster", circle(.029, (-.015, .015)), "AC rubber",
                            location=(x, y, .029), rotation=(0, math.pi / 2, 0), segments=18)

    profiles = ((.432, -.137, .129, .027, .072), (.480, -.157, .158, .045, .110),
                (.480, -.158, .159, .049, .634), (.462, -.146, .154, .051, .729),
                (.403, -.118, .130, .047, .781))
    drafts.loft(group, "Rounded compressor cabinet", [drafts.ring(*ring) for ring in profiles], shell)
    drafts.box(group, "Outlet frame", (0, -.147, .625), (.409, .048, .162), trim, .014)
    drafts.box(group, "Recessed air outlet", (0, -.174, .632), (.371, .015, .119), "Duct cavity", .007)
    for index in range(5):
        drafts.box(group, "Angled directional louver", (0, -.180, .592 + .020 * index),
                   (.364, .025, .010), trim, .002, rotation=(-.30, 0, 0))
    drafts.box(group, "Lower intake insert", (0, -.153, .316), (.351, .024, .314), trim, .012)
    for index in range(10):
        drafts.box(group, "Lower filter recess", (0, -.165, .196 + .025 * index),
                   (.311, .008, .012), "Duct cavity", .002)
    drafts.box(group, "Top control strip", (0, -.039, .781), (.281, .086, .012), trim, .010)
    drafts.box(group, "Recessed control display", (0, -.058, .788), (.080, .029, .004), "AC display", .004)
    drafts.box(group, "Power pilot", (0, -.062, .791), (.022, .006, .003), "AC pilot", .001)
    for x in (-.083, .083):
        drafts.box(group, "Membrane key", (x, -.058, .790), (.028, .026, .004), shell, .004)

    points = [Vector(p) for p in ((.120, .151, .366), (.181, .205, .364), (.234, .233, .385),
              (.269, .231, .432), (.282, .206, .488), (.282, .174, .546),
              (.265, .143, .599), (.231, .131, .623))]
    drafts.tube(group, "Flex exhaust hose", points, .043, "AC rubber", bevel_resolution=2)
    for start, end in zip(points, points[1:]):
        direction = (end - start).normalized()
        rotation = direction.to_track_quat("Z", "Y").to_euler()
        for index in range(4):
            at = start.lerp(end, (index + .5) / 4)
            elliptical_loft(group, "Molded hose corrugation", [(.044, .044, -.004), (.050, .050, 0),
                            (.044, .044, .004)], trim, location=at, rotation=rotation, segments=16, capped=False)
    for at, direction in ((points[0], points[1] - points[0]), (points[-1], points[-1] - points[-2])):
        elliptical_loft(group, "Hose collar", circle(.059, (-.019, .012)), trim, location=at,
                        rotation=direction.to_track_quat("Z", "Y").to_euler(), segments=24)


def interior_roof_riser(group):
    profile = round_profile(.138)
    radius = .182
    path = [(-.5, INTERIOR_AXIS, 1, 0)]
    for step in range(13):
        angle = step * math.pi / 24
        path.append((ROOF_PORT_Y - radius + radius * math.sin(angle),
                     INTERIOR_AXIS + radius * (1 - math.cos(angle)), math.cos(angle), math.sin(angle)))
    path.append((ROOF_PORT_Y, 2, 0, 1))
    rings = [[(-u, y - dz * v, z + dy * v) for u, v in profile] for y, z, dy, dz in path]
    rise = drafts.loft(group, "Pressed round roof elbow", rings, "Duct casing", cap_start=False, cap_end=False)
    for face in rise.data.polygons:
        face.use_smooth = True
    port_collar(group, STANDARD_PORT, profile, INTERIOR_AXIS, True)
    elliptical_loft(group, "Ceiling flashing ring", [(.172, .172, 1.982), (.176, .176, 1.993),
                    (.175, .175, 1.998), (.139, .139, 1.998), (.139, .139, 1.982)],
                    "Duct fittings", location=(0, ROOF_PORT_Y, 0), segments=24, capped=False)
    ceiling_hanger(group, 0, -.418)


def exterior_roof_collar(group):
    profile = rectangular_profile()
    sweep(group, "Rectangular roof boot", [(0, -.5, 0, 1), (0, -.24, 0, 1), (0, -.033, 0, 1),
          (0, .155, 0, 1), (0, .184, 0, 1)], profile, EXTERIOR_AXIS, "Duct casing", cap_end=True,
          scales=(1, 1, 1.15, 1.15, 1.05))
    port_collar(group, STANDARD_PORT, profile, EXTERIOR_AXIS, False)
    elliptical_loft(group, "Round roof penetration throat and weather collar",
                    [(.138, .138, 0), (.138, .138, .020), (.166, .166, .120), (.182, .182, .161)],
                    "Duct casing", location=(0, ROOF_PORT_Y, 0), segments=24, capped=False)
    profile = round_profile(1)
    # Keep the center open so the round neck is visible under the flashing.
    flashing = [[(x * .232 / max(abs(x), abs(y)), ROOF_PORT_Y + y * .205 / max(abs(x), abs(y)), height)
                 if radius is None else (x * radius, ROOF_PORT_Y + y * radius, height)
                 for x, y in profile] for radius, height in ((.14, .003), (None, .003), (None, .025), (.14, .025), (.14, .003))]
    drafts.loft(group, "Sealed flashing plate", flashing, "Duct fittings", cap_start=False, cap_end=False)
    outdoor_support(group, 0, -.388)
    for x in (-.204, .204):
        for y in (ROOF_PORT_Y - .175, ROOF_PORT_Y + .175):
            drafts.box(group, "Flashing fastener", (x, y, .031), (.019, .019, .014), "Fastener steel", .002)


def exterior_equipment_adapter(group):
    profile = rectangular_profile()
    ring = [(u * 1.40, v * 1.29) for u, v in profile]
    # The Twin-Fan cabinet face is 1.1445 units behind its origin. The extended
    # flange reaches it with the cabinet 1.7 units away on the fine grid.
    sweep(group, "Tapered equipment transition", [(0, -.5, 0, 1), (0, -.300, 0, 1),
          (0, .290, 0, 1), (0, .542, 0, 1)], profile, EXTERIOR_AXIS, "Duct casing",
          scales=(1, 1, 1.24, 1.27))
    port_collar(group, STANDARD_PORT, profile, EXTERIOR_AXIS, False)
    sweep(group, "Gasketed equipment flange", [(0, .520, 0, 1), (0, .534, 0, 1), (0, .5555, 0, 1)],
          ring, EXTERIOR_AXIS, "Duct fittings", cap_end=True)
    outdoor_support(group, 0, -.249)
    outdoor_support(group, 0, .248)


def write_transitions():
    write_furniture("Interior Duct Roof Riser", "Interior_Duct_Roof_Riser", True, 30,
                    "Turns a ceiling duct upward into a Roof Collar on the tile above.")
    write_furniture("Exterior Duct Roof Collar", "Exterior_Duct_Roof_Collar", False, 35,
                    "Meets an Interior Duct Roof Riser directly below on the same tile and rotation.")
    # The flange projects past the placement outline to meet the equipment skin.
    bounds = """[
            [ -0.278; -0.424 ]
            [ 0.278; -0.424 ]
            [ 0.278; 0.492 ]
            [ -0.278; 0.492 ]
        ]"""
    write_furniture("Exterior Duct Equipment Adapter", "Exterior_Duct_Equipment_Adapter", False, 35,
                    "Flares a rectangular run to the side of a mechanical cabinet.", bounds=bounds,
                    collider=("0; 0.24; 0.034", "0.556; 0.48; 0.916"))


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    drafts.PALETTE = PALETTE
    drafts.create_palette()
    colors = {"Portable AC shell": "FF0000", "Portable AC trim": "00FF00"}
    drafts.write_palette(PACKAGE / "Textures/PortableACPaint.png",
                         (colors.get(name, palette[0]) for name, palette in PALETTE.items()))
    drafts.write_palette(PACKAGE / "Textures/PortableACExtra.png",
                         ("1EFF00" if name == "AC pilot" else "4200FF" if name in colors else "1E0000"
                          for name in PALETTE))
    pieces = (
        ("Portable Floor AC", portable_floor_ac, 0, .39, 1.02, (2.7, -4, 2.5)),
        ("Interior Duct Roof Riser", interior_roof_riser, 1.6382, 1.82, .94, (-1.9, -3.5, -1.6)),
        ("Exterior Duct Roof Collar", exterior_roof_collar, 0, .22, 1.06, (1.9, -4, 2.15)),
        ("Exterior Duct Equipment Adapter", exterior_equipment_adapter, 0, .24, 1.19, (1.9, -4, 2.15)),
    )
    with TemporaryDirectory(prefix="siee-hvac-extensions-") as scratch:
        drafts.EXPORTS = Path(scratch)
        for title, model, bottom, height, width, view in pieces:
            asset = title.replace(" ", "_")
            scene, group = drafts.create_asset(title, asset, model)
            drafts.export_asset(scene, group, asset, bottom_height=bottom)
            mesh = drafts.EXPORTS / f"{asset}.obj"
            (PACKAGE / "Models" / mesh.name).write_text(game_obj(mesh), encoding="utf-8")
            target = Vector((0, 0, height))
            drafts.studio(scene, target, view, width, (256, 256))
            scene.render.film_transparent = True
            scene.render.image_settings.color_mode = "RGBA"
            for light in scene.collection.children[scene.name + " lighting"].objects:
                if light.type == "MESH":
                    light.hide_render = True
                elif bottom > 1:
                    light.location.z = 2 * height - light.location.z
                    light.rotation_euler = (target - light.location).to_track_quat("-Z", "Y").to_euler()
            scene.render.filepath = str(PACKAGE / "Icons" / f"{asset}.png")
            bpy.ops.render.render(write_still=True, scene=scene.name)
            scene.render.filepath = f"//../Furniture/Enterprise Edition Temperature/Icons/{asset}.png"
            scene.render.filepath = f"//../Furniture/Enterprise Edition Temperature/Icons/{asset}.png"
    bpy.context.window.scene = bpy.data.scenes[pieces[0][0]]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "HVAC Extensions.blend"))
    write_transitions()


if __name__ == "__main__":
    build()
