"""Build the original grid-aligned furniture around the two security desks."""

from pathlib import Path
from tempfile import TemporaryDirectory

import bpy

from build_security_cameras import PACKAGE, SOURCE, drafts, game_obj
from build_security_desks import (
    CHECKPOINT_HALF_DEPTH, CHECKPOINT_TOP, SURVEILLANCE_TOP, PALETTE,
    joined_worktop, straight_checkpoint_outline,
)


def checkpoint_corner_outline(inset):
    depth = CHECKPOINT_HALF_DEPTH - inset
    return [(-depth, -.5), (depth, -.5), (depth, -depth), (.5, -depth), (.5, depth),
            (-depth + .151, depth), (-depth + .055, depth - .022),
            (-depth + .014, depth - .069), (-depth, depth - .151)]


def surveillance_straight_outline(_inset):
    return [(-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)]


def surveillance_corner_outline(inset):
    # The two connecting faces retain their full width with a rounded outer corner.
    end = -.5 + inset
    return [(-.5, -.5), (.5, -.5), (.5, .5), (end + .175, .5),
            (end + .074, .5 - .027 - inset), (end + .023, .5 - .080 - inset),
            (-.5, .5 - .175 - inset)]


def end_outline(inset, half_depth, bevel_port):
    depth = half_depth - inset
    port_depth = depth if bevel_port else half_depth
    tip = -.5 + inset
    return [(tip + .163, -depth), (.31, -port_depth), (.5, -port_depth),
            (.5, port_depth), (.31, port_depth), (tip + .163, depth),
            (tip + .080, depth - .021), (tip + .031, depth - .067), (tip, depth - .145),
            (tip, -depth + .145), (tip + .031, -depth + .067), (tip + .080, -depth + .021)]


def feet(group, centers, finish):
    for x, y in centers:
        drafts.box(group, "Upright", (x, y, .332), (.057, .060, .624), finish, .009)
        drafts.box(group, "Leveling foot", (x, y, .019), (.081, .084, .038), "Vinyl seat", .008)


def lobby_apron(group, start, count, y):
    wood, frame = "Lobby wood", "Lobby frame"
    width = count * .059
    center = start + (count - 1) * .059 / 2
    for height in (.354, .629):
        drafts.box(group, "Privacy rail", (center, y, height), (width, .059, .039), frame, .007)
    for index in range(count):
        drafts.box(group, "Open wood screen slat", (start + index * .059, y, .490),
                   (.035, .064, .256), wood, .004)


def panel(group, finish, frame, width, depth, at):
    drafts.box(group, "Storage cabinet or rack case", (0, at, .345), (width, depth, .630), finish, .025)
    drafts.box(group, "Inset toe kick", (0, at, .043), (width - .061, depth - .065, .086), frame, .010)


def lobby_straight(group):
    joined_worktop(group, "Lobby wood", CHECKPOINT_TOP, straight_checkpoint_outline)
    feet(group, ((x, y) for x in (-.385, .385) for y in (-.319, .319)), "Lobby frame")
    lobby_apron(group, -.3835, 14, -.231)


def lobby_corner(group):
    joined_worktop(group, "Lobby wood", CHECKPOINT_TOP, checkpoint_corner_outline)
    feet(group, ((-.358, .333), (.333, .347), (.347, -.341)), "Lobby frame")
    lobby_apron(group, -.294, 11, .275)


def lobby_end(group):
    joined_worktop(group, "Lobby wood", CHECKPOINT_TOP, lambda inset: end_outline(inset, CHECKPOINT_HALF_DEPTH, bevel_port=True))
    panel(group, "Lobby wood", "Lobby frame", .673, .679, 0)
    for h in (.259, .456):
        drafts.box(group, "Recessed drawer front", (0, .343, h), (.581, .018, .174),
                   "Lobby wood", .010)
        drafts.box(group, "Recessed drawer pull", (0, .357, h + .040), (.180, .012, .020),
                   "Lobby frame", .005)


def console_straight(group):
    joined_worktop(group, "LCD housing", SURVEILLANCE_TOP, surveillance_straight_outline)
    for x in (-.371, .371):
        drafts.box(group, "Low console foot", (x, -.015, .030), (.122, .727, .060), "LCD trim", .012)
        drafts.box(group, "Cantilever upright", (x, .152, .338), (.091, .096, .614), "LCD trim", .011)
    drafts.box(group, "Cable tray", (0, .152, .581), (.817, .258, .124), "LCD trim", .014)


