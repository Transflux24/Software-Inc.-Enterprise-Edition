"""Build the portable air purifier meshes, paint textures, and thumbnails in Blender 4.2."""

import math
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy
from mathutils import Vector

from build_temperature_drafts import PACKAGE, SOURCE, circle, drafts, elliptical_loft, game_obj


PALETTE = {
    "Purifier cabinet": ("C4B394", .57, 0),
    "Cabinet trim": ("5D493C", .64, 0),
    "Console shell": ("E1D4AF", .6, 0),
    "Console trim": ("78563F", .67, 0),
    "Intake cavity": ("2C2B29", .82, 0),
    "Woven intake": ("655D51", .86, 0),
    "Rubber foot": ("242727", .85, 0),
    "Brushed fastener": ("9F9990", .49, 0),
    "Power pilot": ("DCAB60", .55, .32),
    "Neutral stage": ("A7AFB1", .82, 0),
    "Drum shell": ("E6E3D8", .56, 0),
    "Drum grille": ("80917A", .66, 0),
    "Pebble shell": ("BEBBB2", .60, 0),
    "Pebble grille": ("8EA9B4", .61, 0),
    "Cool pilot": ("92CEB3", .48, .32),
    "Commercial cabinet shell": ("527082", .59, 0),
    "Commercial cabinet trim": ("3A4144", .65, 0),
    "Rolling scrubber shell": ("C47940", .59, 0),
    "Rolling scrubber trim": ("3D4345", .66, 0),
}


def filter_cabinet(group):
    shell = "Purifier cabinet"
    trim = "Cabinet trim"
    box = drafts.box
    for x in (-.188, .188):
        for y in (-.116, .116):
            box(group, "Rubber-tipped short foot", (x, y, .035), (.070, .066, .070), "Rubber foot", .009)
    box(group, "Pressed bottom pan", (0, 0, .087), (.460, .308, .047), trim, .011)

    # The front fascia stops below the high rear edge of the tilted outlet lid.
    angle = math.atan(.43)
    rings = [drafts.ring(.456, -.150, .150, .017, .097),
             drafts.ring(.490, -.164, .164, .017, .121)]
    top = drafts.ring(.490, -.164, .164, .017, .859)
    rings.append([(x, y, z + .43 * y) for x, y, z in top])
    drafts.loft(group, "Sloped folded-steel housing", rings, shell)
    lid = ((0, .009, .863), (angle, 0, 0))
    drafts.framed_box(group, "Raised lid frame", lid, (0, 0, .007), (.458, .298, .027), shell, .009)
    drafts.framed_box(group, "Recessed exhaust cavity", lid, (0, .026, .022), (.371, .197, .011), "Intake cavity", .004)
    for i in range(8):
        drafts.framed_box(group, "Angled top outlet louver", lid, (0, -.052 + .022 * i, .032),
                          (.362, .010, .017), trim, .0015)

    box(group, "Removable filter cassette frame", (0, -.170, .422), (.423, .035, .545), trim, .010)
    box(group, "Recess behind removable cassette", (0, -.186, .420), (.383, .007, .480), "Intake cavity", .006)
    for i in range(12):
        box(group, "Pressed intake slat", (0, -.194, .208 + .037 * i), (.375, .013, .014), trim, .002)
    for x in (-.136, .136):
        box(group, "Cassette upright brace", (x, -.193, .414), (.014, .016, .448), trim, .002)
    for x in (-.193, .193):
        box(group, "Cassette latch", (x, -.188, .663), (.022, .016, .019), "Brushed fastener", .003)
    box(group, "Mechanical control fascia", (0, -.167, .735), (.415, .024, .052), trim, .004)
    box(group, "Recess for rocker switch", (.151, -.181, .735), (.044, .010, .032), "Intake cavity", .004)
    box(group, "Rocker switch", (.151, -.188, .736), (.028, .013, .023), "Rubber foot", .003,
        rotation=(.16, 0, 0))
    box(group, "Power pilot on fascia", (-.156, -.182, .736), (.025, .010, .009), "Power pilot", .003)
    for y in (-.091, -.065, -.039):
        for sign in (-1, 1):
            box(group, "Stamped side vents", (.245 * sign, y, .509), (.003, .011, .255), "Intake cavity", .001)


