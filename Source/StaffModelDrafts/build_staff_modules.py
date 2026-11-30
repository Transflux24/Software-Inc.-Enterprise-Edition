"""Build grid-aligned workbenches and reception counters for the staff styles."""

from functools import partial
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy

from build_staff_desks import (
    PACKAGE, SOURCE, PALETTE, RECEPTION_HALF_DEPTH, RECEPTION_TOP, drafts, game_obj, joined_worktop,
)
from build_security_modules import end_outline

IT_TOP = .630
IT_HALF_DEPTH = .421


def straight_outline(inset, half_depth, half_width=.5):
    depth = half_depth - inset
    return [(-half_width, -depth), (half_width, -depth), (half_width, depth), (-half_width, depth)]


def corner_outline(inset, half_depth, reach=.5):
    depth = half_depth - inset
    radius = min(.142, depth * .58)
    return [(-depth, -reach), (depth, -reach), (depth, -depth), (reach, -depth), (reach, depth),
            (-depth + radius, depth), (-depth + .37 * radius, depth - .15 * radius),
            (-depth + .10 * radius, depth - .45 * radius), (-depth, depth - radius)]


def it_supports(group, x, modern):
    body, trim = ("Pod housing", "Pod frame") if modern else ("Bench case", "Bench hardware")
    box = drafts.box
    if modern:
        box(group, "Floor rail", (x, 0, .029), (.101, .687, .058), trim, .010)
        box(group, "Light steel frame upright", (x, .195, .320), (.064, .072, .544), trim, .009)
        box(group, "Under-top frame rail", (x, -.009, .544), (.074, .621, .055), trim, .010)
    else:
        box(group, "Timber-sided service pedestal", (x, .023, .314), (.223, .657, .566), body, .014)
        box(group, "Recessed foot", (x, .025, .034), (.194, .601, .068), trim, .012)
        box(group, "Recessed vent panel", (x, -.307, .315), (.174, .018, .284), trim, .009)
        for h in (.245, .282, .319, .356):
            box(group, "Stamped air slot", (x, -.318, h), (.117, .006, .013), "Soft black", .002)


def it_bench(group, modern, width=.5):
    body, trim = ("Pod housing", "Pod frame") if modern else ("Bench case", "Bench hardware")
    joined_worktop(group, body, IT_TOP, partial(straight_outline, half_depth=IT_HALF_DEPTH, half_width=width))
    for x in (-width + .158, width - .158):
        it_supports(group, x, modern)
    drafts.box(group, "Rear folded cable trough", (0, .281, .518),
               (2 * width - .142, .097, .111), trim, .012)


def it_corner(group, modern):
    body, trim = ("Pod housing", "Pod frame") if modern else ("Bench case", "Bench hardware")
    joined_worktop(group, body, IT_TOP, partial(corner_outline, half_depth=IT_HALF_DEPTH))
    if modern:
        for x, y in ((.323, -.319), (.309, .296), (-.300, .257)):
            drafts.box(group, "Corner blade leg", (x, y, .287), (.078, .076, .574), trim, .012)
        drafts.box(group, "Corner cable trough", (0, .238, .532), (.593, .126, .095), trim, .013)
    else:
        it_supports(group, .251, modern)
        drafts.box(group, "Inset corner cabinet", (-.246, .151, .302), (.265, .357, .550), body, .017)
        drafts.box(group, "Cabinet base", (-.246, .151, .033), (.229, .319, .066), trim, .009)


def drawer_cabinet(group, body, trim, width, depth, top, front_facing=-1, recess=.06, x=0):
    box = drafts.box
    box(group, "Cabinet plinth", (x, recess, .043), (width - .047, depth - .044, .086), trim, .014)
    box(group, "Drawer cabinet", (x, recess, (top + .063) / 2),
        (width, depth, top - .063), body, .021)
    for fraction in (.31, .66):
        height = top * fraction
        fascia = recess + front_facing * (depth / 2 + .008)
        box(group, "Inset face", (x, fascia, height), (width - .095, .022, top * .235), body, .011)
        box(group, "Drawer pull", (x, fascia + front_facing * .016, height + .035),
            (.192, .021, .017), trim, .004)


