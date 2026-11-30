"""Build original desk shells around the stock seats and CCTV feed openings."""

import math
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy

from build_security_cameras import PACKAGE, SOURCE, circle, drafts, elliptical_loft, game_obj


PALETTE = {
    "Checkpoint sheet metal": ("BDB6A2", .59, 0),
    "Checkpoint hardware": ("43494B", .68, 0),
    "CRT housing": ("DAD1B8", .58, 0),
    "CRT frame": ("414748", .66, 0),
    "Vinyl seat": ("323637", .75, 0),
    "Socket shadow": ("25292A", .85, 0),
    "Fastener steel": ("A2ABAA", .46, 0),
    "Worktop laminate": ("3F4947", .70, 0),
    "Ivory pushbutton": ("C7BEA9", .56, 0),
    "Indicator green": ("7AB395", .52, .24),
    "Indicator amber": ("CA8E4E", .53, .20),
    "Screen placeholder": ("3D514C", .36, 0),
    "Neutral stage": ("A7AFB1", .82, 0),
    "Lobby wood": ("C9AE7C", .62, 0),
    "Lobby frame": ("404649", .66, 0),
    "LCD housing": ("D3D8DA", .59, 0),
    "LCD trim": ("41494D", .65, 0),
}

CHECKPOINT_TOP = .743
SURVEILLANCE_TOP = .738
CHECKPOINT_HALF_DEPTH = .454


def joined_worktop(group, finish, top, outline, depth_offset=0):
    """Bevel the exposed outline while keeping joining faces on the tile edge."""
    sections = ((-.092, .014), (-.070, 0), (-.012, 0), (0, .007))
    drafts.loft(group, "Worktop", [
        [(x, depth + depth_offset, top + height) for x, depth in outline(inset)]
        for height, inset in sections
    ], finish)


def straight_checkpoint_outline(inset, half_width=.5):
    depth = CHECKPOINT_HALF_DEPTH - inset
    return [(-half_width, -depth), (half_width, -depth),
            (half_width, depth), (-half_width, depth)]


def surveillance_desk_outline(inset):
    # The full rear edge meets the two rear worktops. Ease the operator edge.
    side = .952 - inset
    front = -.451 + inset
    return [(-side + .073, front), (side - .073, front), (side, front + .073),
            (side, .239), (1, .365), (1, .5), (0, .5), (-1, .5),
            (-1, .365), (-side, .239), (-side, front + .073)]


def operator_seat(group, depth, facing):
    box = drafts.box
    pad = "Vinyl seat"
    stem = "Fastener steel"
    other = "Socket shadow"
    elliptical_loft(group, "Chair column", circle(.052, (.093, .417)), stem, location=(0, depth, 0), segments=20)
    for index in range(5):
        angle = math.tau * index / 5
        x, dy = math.cos(angle), math.sin(angle)
        box(group, "Five-spoke seat base", (.096 * x, depth + .096 * dy, .065),
            (.193, .034, .034), other, .007, rotation=(0, 0, angle))
        elliptical_loft(group, "Caster wheel", circle(.031, (-.014, .014)), other,
                        location=(.187 * x, depth + .187 * dy, .031),
                        rotation=(0, math.pi / 2, angle), segments=14)
    box(group, "Formed operator seat", (0, depth, .454), (.454, .362, .078), pad, .028)
    box(group, "Seat-back support", (0, depth + .168 * facing, .610), (.080, .034, .308),
        stem, .009, rotation=(-.13 * facing, 0, 0))
    box(group, "Vinyl back cushion", (0, depth + .190 * facing, .758), (.395, .071, .265),
        pad, .030, rotation=(-.13 * facing, 0, 0))