def low_console(group):
    shell = "Console shell"
    trim = "Console trim"
    box = drafts.box
    for x in (-.119, .119):
        box(group, "Short rubber runner", (x, -.002, .010), (.040, .158, .020), "Rubber foot", .004)
    rings = [drafts.ring(.307, -.106, .096, .018, .018),
             drafts.ring(.342, -.113, .111, .022, .039),
             drafts.ring(.340, -.077, .109, .019, .160),
             drafts.ring(.315, -.068, .096, .018, .175)]
    drafts.loft(group, "Wide sloping console shell", rings, shell)
    face = ((0, -.096, .098), (-math.atan(.298), 0, 0))
    panel = drafts.framed_box
    panel(group, "Inset intake surround", face, (0, -.006, 0), (.296, .019, .091), trim, .008)
    panel(group, "Cloth grille backing", face, (-.032, -.016, -.002), (.213, .009, .070), "Intake cavity", .006)
    for i in range(8):
        panel(group, "Horizontal grille fabric weft", face, (-.032, -.021, -.030 + i * .0083),
              (.201, .003, .0032), "Woven intake", .0005)
    for i in range(19):
        panel(group, "Vertical grille fabric warp", face, (-.1265 + i * .0105, -.0205, -.001),
              (.0024, .003, .060), "Woven intake", .0005)
    knob_location = Vector(face[0]) + Vector((.116, -.019, .010))
    elliptical_loft(group, "Side-mounted rotary dial", circle(.019, (0, .017)), trim,
                    location=knob_location, rotation=(math.pi / 2 + face[1][0], 0, 0), segments=20)
    box(group, "Dial index", (.116, -.130, .115), (.0033, .004, .008), "Brushed fastener", .0007)
    panel(group, "Power pilot below dial", face, (.114, -.014, -.026), (.016, .006, .007), "Power pilot", .002)
    box(group, "Recessed upper outlet", (0, .045, .175), (.266, .066, .004), "Intake cavity", .005)
    for y in (.023, .035, .047, .059, .071):
        box(group, "Rearward blowout vane", (0, y, .177), (.258, .004, .005), trim, .001,
            rotation=(.24, 0, 0))


def perforated_band(group, name, axes, center_y, bottom, top, columns, rows, hole_size, material):
    """Make open holes over the curved panel, including the inner edge of each perforation."""
    outline = ((0, 0), (.5, 0), (1, 0), (1, .5), (1, 1), (.5, 1), (0, 1), (0, .5))
    vertices, faces = [], []
    for row in range(rows):
        for column in range(columns):
            start = len(vertices)
            for loop in range(3):
                thickness = .003 if loop == 2 else 0
                for i, (u, v) in enumerate(outline):
                    if loop:
                        angle = -3 * math.pi / 4 + i * math.pi / 4
                        u = .5 + hole_size[0] * math.cos(angle)
                        v = .5 + hole_size[1] * math.sin(angle)
                    theta = math.tau * (column + u) / columns
                    height = bottom + (top - bottom) * (row + v) / rows
                    vertices.append(((axes[0] - thickness) * math.cos(theta),
                                     center_y + (axes[1] - thickness) * math.sin(theta), height))
            for i in range(8):
                j = (i + 1) % 8
                faces.append((start + i, start + j, start + j + 8, start + i + 8))
                faces.append((start + i + 8, start + j + 8, start + j + 16, start + i + 16))
    panel = drafts.mesh_object(group, name, vertices, faces, material)
    for polygon in panel.data.polygons:
        if polygon.index % 2 == 0:
            polygon.use_smooth = True