def console_corner(group):
    joined_worktop(group, "LCD housing", SURVEILLANCE_TOP, surveillance_corner_outline)
    feet(group, ((-.358, .333), (.333, .347), (.347, -.341)), "LCD trim")
    drafts.box(group, "Corner cable cover", (0, .142, .587), (.761, .298, .132), "LCD trim", .014)


def console_end(group):
    joined_worktop(group, "LCD housing", SURVEILLANCE_TOP, lambda inset: end_outline(inset, .5, bevel_port=False))
    panel(group, "LCD trim", "Vinyl seat", .708, .690, 0)
    drafts.box(group, "Rack face recess", (0, -.346, .362), (.552, .019, .503), "Socket shadow", .010)
    for h in (.188, .296, .404, .512):
        drafts.box(group, "Rack-mounted equipment face", (0, -.360, h), (.495, .030, .092),
                   "LCD trim", .006)
        for slot in range(6):
            drafts.box(group, "Equipment cooling slot", (-.188 + slot * .033, -.378, h),
                       (.020, .006, .035), "Socket shadow", .002)
        drafts.box(group, "Identification label", (.127, -.378, h + .017), (.129, .006, .022),
                   "Fastener steel", .003)


def steel_counter_front(group, x, y, width):
    shell, trim = "Checkpoint sheet metal", "Checkpoint hardware"
    box = drafts.box
    box(group, "Sheet-steel front panel", (x, y, .366), (width, .092, .597), shell, .015)
    box(group, "Recessed kick plate", (x, y + .029, .049), (width - .021, .138, .098), trim, .011)
    box(group, "Pressed panel inset", (x, y - .045, .387), (width - .123, .022, .407), shell, .014)
    for h in (.214, .559):
        box(group, "Folded horizontal joint", (x, y - .058, h), (width - .154, .007, .014), trim, .002)
    for side in (-1, 1):
        post = x + side * (width / 2 - .037)
        box(group, "Rolled steel edge", (post, y - .021, .365), (.064, .084, .591), trim, .009)
        for h in (.228, .555):
            box(group, "Front panel fastener", (post, y - .065, h), (.012, .007, .012), "Fastener steel", .002)


def steel_straight(group):
    joined_worktop(group, "Checkpoint hardware", CHECKPOINT_TOP, straight_checkpoint_outline)
    steel_counter_front(group, 0, -.379, .942)
    for x in (-.391, .391):
        drafts.box(group, "Folded table-side support", (x, -.052, .345), (.096, .691, .612),
                   "Checkpoint sheet metal", .012)
        drafts.box(group, "Support foot", (x, -.034, .040), (.112, .611, .080), "Checkpoint hardware", .009)


def steel_corner(group):
    joined_worktop(group, "Checkpoint hardware", CHECKPOINT_TOP, checkpoint_corner_outline)
    steel_counter_front(group, .117, -.340, .635)
    panel(group, "Checkpoint sheet metal", "Checkpoint hardware", .809, .618, .044)
    drafts.box(group, "Folded rear gusset", (-.313, .302, .369), (.132, .189, .554), "Checkpoint hardware", .015)


def steel_end(group):
    shell, trim = "Checkpoint sheet metal", "Checkpoint hardware"
    joined_worktop(group, trim, CHECKPOINT_TOP, lambda inset: end_outline(inset, CHECKPOINT_HALF_DEPTH, bevel_port=True))
    steel_counter_front(group, .011, -.365, .793)
    panel(group, shell, trim, .785, .657, .044)
    for h in (.252, .449):
        drafts.box(group, "Keyed steel drawer", (0, .382, h), (.664, .031, .170), shell, .010)
        drafts.box(group, "Drawer pull", (0, .405, h + .022), (.241, .023, .022), trim, .004)
        drafts.box(group, "Drawer lock", (.257, .402, h + .028), (.025, .010, .022), "Fastener steel", .003)