def steel_checkpoint_counter(group):
    shell = "Checkpoint sheet metal"
    trim = "Checkpoint hardware"
    box = drafts.box
    box(group, "Recessed steel toe kick", (0, -.833, .052), (1.762, .188, .104), trim, .012)
    box(group, "Full height steel modesty panel", (0, -.892, .444), (1.909, .138, .721), shell, .023)
    box(group, "Pressed front insert", (0, -.959, .402), (1.760, .018, .481), shell, .017)
    for z in (.205, .614):
        box(group, "Folded horizontal seam", (0, -.966, z), (1.729, .007, .016), trim, .002)
    for x in (-.907, .907):
        box(group, "Rolled vertical counter corner", (x, -.926, .427), (.067, .090, .675), trim, .010)
        box(group, "Side support with open seat bay", (x, -.535, .363), (.106, .658, .669), shell, .018)
        box(group, "Inset side toe kick", (x, -.562, .047), (.093, .552, .094), trim, .011)
    joined_worktop(group, trim, CHECKPOINT_TOP,
                   lambda inset: straight_checkpoint_outline(inset, half_width=1), depth_offset=-.5)
    box(group, "Visitor transaction ledge", (0, -.828, .905), (1.924, .299, .082), trim, .019)
    for x in (-.731, .731):
        box(group, "Transaction ledge riser", (x, -.822, .813), (.136, .118, .149), shell, .012)
    for x in (-.654, .654):
        box(group, "Paperwork drawer housing", (x, -.165, .580), (.355, .303, .192), shell, .014)
        box(group, "Drawer slot handle", (x, -.021, .606), (.148, .014, .027), trim, .005)
        box(group, "Key recess", (x + .111, -.019, .604), (.017, .006, .022), "Fastener steel", .004)
    box(group, "Incident log pad", (-.293, -.428, .742), (.220, .256, .012), "Ivory pushbutton", .004)
    box(group, "Counter radio base", (.479, -.530, .759), (.131, .162, .049), trim, .010)
    box(group, "Handset", (.479, -.542, .794), (.064, .137, .031), "Socket shadow", .009)
    operator_seat(group, .263, 1)


def open_lobby_post(group):
    wood, frame = "Lobby wood", "Lobby frame"
    box = drafts.box
    joined_worktop(group, wood, CHECKPOINT_TOP,
                   lambda inset: straight_checkpoint_outline(inset, half_width=1), depth_offset=-.5)
    box(group, "Recessed underside rail", (0, -.485, .637), (1.667, .105, .057), frame, .012)
    for x in (-.836, .837):
        box(group, "Open frame top runner", (x, -.480, .639), (.063, .686, .059), frame, .009)
    for y in (-.192, -.768):
        drafts.tube(group, "Splayed steel leg", [(-.788, y, .646), (-.841, y, .397), (-.908, y, .040)],
                    .026, frame, bevel_resolution=1)
        box(group, "Rubber leveling foot", (-.908, y, .018), (.058, .067, .036), "Vinyl seat", .009)

    box(group, "Single rounded storage pedestal", (.745, -.432, .340), (.323, .636, .610), wood, .039)
    box(group, "Inset pedestal plinth", (.745, -.432, .032), (.254, .562, .064), frame, .012)
    for z in (.274, .471):
        box(group, "Pedestal drawer seam", (.748, -.115, z), (.252, .008, .015), frame, .003)
        box(group, "Pedestal recessed pull", (.748, -.107, z + .063), (.119, .016, .021), frame, .005)
    box(group, "Upper privacy rail", (-.106, -.714, .629), (1.370, .060, .043), frame, .009)
    box(group, "Lower privacy rail", (-.106, -.714, .354), (1.370, .058, .035), frame, .007)
    for index in range(23):
        x = -.755 + index * .059
        box(group, "Open wood screen slat", (x, -.715, .490), (.035, .065, .256), wood, .004)
    box(group, "Inset paperwork tray", (-.375, -.377, .751), (.258, .184, .021), frame, .009)
    box(group, "Incident log", (-.378, -.390, .765), (.215, .146, .012), "Ivory pushbutton", .005)
    elliptical_loft(group, "Dark cable grommet", circle(.024, (0, .007)), frame,
                    location=(.463, -.765, .741), segments=20)
    operator_seat(group, .263, 1)