def drum_purifier(group):
    shell = "Drum shell"
    grille = "Drum grille"
    center_y = -.014
    location = (0, center_y, 0)
    elliptical_loft(group, "Inboard rubber plinth", [(.147, .147, 0), (.158, .158, .004),
                    (.162, .162, .020), (.165, .165, .028)], "Rubber foot", location=location, segments=48)
    elliptical_loft(group, "Lower wraparound trim", circle(.180, (.023, .030, .062)),
                    grille, location=location, segments=48)
    elliptical_loft(group, "Dark filter core behind perforations", circle(.166, (.055, .445)),
                    "Intake cavity", location=location, segments=48)
    perforated_band(group, "Perforated 360-degree filter sleeve", (.181, .181), center_y,
                    .061, .440, 32, 7, (.31, .32), grille)
    elliptical_loft(group, "Soft-edged drum shell", [(.178, .178, .432), (.183, .183, .448),
                    (.183, .183, .479), (.182, .182, .843), (.179, .179, .888),
                    (.170, .170, .918), (.153, .153, .934), (.145, .145, .934),
                    (.144, .144, .913)], shell, location=location, segments=64, capped=False)
    elliptical_loft(group, "Recessed circular outlet", circle(.145, (.908, .913)),
                    "Intake cavity", location=location, segments=48)
    elliptical_loft(group, "Outlet rim", [(.147, .147, .914), (.147, .147, .931),
                    (.140, .140, .934), (.137, .137, .919)], grille,
                    location=location, segments=48, capped=False)
    for i in range(22):
        angle = math.tau * i / 22
        drafts.box(group, "Radial outlet vane", (.095 * math.cos(angle), center_y + .095 * math.sin(angle), .923),
                   (.091, .010, .017), grille, .002, rotation=(0, 0, angle + .08))
    elliptical_loft(group, "Center control disk", [(.056, .056, .914), (.053, .053, .934), (.048, .048, .939)],
                    shell, location=location, segments=40)
    drafts.box(group, "Recessed control indicator", (0, center_y - .177, .791),
               (.052, .012, .023), "Intake cavity", .006)
    drafts.box(group, "Power light on drum", (0, center_y - .185, .791),
               (.028, .005, .007), "Cool pilot", .002)


def pebble_purifier(group):
    shell = "Pebble shell"
    grille = "Pebble grille"
    elliptical_loft(group, "Recessed oval anti-slip pad", [(.104, .069, 0), (.117, .079, .005),
                    (.120, .081, .015)], "Rubber foot", segments=48)
    elliptical_loft(group, "Elliptical bottom shell", [(.116, .075, .011), (.145, .093, .016),
                    (.163, .105, .028), (.169, .109, .045), (.169, .109, .056)], shell, segments=64)
    elliptical_loft(group, "Inset rounded intake cavity", [(.157, .096, .049), (.161, .100, .060),
                    (.161, .100, .091), (.161, .100, .097)], "Intake cavity", segments=60)
    perforated_band(group, "Wraparound oval intake slots", (.168, .109), 0,
                    .053, .097, 40, 1, (.32, .36), grille)
    elliptical_loft(group, "Rounded upper shell and recessed outlet lip", [(.169, .110, .093),
                    (.171, .111, .106), (.167, .108, .123), (.157, .101, .141),
                    (.140, .089, .157), (.116, .078, .168), (.098, .067, .170),
                    (.091, .060, .165), (.089, .058, .150)], shell, segments=64, capped=False)
    elliptical_loft(group, "Recessed oval outlet", [(.091, .060, .149), (.091, .060, .153)],
                    "Intake cavity", segments=48)
    for y in (-.043, -.029, -.015, 0, .015, .029, .043):
        width = .176 * math.sqrt(1 - (y / .059) ** 2)
        drafts.box(group, "Recessed outlet vane", (0, y, .158), (width, .007, .012), grille, .0015)
    drafts.box(group, "Oval control light", (0, -.089, .151),
               (.033, .007, .005), "Cool pilot", .002, rotation=(math.radians(-35), 0, 0))