def it_end(group, modern):
    body, trim = ("Pod housing", "Pod frame") if modern else ("Bench case", "Bench hardware")
    joined_worktop(group, body, IT_TOP, partial(end_outline, half_depth=IT_HALF_DEPTH, bevel_port=True))
    drawer_cabinet(group, body, trim, .733, .645, .551, recess=.015)
    if not modern:
        drafts.box(group, "Inset service label plate", (.192, -.327, .458),
                   (.076, .009, .023), "Brushed steel", .003)


def reception_panel(group, modern, x, width):
    body, trim = ("Folded shell", "Folded accent") if modern else ("Reception wood", "Reception trim")
    box = drafts.box
    box(group, "Inset counter plinth", (x, -.021, .056), (width - .049, .313, .112), trim, .012)
    box(group, "Guest-facing panel", (x, -.122, .390), (width, .118, .605),
        body, .019 if modern else .023)
    if modern:
        box(group, "Folded lower panel", (x, -.181, .311), (width - .035, .034, .273), trim, .010,
            rotation=(-.117, 0, 0))
    else:
        for h in (.174, .621):
            box(group, "Brass-colored inlay", (x, -.185, h), (width - .038, .013, .012), trim, .003)


def reception_straight(group, modern):
    body, trim = ("Folded shell", "Folded accent") if modern else ("Reception wood", "Reception trim")
    joined_worktop(group, body, RECEPTION_TOP, partial(straight_outline, half_depth=RECEPTION_HALF_DEPTH))
    reception_panel(group, modern, 0, .962)
    for x in (-.376, .376):
        drafts.box(group, "Inset staff-side support", (x, .055, .349), (.086, .295, .650), body, .012)
        drafts.box(group, "Support shoe", (x, .056, .038), (.103, .270, .076), trim, .009)


def reception_corner(group, modern):
    body, trim = ("Folded shell", "Folded accent") if modern else ("Reception wood", "Reception trim")
    joined_worktop(group, body, RECEPTION_TOP, partial(corner_outline, half_depth=RECEPTION_HALF_DEPTH))

    def wrap(name, sections, material):
        drafts.loft(group, name, [
            [(x, y, height) for x, y in corner_outline(0, depth, reach)]
            for height, depth, reach in sections
        ], material)

    wrap("Continuous inset toe kick", [
        (0, .167, .453), (.017, .178, .468), (.101, .178, .468), (.113, .186, .474),
    ], trim)
    if modern:
        wrap("Closed folded corner", [
            (.105, .171, .472), (.185, .184, .477), (.471, .199, .480), (.696, .210, .481),
        ], body)
        wrap("Wraparound lower accent", [
            (.166, .181, .476), (.187, .192, .482), (.429, .205, .482), (.444, .201, .481),
        ], trim)
    else:
        wrap("Closed walnut corner", [
            (.104, .182, .472), (.121, .200, .481), (.677, .200, .481), (.696, .194, .481),
        ], body)
        for height in (.174, .621):
            wrap("Brass-colored inlay around the bend", [
                (height - .006, .201, .481), (height - .003, .205, .482),
                (height + .003, .205, .482), (height + .006, .201, .481),
            ], trim)


def reception_end(group, modern):
    body, trim = ("Folded shell", "Folded accent") if modern else ("Reception wood", "Reception trim")
    joined_worktop(group, body, RECEPTION_TOP, partial(end_outline, half_depth=RECEPTION_HALF_DEPTH, bevel_port=True))
    drawer_cabinet(group, body, trim, .816, .375, .699, front_facing=1, recess=-.023, x=.072)
    for h in ((.181, .480) if modern else (.173, .631)):
        drafts.box(group, "End cabinet accent", (.072, -.218, h), (.754, .012, .016), trim, .003)