def monitor_case(group, x, height, depth, tilt):
    """Form a deep housing with an open bezel around the stock feed plane."""
    yaw = math.copysign(.138, x)

    def section(width, tall, bevel, offset, slope=1):
        w, h = width / 2, tall / 2
        points = ((-w + bevel, -h), (w - bevel, -h), (w, -h + bevel), (w, h - bevel),
                  (w - bevel, h), (-w + bevel, h), (-w, h - bevel), (-w, -h + bevel))
        return [(x + u, depth + offset - slope * (yaw * u + tilt * v), height + v) for u, v in points]

    drafts.loft(group, "Tapered CRT electronics shell", [
        section(.655, .355, .025, .324, .16), section(.762, .438, .020, .292, .30),
        section(.826, .475, .016, .063), section(.828, .478, .017, -.018),
    ], "CRT housing", cap_end=False)
    drafts.loft(group, "Open molded CRT bezel", [
        section(.828, .478, .017, -.015), section(.813, .471, .020, -.026),
        section(.691, .397, .027, -.029), section(.683, .392, .031, -.006),
        section(.683, .392, .031, .006),
    ], "CRT frame", cap_start=False, cap_end=False)
    for side in (-1, 1):
        drafts.box(group, "CRT case corner screw",
                   (x + side * .382, depth - yaw * side * .382 - .033, height),
                   (.013, .010, .012), "Fastener steel", .002)


def crt_rack_console(group):
    box = drafts.box
    shell = "CRT housing"
    trim = "CRT frame"
    for x in (-.717, .717):
        box(group, "Console steel pedestal", (x, .019, .344), (.438, .686, .660), shell, .021)
        box(group, "Tapered skid base", (x, .022, .036), (.451, .720, .072), trim, .010)
        box(group, "Pedestal service door", (x, -.327, .343), (.324, .025, .464), trim, .014)
        box(group, "Pedestal latch", (x + .105, -.344, .466), (.039, .011, .056), "Fastener steel", .005)
        for index in range(5):
            box(group, "Equipment ventilation slots", (x, -.343, .200 + index * .029),
                (.190, .008, .012), "Socket shadow", .0018)
    box(group, "Pedestal support across back", (0, .371, .435), (1.648, .090, .389), trim, .015)
    joined_worktop(group, trim, SURVEILLANCE_TOP, surveillance_desk_outline)
    box(group, "Control deck face", (0, -.233, .754), (1.738, .310, .068),
        "Worktop laminate", .012, rotation=(.235, 0, 0))
    for x in (-.905, .905):
        box(group, "Rack upright", (x, .231, 1.280), (.103, .136, 1.124), trim, .009)
    for z in (.863, 1.359, 1.854):
        box(group, "Rear CRT rack brace", (0, .361, z), (1.826, .060, .067), trim, .007)
    for x in (-.459, .459):
        monitor_case(group, x, 1.122, .001, 0)
        monitor_case(group, x, 1.605, -.054, .253)

    for index in range(12):
        x = -.543 + .064 * index
        paint = "Indicator amber" if index in (2, 8) else "Indicator green" if index in (1, 6, 10) else "Ivory pushbutton"
        box(group, "Switch recess", (x, -.243, .785), (.038, .049, .010), "Socket shadow", .006,
            rotation=(.235, 0, 0))
        box(group, "Console switch or indicator", (x, -.241, .791), (.023, .030, .009), paint, .004,
            rotation=(.235, 0, 0))
    for x in (.306, .440):
        elliptical_loft(group, "Rotary control", circle(.024, (0, .019)), trim,
                        location=(x, -.238, .787), rotation=(.235, 0, 0), segments=18)
    box(group, "Padded operator wrist rest", (0, -.425, .744), (.876, .063, .029), "Vinyl seat", .010)
    operator_seat(group, -.780, -1)