def wide_filter_cabinet(group):
    shell, trim = "Commercial cabinet shell", "Commercial cabinet trim"
    box = drafts.box
    for x in (-.275, .275):
        box(group, "Rubber-lined equipment skid", (x, 0, .030), (.085, .392, .060), "Rubber foot", .009)
    box(group, "Pressed base tray", (0, 0, .083), (.693, .415, .072), trim, .010)
    box(group, "Wide filter cabinet", (0, 0, .358), (.715, .420, .530), shell, .021)
    box(group, "Folded top cover", (0, 0, .625), (.727, .434, .059), shell, .012)
    box(group, "Service fascia", (0, -.217, .540), (.667, .027, .077), trim, .008)
    for x in (-.172, .172):
        box(group, "Recessed cartridge bay", (x, -.216, .311), (.319, .018, .363), "Intake cavity", .010)
        for z in (.137, .485):
            box(group, "Cassette horizontal rail", (x, -.230, z), (.321, .023, .027), trim, .004)
        for edge in (-.151, .151):
            box(group, "Cassette upright rail", (x + edge, -.230, .311), (.025, .023, .344), trim, .004)
        for index in range(11):
            box(group, "Deep intake louver", (x, -.230, .175 + index * .026),
                (.275, .023, .012), "Woven intake", .0018, rotation=(.31, 0, 0))
        box(group, "Cassette latch recess", (x, -.233, .476), (.074, .020, .029), "Intake cavity", .005)
        box(group, "Cassette pull", (x, -.247, .476), (.055, .015, .012), "Brushed fastener", .003)

    for x in (-.094, -.037):
        elliptical_loft(group, "Differential filter gauge", circle(.022, (0, .008)), trim,
                        location=(x, -.230, .542), rotation=(math.pi / 2, 0, 0), segments=20)
        elliptical_loft(group, "Gauge dial face", circle(.016, (.008, .011)), "Brushed fastener",
                        location=(x, -.230, .542), rotation=(math.pi / 2, 0, 0), segments=20)
        box(group, "Gauge pointer", (x, -.242, .543), (.003, .004, .014), "Intake cavity", .001,
            rotation=(0, .63, 0))
    box(group, "Run indicator", (.151, -.231, .541), (.026, .010, .009), "Cool pilot", .003)
    box(group, "Recessed black rocker", (.240, -.232, .541), (.035, .012, .030), "Rubber foot", .004)
    box(group, "Upper outlet recess", (0, .045, .656), (.570, .230, .009), "Intake cavity", .011)
    for index in range(9):
        box(group, "Raised outlet blade", (0, -.051 + index * .024, .664),
            (.544, .010, .013), trim, .002)