def crt_pedestal(group, x, width):
    shell, trim = "CRT housing", "CRT frame"
    box = drafts.box
    box(group, "Electronics pedestal", (x, .041, .351), (width, .710, .643), shell, .014)
    box(group, "Full length steel skid", (x, .041, .033), (width + .026, .786, .066), trim, .012)
    box(group, "Cut-in service panel", (x, -.319, .344), (width - .093, .027, .471), trim, .012)
    for h in (.198, .230, .262, .294):
        box(group, "Horizontal ventilation slot", (x, -.336, h), (width - .151, .009, .011), "Socket shadow", .002)
    box(group, "Cabinet latch", (x, -.343, .481), (.096, .016, .023), "Fastener steel", .004)


def crt_straight(group):
    joined_worktop(group, "CRT frame", SURVEILLANCE_TOP, surveillance_straight_outline)
    crt_pedestal(group, -.305, .318)
    crt_pedestal(group, .305, .318)
    drafts.box(group, "Steel cable raceway", (0, .303, .550), (.718, .187, .206), "CRT frame", .013)


def crt_corner(group):
    joined_worktop(group, "CRT frame", SURVEILLANCE_TOP, surveillance_corner_outline)
    crt_pedestal(group, .071, .679)
    drafts.box(group, "Rolled corner support", (-.356, .213, .343), (.091, .209, .624), "CRT frame", .016)
    drafts.box(group, "Corner support foot", (-.356, .213, .020), (.127, .234, .040), "Vinyl seat", .011)


def crt_end(group):
    shell, trim = "CRT housing", "CRT frame"
    box = drafts.box
    joined_worktop(group, trim, SURVEILLANCE_TOP, lambda inset: end_outline(inset, .5, bevel_port=False))
    panel(group, shell, trim, .736, .735, .031)
    box(group, "Recessed rack opening", (0, -.341, .360), (.577, .019, .519), "Socket shadow", .012)
    for x in (-.276, .276):
        box(group, "Equipment rack rail", (x, -.353, .360), (.030, .037, .512), "Fastener steel", .004)
    for h in (.204, .345, .494):
        box(group, "Rack unit face", (0, -.369, h), (.529, .044, .113), trim, .006)
        box(group, "Inset unit control strip", (-.064, -.397, h), (.267, .012, .053), "Socket shadow", .004)
        for x in (.096, .138, .180):
            box(group, "Unit switch", (x, -.399, h), (.020, .013, .025), "Ivory pushbutton", .003)


# A corner has ports on local -X and +Z. End modules have one port on -X.
MODULES = (
    ("Checkpoint Straight Counter", lobby_straight, "Steel Straight Counter", steel_straight, "CheckpointStraight",
     45, CHECKPOINT_TOP, .454, "Repeatable counter for the Open Lobby Post and Steel Checkpoint Counter."),
    ("Checkpoint Corner Counter", lobby_corner, "Steel Corner Counter", steel_corner, "CheckpointCorner",
     55, CHECKPOINT_TOP, .498, "A 90-degree turn for the modular checkpoint counter."),
    ("Checkpoint End Pedestal", lobby_end, "Steel End Pedestal", steel_end, "CheckpointEnd",
     65, CHECKPOINT_TOP, .454, "A finished end with drawers for the modular checkpoint counter."),
    ("Surveillance Rear Worktop", console_straight, "CRT Rear Worktop", crt_straight, "SurveillanceStraight",
     60, SURVEILLANCE_TOP, .498, "Lines up behind the surveillance console and keeps both side service points accessible."),
    ("Surveillance Corner Worktop", console_corner, "CRT Corner Worktop", crt_corner, "SurveillanceCorner",
     70, SURVEILLANCE_TOP, .498,
     "A 90-degree turn for the modular surveillance worktop."),
    ("Surveillance Rack End", console_end, "CRT Rack End", crt_end, "SurveillanceEnd", 95, SURVEILLANCE_TOP, .454,
     "A finished end with a decorative equipment rack and a usable worktop."),
)