LCD_PANELS = (
    ("Display1", -.397, 1.300, -.035, .146),
    ("Display2", .397, 1.300, -.035, .146),
    ("Display3", .397, .957, -.093, -.080),
    ("Display4", -.397, .957, -.093, -.080),
)


def lcd_monitor(group, part, x, height, depth, tilt):
    housing, trim = "LCD housing", "LCD trim"
    yaw = math.copysign(.194, x)

    def point(u, v, inset):
        return (x + u, depth + inset - yaw * u - tilt * v, height + v)

    def section(width, tall, inset):
        w, h = width / 2, tall / 2
        bevel = .014
        return [point(u, v, inset) for u, v in ((-w + bevel, -h), (w - bevel, -h), (w, -h + bevel),
                (w, h - bevel), (w - bevel, h), (-w + bevel, h), (-w, h - bevel), (-w, -h + bevel))]

    drafts.loft(group, "Slim screen back", [section(.618, .290, .059), section(.677, .330, .040),
                section(.686, .338, .013)], housing, cap_end=False)
    drafts.loft(group, "Slim screen bezel", [section(.686, .338, .014), section(.682, .334, -.008),
                section(.640, .292, -.009), section(.627, .283, .010)], trim, cap_start=False, cap_end=False)
    dimensions = ((-.323, -.150), (.323, -.150), (.323, .150), (-.323, .150))
    screen = drafts.mesh_object(group, "Live feed surface " + part,
                                [point(u, v, .004) for u, v in dimensions], [(0, 1, 2, 3)], "Screen placeholder")
    screen["export_part"] = part
    uv_data = screen.data.uv_layers.new().data
    for loop, uv in zip(uv_data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop.uv = uv
    drafts.box(group, "Monitor status light", point(.281, -.156, -.010),
               (.020, .006, .004), "Indicator green", .001)


def low_lcd_console(group):
    shell, trim = "LCD housing", "LCD trim"
    box = drafts.box
    for x in (-.787, .787):
        box(group, "Wide low foot rail", (x, -.016, .030), (.166, .786, .060), trim, .013)
        box(group, "Open console leg", (x, .169, .340), (.115, .120, .602), trim, .015)
        box(group, "Cantilever support", (x, -.026, .615), (.122, .564, .099), trim, .012)
        box(group, "Under-desk equipment caddy", (x, .166, .461), (.207, .248, .208), shell, .016)
        for z in (.411, .447, .485):
            box(group, "Caddy vent", (x, .037, z), (.124, .013, .012), trim, .002)
    box(group, "Back cable rail", (0, .239, .518), (1.581, .112, .083), trim, .010)
    joined_worktop(group, shell, SURVEILLANCE_TOP, surveillance_desk_outline)
    box(group, "Recessed operator work surface", (0, -.264, .738), (1.123, .310, .020), "Worktop laminate", .010)
    box(group, "Shallow switch pad", (0, -.192, .755), (.735, .096, .025), trim, .008)
    for index in range(11):
        box(group, "Low membrane switch", (-.290 + index * .058, -.192, .772), (.027, .041, .011),
            "Indicator green" if index in (1, 4, 7) else shell, .003)
    box(group, "Preview jog wheel base", (.462, -.253, .758), (.128, .126, .024), trim, .010)
    elliptical_loft(group, "Preview jog wheel", circle(.035, (0, .017)), shell,
                    location=(.462, -.253, .769), segments=22)
    box(group, "Cable chase behind display array", (0, .146, .974), (1.432, .151, .095), trim, .014)
    for x in (-.397, .397):
        box(group, "Monitor stanchion", (x, .109, 1.005), (.067, .084, .529), trim, .013)
        box(group, "Recessed top monitor arm", (x, .075, 1.296), (.118, .129, .064), trim, .013)
        box(group, "Recessed lower monitor arm", (x, .038, .953), (.123, .193, .063), trim, .013)
    for panel in LCD_PANELS:
        lcd_monitor(group, *panel)
    operator_seat(group, -.780, -1)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    drafts.PALETTE = PALETTE
    drafts.create_palette()
    for folder in ("Models", "Icons", "Textures"):
        (PACKAGE / folder).mkdir(parents=True, exist_ok=True)
    paints = {"Checkpoint sheet metal": "FF0000", "Checkpoint hardware": "00FF00",
              "CRT housing": "FF0000", "CRT frame": "00FF00",
              "Lobby wood": "FF0000", "Lobby frame": "00FF00",
              "LCD housing": "FF0000", "LCD trim": "00FF00"}
    drafts.write_palette(PACKAGE / "Textures/SecurityDeskPaint.png",
                         (paints.get(name, swatch[0]) for name, swatch in PALETTE.items()))
    drafts.write_palette(PACKAGE / "Textures/SecurityDeskExtra.png",
                         ("1EFF00" if name.startswith("Indicator") else "3700FF" if name in paints else "1E0000"
                          for name in PALETTE))

    styles = (
        ("Steel Checkpoint Counter", steel_checkpoint_counter, .498, (2.0, -3.8, 2.25), 2.63),
        ("CRT Rack Console", crt_rack_console, .919, (2.15, -3.8, 2.35), 2.88),
        ("Open Lobby Post", open_lobby_post, .449, (2.35, -3.9, 2.45), 2.65),
        ("Low LCD Console", low_lcd_console, .750, (2.12, -4.0, 2.30), 2.70),
    )
    with TemporaryDirectory(prefix="siee-security-desks-") as scratch:
        drafts.EXPORTS = Path(scratch)
        for title, model, height, view, width in styles:
            asset = title.replace(" ", "_")
            scene, group = drafts.create_asset(title, asset, model)
            drafts.export_asset(scene, group, asset)
            mesh = drafts.EXPORTS / f"{asset}.obj"
            (PACKAGE / "Models" / mesh.name).write_text(game_obj(mesh), encoding="utf-8")
            if model is low_lcd_console:
                for part, *_ in LCD_PANELS:
                    display = next(item for item in group.objects if item.get("export_part") == part)
                    display["export_part"] = "screen"
                    filename = asset + "_" + part
                    drafts.export_asset(scene, group, filename, part="screen")
                    mesh = drafts.EXPORTS / f"{filename}.obj"
                    (PACKAGE / "Models" / mesh.name).write_text(game_obj(mesh, palette=False), encoding="utf-8")
                    display["export_part"] = part
            drafts.studio(scene, (0, 0, height), view, width, (256, 256))
            scene.render.film_transparent = True
            scene.render.image_settings.color_mode = "RGBA"
            for item in scene.collection.children[scene.name + " lighting"].objects:
                if item.type == "MESH":
                    item.hide_render = True
            if model is crt_rack_console:
                # Mock glass appears in the catalog icon only. The game renders its
                # four stock monitors through the exported bezels.
                for x in (-.459, .459):
                    for z, depth, tilt in ((1.122, .001, 0), (1.605, -.054, .253)):
                        drafts.box(group, "Catalog screen placeholder", (x, depth + .002, z),
                                   (.694, .009, .411), "Screen placeholder", .008,
                                   rotation=(-math.atan(tilt), 0, -math.atan(math.copysign(.138, x))))
            scene.render.filepath = str(PACKAGE / "Icons" / f"{asset}.png")
            bpy.ops.render.render(write_still=True, scene=scene.name)
            scene.render.filepath = f"//../Furniture/Enterprise Edition Security/Icons/{asset}.png"
    bpy.context.window.scene = bpy.data.scenes[styles[0][0]]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Security Desk Drafts.blend"))


if __name__ == "__main__":
    build()