def low_rolling_case(group):
    shell, trim = "Rolling scrubber shell", "Rolling scrubber trim"
    box = drafts.box
    for x in (-.262, .262):
        for y in (-.154, .154):
            box(group, "Swivel caster fork", (x, y, .068), (.057, .049, .066), trim, .006)
            elliptical_loft(group, "Rubber wheel", circle(.036, (-.016, .016)), "Rubber foot",
                            location=(x, y, .036), rotation=(0, math.pi / 2, 0), segments=20)
            elliptical_loft(group, "Caster hub", circle(.015, (-.020, .020)), "Brushed fastener",
                            location=(x, y, .036), rotation=(0, math.pi / 2, 0), segments=16)

    body = ((.580, -.185, .177, .059, .087), (.674, -.222, .208, .061, .118),
            (.707, -.226, .217, .056, .166), (.701, -.224, .211, .056, .312),
            (.666, -.209, .200, .054, .349), (.578, -.176, .178, .049, .372))
    drafts.loft(group, "Low molded transport shell", [drafts.ring(*part) for part in body], shell)
    rails = ((.701, -.226, .215, .055, .204), (.722, -.240, .231, .062, .211),
             (.722, -.240, .231, .062, .222), (.699, -.222, .213, .055, .229))
    drafts.loft(group, "Protective belt seam", [drafts.ring(*part) for part in rails],
                trim, cap_start=False, cap_end=False)
    for x in (-.267, .267):
        box(group, "Reinforced handle socket", (x, .042, .369), (.068, .079, .039), trim, .010)
        box(group, "Recessed case latch", (x, -.224, .289), (.058, .031, .050), trim, .005)
        box(group, "Stamped latch bail", (x, -.243, .292), (.037, .014, .021), "Brushed fastener", .003)
    drafts.tube(group, "Fixed carry handle",
                [(-.274, .044, .374), (-.250, .044, .413), (-.224, .044, .434),
                 (.224, .044, .434), (.250, .044, .413), (.274, .044, .374)],
                .012, trim, bevel_resolution=2)
    box(group, "Carry handle grip", (0, .044, .434), (.282, .041, .036), "Rubber foot", .008)

    intake = (-.055, -.223, .238)
    front = (math.pi / 2, 0, 0)
    elliptical_loft(group, "Round intake recess", circle(.115, (.008, .020)), "Intake cavity",
                    location=intake, rotation=front, segments=40)
    elliptical_loft(group, "Round intake bezel", [(.124, .124, .011), (.124, .124, .028),
                    (.116, .116, .033), (.111, .111, .023)],
                    trim, location=intake, rotation=front, segments=40, capped=False)
    for radius in (.024, .046, .071, .096):
        points = [(-.055 + radius * math.cos(i * math.tau / 36), -.248,
                   .238 + radius * math.sin(i * math.tau / 36)) for i in range(37)]
        drafts.tube(group, "Heavy concentric intake guard", points, .003, trim)
    for i in range(8):
        angle = i * math.tau / 8
        drafts.tube(group, "Radial guard brace", [(-.055, -.250, .238),
                    (-.055 + .109 * math.cos(angle), -.250, .238 + .109 * math.sin(angle))], .003, trim)
    box(group, "Electrical control insert", (.179, -.221, .242), (.140, .037, .159), trim, .012)
    box(group, "Filter check light", (.152, -.242, .278), (.026, .007, .010), "Cool pilot", .003)
    box(group, "Recessed selector switch", (.206, -.243, .251), (.031, .012, .030), "Rubber foot", .004)
    box(group, "Back outlet frame", (0, .213, .231), (.469, .032, .190), trim, .011)
    for index in range(7):
        box(group, "Back outlet louver", (0, .232, .160 + index * .023),
            (.427, .009, .012), "Intake cavity", .0014)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    drafts.PALETTE = PALETTE
    drafts.create_palette()
    paint = {"Purifier cabinet": "FF0000", "Cabinet trim": "00FF00",
             "Console shell": "FF0000", "Console trim": "00FF00",
             "Drum shell": "FF0000", "Drum grille": "00FF00",
             "Pebble shell": "FF0000", "Pebble grille": "00FF00",
             "Commercial cabinet shell": "FF0000", "Commercial cabinet trim": "00FF00",
             "Rolling scrubber shell": "FF0000", "Rolling scrubber trim": "00FF00"}
    drafts.write_palette(PACKAGE / "Textures/PurifierPaint.png",
                         (paint.get(name, swatch[0]) for name, swatch in PALETTE.items()))
    drafts.write_palette(PACKAGE / "Textures/PurifierExtra.png",
                         ("1EFF00" if name in ("Power pilot", "Cool pilot") else "4200FF" if name in paint else "1E0000"
                          for name in PALETTE))

    styles = (
        ("Filter Cabinet", "Filter_Cabinet", filter_cabinet, .480, 1.13, (1.45, -4.0, 1.78)),
        ("Low Console", "Low_Console_Purifier", low_console, .091, .45, (1.52, -4.0, 2.12)),
        ("Drum Purifier", "Drum_Purifier", drum_purifier, .470, 1.12, (1.58, -4.0, 1.82)),
        ("Pebble Purifier", "Pebble_Purifier", pebble_purifier, .087, .445, (1.50, -4.0, 2.35)),
        ("Wide Filter Cabinet", "Wide_Filter_Cabinet", wide_filter_cabinet, .335, .95, (1.50, -4.0, 1.83)),
        ("Low Rolling Case", "Low_Rolling_Case", low_rolling_case, .226, .92, (1.75, -4.0, 2.30)),
    )
    with TemporaryDirectory(prefix="siee-purifiers-") as scratch:
        drafts.EXPORTS = Path(scratch)
        for title, asset, model, height, width, view in styles:
            scene, group = drafts.create_asset(title, asset, model)
            drafts.export_asset(scene, group, asset)
            mesh = drafts.EXPORTS / f"{asset}.obj"
            (PACKAGE / "Models" / mesh.name).write_text(game_obj(mesh), encoding="utf-8")
            drafts.studio(scene, (0, 0, height), view, width, (256, 256))
            scene.render.film_transparent = True
            scene.render.image_settings.color_mode = "RGBA"
            for fixture in scene.collection.children[scene.name + " lighting"].objects:
                if fixture.type == "MESH":
                    fixture.hide_render = True
            scene.render.filepath = str(PACKAGE / "Icons" / f"{asset}.png")
            bpy.ops.render.render(write_still=True, scene=scene.name)
            scene.render.filepath = f"//../Furniture/Enterprise Edition Temperature/Icons/{asset}.png"

    bpy.context.window.scene = bpy.data.scenes[styles[0][0]]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Air Purifier Drafts.blend"))


if __name__ == "__main__":
    build()