IT_STYLES = (
    ("Electronics", "ElectronicsServiceBench", ("DED6BD", "365963"), ("ACA59B", "68705A")),
    ("Operations", "SlimOperationsPod", ("D1D7D9", "536A80"), ("42494B", "578278")),
)
RECEPTION_STYLES = (
    ("Walnut", "CurvedWalnutReception", ("765039", "A5926B"), ("C7AB7A", "E7DCC4")),
    ("Folded", "FoldedShellReception", ("E8E6DB", "4E5B68"), ("414548", "A8705C")),
)
MODULES = (
    ("IT Workbench", "ITWorkbench", partial(it_bench, width=1), IT_STYLES, IT_TOP, IT_HALF_DEPTH,
     150, "A two-tile workbench with the native IT Station and chair snaps. Start the workbench run here."),
    ("IT Straight Bench", "ITStraightBench", it_bench, IT_STYLES, IT_TOP, IT_HALF_DEPTH,
     65, "Repeatable equipment worktop for the modular IT workbench."),
    ("IT Corner Bench", "ITCornerBench", it_corner, IT_STYLES, IT_TOP, .498,
     75, "A 90-degree return for the modular IT workbench."),
    ("IT Drawer End", "ITDrawerEnd", it_end, IT_STYLES, IT_TOP, IT_HALF_DEPTH,
     100, "A rounded drawer cabinet for finishing the modular IT workbench."),
    ("Reception Straight Counter", "ReceptionStraightCounter", reception_straight, RECEPTION_STYLES,
     RECEPTION_TOP, RECEPTION_HALF_DEPTH, 65, "Extends either side of the modular Reception Desk."),
    ("Reception Corner Counter", "ReceptionCornerCounter", reception_corner, RECEPTION_STYLES,
     RECEPTION_TOP, .498, 75, "A 90-degree return for the modular reception counter."),
    ("Reception End Cabinet", "ReceptionEndCabinet", reception_end, RECEPTION_STYLES,
     RECEPTION_TOP, RECEPTION_HALF_DEPTH, 100, "A rounded cabinet for finishing the modular reception counter."),
)