def write_furniture(title, key, cost, height, front, description):
    asset = title.replace(" ", "_")
    lobby = key.startswith("Checkpoint")
    main, trim = ("C9AE7C", "404649") if lobby else ("D3D8DA", "41494D")
    alt_main, alt_trim = ("755238", "E7E0CD") if lobby else ("41474B", "637F91")
    base_style, alternate_style = ("OpenLobbyPost", "SteelCheckpointCounter") if lobby else ("LowLCDConsole", "CRTRackConsole")
    alternate_paints = (("BDB6A2", "43494B"), ("55788E", "7A8588")) if lobby else (
        ("DAD1B8", "414748"), ("6F7567", "272B2D"))
    presets = ((base_style, alt_main, alt_trim), *((alternate_style, a, b) for a, b in alternate_paints))
    paint_lines = "\n".join(f'            {{ Color1 "#{a}"; Color2 "#{b}"; Replacement1 {style} }}'
                            for style, a, b in presets)
    # Keep authored worktop edges at the grid line with clearance for placement.
    back = .454 if key == "SurveillanceStraight" else front
    footprint = f"""[
            [ -0.498; -{back:g} ]
            [ 0.498; -{back:g} ]
            [ 0.498; {front:g} ]
            [ -0.498; {front:g} ]
        ]"""
    (PACKAGE / f"{title}.tyd").write_text(f"""Furniture
{{
    Name EE_{key}
    Base "Floor Plant"
    Thumbnail Icons/{asset}.png
    Models
    [
        {{
            File Models/{asset}.obj
            ComponentName SecurityModuleBody
            Material EE_SecurityDeskPaint
            Replacement Body
            Position [ 0; 0; 0 ]
            Rotation [ 0; 0; 0 ]
            Scale [ 1; 1; 1 ]
        }}
    ]
    SnapPoints
    [
        {{
            Name OnTable
            Position [ 0; {height:g}; 0 ]
            Rotation [ 0; 0; 0 ]
            CheckValid False
            Surface [ [ -0.39; -0.35 ]; [ 0.39; -0.35 ]; [ 0.39; 0.35 ]; [ -0.39; 0.35 ] ]
        }}
    ]
    InteractionPoints []
    Furniture
    {{
        LocalizedName "{title}"
        ButtonDescription "{description}"
        ReplacementGroups [ EE_{key}Styles ]
        Replacements [ {base_style} ]
        Type "Security Module"
        Category [ Common ]
        FunctionCategory Security
        UnlockYear 0
        Cost {cost}
        CanAssign False
        Environment 0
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
        Height1 0
        Height2 {height:g}
        BuildBoundary {footprint}
        NavBoundary {footprint}
        ColorPrimaryEnabled True
        PrimaryColorName "Body"
        ColorPrimaryDefault "#{main}"
        ColorSecondaryEnabled True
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
        center [ 0; {height / 2:g}; {(front - back) / 2:g} ]
        size [ 0.996; {height:g}; {front + back:g} ]
    }}
}}
""", encoding="utf-8")


def export_module(title, model, view):
    asset = title.replace(" ", "_")
    scene, group = drafts.create_asset(title, asset, model)
    drafts.export_asset(scene, group, asset)
    mesh = drafts.EXPORTS / f"{asset}.obj"
    (PACKAGE / "Models" / mesh.name).write_text(game_obj(mesh), encoding="utf-8")
    drafts.studio(scene, (0, 0, .38), view, 1.78, (256, 256))
    scene.render.film_transparent = True
    scene.render.image_settings.color_mode = "RGBA"
    for item in scene.collection.children[scene.name + " lighting"].objects:
        if item.type == "MESH":
            item.hide_render = True
    icon = f"Icons/{asset}.png"
    scene.render.filepath = str(PACKAGE / icon)
    bpy.ops.render.render(write_still=True, scene=scene.name)
    scene.render.filepath = f"//../Furniture/Enterprise Edition Security/{icon}"


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    drafts.PALETTE = PALETTE
    drafts.create_palette()
    for folder in ("Models", "Icons"):
        (PACKAGE / folder).mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="siee-security-modules-") as scratch:
        drafts.EXPORTS = Path(scratch)
        for title, model, alt_title, alt_model, key, cost, height, front, description in MODULES:
            view = (2.1, 3.5, 2.3) if key == "CheckpointEnd" else (2.1, -3.5, 2.3)
            export_module(title, model, view)
            export_module(alt_title, alt_model, view)
            write_furniture(title, key, cost, height, front, description)
    bpy.context.window.scene = bpy.data.scenes[MODULES[0][0]]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Security Module Drafts.blend"))


if __name__ == "__main__":
    build()