def write_definition(title, key, styles, height, depth, cost, description):
    base = key == "ITWorkbench"
    prefix, default_style, (main, trim), _ = styles[0]
    asset = (prefix + " " + title).replace(" ", "_")
    paints = [
        f'            {{ Color1 "#{primary}"; Color2 "#{secondary}"; Replacement1 {style} }}'
        for _, style, first, second in styles
        for primary, secondary in (first, second)
    ]
    paint_lines = "\n".join(paints[1:])
    half_width = .99 if base else .498
    bounds = f"""[
            [ -{half_width:g}; -{depth:g} ]
            [ {half_width:g}; -{depth:g} ]
            [ {half_width:g}; {depth:g} ]
            [ -{half_width:g}; {depth:g} ]
        ]"""
    is_corner = "Corner" in key
    surface_depth = (RECEPTION_HALF_DEPTH if key.startswith("Reception") else IT_HALF_DEPTH) if is_corner else depth
    surface_y = min(surface_depth - .040, .345)
    surface_x = min(surface_y, .310) if is_corner else .371 if key.endswith(("End", "Cabinet")) else .415
    snaps = "" if base else f"""    SnapPoints
    [
        {{
            Name OnTable
            Position [ 0; {height + .010:g}; 0 ]
            Rotation [ 0; 0; 0 ]
            CheckValid False
            Surface [ [ -{surface_x:g}; -{surface_y:g} ]; [ {surface_x:g}; -{surface_y:g} ]; [ {surface_x:g}; {surface_y:g} ]; [ -{surface_x:g}; {surface_y:g} ] ]
        }}
    ]
    InteractionPoints []
"""
    types = """        Type "Staff Module"
        Category [ Common ]
        UnlockYear 0
        CanAssign False
        Environment 1
        AuraValues [ -1; -1; -1 ]
        CapAura False
        AcousticDampening 0
        AirCleaning 0
        Noisiness 0
        Lighting 0
        Wattage 0
        Water 0
        Gas 0
        AlwaysOn False
        DefaultOn False
        ValidIndoors True
        ValidOutdoors False
        ValidOutside False
        CanRotate True
        Only180Rotation False
        OnXEdge False
        OnYEdge False
""" if not base else ""
    native_base = 'MordernDesk' if base else '"Floor Plant"'
    (PACKAGE / f"{title}.tyd").write_text(f"""Furniture
{{
    Name EE_{key}
    Base {native_base}
    Thumbnail Icons/{asset}.png
    Models
    [
        {{
            File Models/{asset}.obj
            ComponentName StaffModuleBody
            Material EE_StaffDeskPaint
            Replacement Body
            Position [ 0; 0; 0 ]
            Rotation [ 0; 0; 0 ]
            Scale [ 1; 1; 1 ]
        }}
    ]
{snaps}    Furniture
    {{
        LocalizedName "{title}"
        ButtonDescription "{description}"
        FunctionCategory Staff
{types}        Cost {cost}
        ReplacementGroups [ EE_{key}Styles ]
        Replacements [ {default_style} ]
        Height1 0
        Height2 {height:g}
        BuildBoundary {bounds}
        NavBoundary {bounds}
        ColorPrimaryEnabled True
        ForceColorPrimary False
        PrimaryColorName "Body"
        ColorPrimaryDefault "#{main}"
        ColorSecondaryEnabled True
        ForceColorSecondary False
        SecondaryColorName "Trim"
        ColorSecondaryDefault "#{trim}"
        ColorTertiaryEnabled False
        AltStyles
        [
{paint_lines}
        ]
    }}
    BoxCollider
    {{
        center [ 0; {height / 2:g}; 0 ]
        size [ {2 * half_width:g}; {height:g}; {2 * depth:g} ]
    }}
}}
""", encoding="utf-8")


def export_module(title, model, modern, height, wide):
    asset = title.replace(" ", "_")
    scene, group = drafts.create_asset(title, asset, partial(model, modern=modern))
    drafts.export_asset(scene, group, asset)
    mesh = drafts.EXPORTS / f"{asset}.obj"
    (PACKAGE / "Models" / mesh.name).write_text(game_obj(mesh), encoding="utf-8")
    drafts.studio(scene, (0, 0, height / 2), (1.95, -3.15, 2.22), 2.48 if wide else 1.65, (256, 256))
    scene.render.film_transparent = True
    scene.render.image_settings.color_mode = "RGBA"
    for item in scene.collection.children[scene.name + " lighting"].objects:
        if item.type == "MESH":
            item.hide_render = True
    icon = f"Icons/{asset}.png"
    scene.render.filepath = str(PACKAGE / icon)
    bpy.ops.render.render(write_still=True, scene=scene.name)
    scene.render.filepath = f"//../Furniture/Enterprise Edition Staff/{icon}"


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    drafts.PALETTE = PALETTE
    drafts.create_palette()
    for folder in ("Models", "Icons"):
        (PACKAGE / folder).mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="siee-staff-modules-") as directory:
        drafts.EXPORTS = Path(directory)
        for title, key, model, styles, height, depth, cost, description in MODULES:
            for index, (prefix, _, _, _) in enumerate(styles):
                export_module(f"{prefix} {title}", model, index == 1, height, wide=key == "ITWorkbench")
            write_definition(title, key, styles, height, depth, cost, description)
    bpy.context.window.scene = bpy.data.scenes["Electronics IT Workbench"]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Staff Module Drafts.blend"))


if __name__ == "__main__":
    build()
