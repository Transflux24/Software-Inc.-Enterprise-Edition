"""Build standalone desk clutter meshes and catalog icons with Blender 4.2."""

from math import cos, pi, sin
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy


SOURCE = Path(__file__).resolve().parent
sys.path.insert(0, str(SOURCE))
sys.dont_write_bytecode = True

import build_office_drafts as drafts
from sync_furniture_meshes import PACKAGE, game_obj


def circular_wire(group, name, center, radius, thickness, material, plane="xy"):
    x, y, z = center
    angles = [i * 2 * pi / 24 for i in range(25)]
    if plane == "xy":
        points = [(x + radius * cos(a), y + radius * sin(a), z) for a in angles]
    else:
        points = [(x + radius * cos(a), y, z + radius * sin(a)) for a in angles]
    drafts.tube(group, name, points, thickness, material)


def mesh_pen_cup(group):
    wire = "Wire steel"
    drafts.disc(group, "Solid cup base", (0, 0, .005), .045, .010, "Graphite detail", sides=24)
    for i in range(7):
        z = .014 + .012 * i
        circular_wire(group, "Welded mesh horizontal", (0, 0, z), .044 + z * .068, .00115, wire)
    for i in range(24):
        angle = i * 2 * pi / 24
        drafts.tube(group, "Welded mesh upright", [(.044 * cos(angle), .044 * sin(angle), .009),
                                                  (.050 * cos(angle), .050 * sin(angle), .091)],
                    .0013, wire)
    circular_wire(group, "Rolled top rim", (0, 0, .091), .050, .0032, wire)
    circular_wire(group, "Rolled bottom rim", (0, 0, .009), .044, .0026, wire)
    drafts.tube(group, "Yellow pencil", [(-.019, -.020, .013), (-.036, -.026, .135)],
                .0042, "Muted ochre", 1)
    drafts.tube(group, "Pencil eraser", [(-.036, -.026, .134), (-.037, -.026, .143)],
                .0043, "Muted red control", 1)
    drafts.tube(group, "Blue ballpoint", [(.004, -.014, .013), (.016, -.031, .125)],
                .0049, "Workstation keys", 1)
    drafts.tube(group, "Black fineliner", [(-.010, .015, .013), (-.019, .026, .117)],
                .0054, "Graphite detail", 1)
    drafts.tube(group, "Steel scissors", [(0, .016, .025), (.012, .019, .118)],
                .0044, "Fixed silver", 1)
    circular_wire(group, "Small scissor handle", (.004, .019, .130), .011, .0037,
                  "Muted red control", plane="xz")
    circular_wire(group, "Large scissor handle", (.029, .019, .135), .012, .004,
                  "Muted red control", plane="xz")


def spiral_notepad(group):
    box = drafts.box
    box(group, "Cardboard back", (0, 0, .002), (.130, .182, .004), "Navy plastic", .002)
    box(group, "Paper stack", (0, -.003, .008), (.123, .171, .009), "Paper", .002)
    box(group, "Lifted sheet corner", (.047, -.075, .013), (.021, .020, .002), "Paper", .001,
        rotation=(-.10, .08, 0))
    for i in range(8):
        x = -.051 + .0145 * i
        angles = [i * 2 * pi / 14 for i in range(15)]
        drafts.tube(group, "Spiral wire", [(x, .079 + .0065 * cos(a), .010 + .0073 * sin(a))
                                         for a in angles], .00135, "Fixed silver")
    for i in range(8):
        y = .052 - i * .015
        box(group, "Page ruling", (0, y, .0127), (.108, .0008, .00035), "Workstation keys")
    for i, width in enumerate((.056, .081, .037)):
        box(group, "Handwritten notes", (-.047 + width / 2, .044 - i * .015, .0130),
            (width, .0021, .00045), "Paper ink")
    drafts.tube(group, "Ballpoint barrel", [(-.051, -.050, .0165), (.047, -.020, .0165)],
                .0038, "Graphite detail", 1)
    drafts.tube(group, "Steel ballpoint tip", [(-.059, -.052, .0165), (-.049, -.0494, .0165)],
                .0023, "Fixed silver", 1)
    drafts.tube(group, "Ballpoint cap", [(.027, -.026, .0165), (.053, -.0182, .0165)],
                .0045, "Workstation keys", 1)


def flip_phone_cradle(group):
    box = drafts.box
    part = drafts.framed_box
    box(group, "Weighted cradle base", (0, 0, .010), (.090, .107, .020), "Graphite plastic", .008)
    box(group, "Raised cradle pocket", (0, -.001, .023), (.070, .078, .017), "RGB case detail", .008)
    box(group, "Cradle status window", (.027, -.046, .019), (.009, .004, .004), "LCD olive", .001)
    keypad = ((0, -.018, .043), .26)
    part(group, "Clamshell lower housing", keypad, (0, 0, 0), (.052, .072, .015), "Silver plastic", .006)
    part(group, "Dark keypad surround", keypad, (0, 0, .008), (.044, .062, .002), "RGB case detail", .004)
    for row in range(4):
        for column in range(3):
            part(group, "Raised number key", keypad, ((column - 1) * .012, -.023 + row * .010, .010),
                 (.009, .0065, .0017), "Fixed silver", .0016)
    part(group, "Navigation pad", keypad, (0, .023, .010), (.017, .010, .0024), "Light silver", .003)
    box(group, "Exposed hinge barrel", (0, .017, .057), (.052, .014, .013), "Graphite plastic", .005)
    screen = ((0, .031, .090), 1.18)
    part(group, "Clamshell upper housing", screen, (0, 0, 0), (.052, .069, .013), "Silver plastic", .005)
    part(group, "Screen bezel", screen, (0, -.001, .007), (.044, .052, .002), "RGB case detail", .003)
    part(group, "Inset LCD rectangle", screen, (0, -.003, .0083), (.037, .039, .001), "Showcase glass", .002)
    part(group, "Earpiece slit", screen, (0, .028, .0072), (.016, .003, .0012), "Graphite detail", .0008)


def tablet_folio(group):
    box = drafts.box
    part = drafts.framed_box
    cover = "Navy plastic"
    box(group, "Folio base panel", (0, 0, .004), (.232, .166, .008), cover, .007)
    for y in (-.049, -.022):
        box(group, "Fold line", (0, y, .008), (.213, .0018, .001), "Graphite detail")
    profile = ((-.016, .010), (.030, .097), (.073, .013), (.068, .009))
    vertices = [(x, y, z) for x in (-.107, .107) for y, z in profile]
    drafts.mesh_object(group, "Folded triangular folio stand", vertices,
                       [(0, 1, 2, 3), (7, 6, 5, 4), (4, 5, 1, 0),
                        (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3)], cover)
    frame = ((0, .020, .072), .99)
    part(group, "Raised folio back", frame, (0, 0, -.007), (.230, .149, .009), cover, .006)
    part(group, "Tablet shell", frame, (0, 0, 0), (.221, .140, .009), "Fixed silver", .0045)
    part(group, "Dark screen bezel", frame, (0, 0, .0044), (.216, .135, .002), "RGB case detail", .004)
    part(group, "Matte glass", frame, (0, -.001, .0055), (.200, .120, .001), "Showcase glass", .003)
    part(group, "Front camera", frame, (0, .063, .0057), (.004, .003, .001), "Black rubber", .001)
    box(group, "Folio front stop", (0, -.026, .013), (.218, .011, .012), cover, .003)


def ceramic_pencil_cup(group):
    # The ribs run up the glazed outer wall and stop below the smooth rim.
    rings = []
    for radius, height, relief in ((.037, 0, 0), (.039, .007, 0),
                                   (.043, .013, .0026), (.047, .077, .0026),
                                   (.048, .086, 0), (.042, .086, 0),
                                   (.038, .016, 0)):
        ring = []
        for i in range(72):
            angle = i * 2 * pi / 72
            rounded_rib = (1 + cos(18 * angle)) / 2
            r = radius - relief * (1 - rounded_rib)
            ring.append((r * cos(angle), r * sin(angle), height))
        rings.append(ring)
    drafts.loft(group, "Fluted ceramic cup", rings, "Sage plastic")
    circular_wire(group, "Rounded glazed lip", (0, 0, .0855), .045, .0027, "Sage plastic")

    for x, y, end_x, end_y, z, color in (
        (-.017, -.010, -.028, -.020, .147, "Muted ochre"),
        (.006, -.013, .010, -.028, .127, "Ivory dial"),
        (.015, .015, .027, .024, .137, "Muted red control"),
    ):
        drafts.tube(group, "Wooden pencil", [(x, y, .015), (end_x, end_y, z - .009)], .004, color, 1)
        drafts.tube(group, "Eraser ferrule", [(end_x, end_y, z - .009), (end_x, end_y, z - .005)],
                    .0042, "Fixed silver", 1)
        drafts.tube(group, "Pencil eraser", [(end_x, end_y, z - .005), (end_x, end_y, z)],
                    .004, "Muted red control", 1)


def yellow_legal_pad(group):
    box = drafts.box
    box(group, "Stiff backing", (0, 0, .002), (.137, .188, .004), "Fixed tobacco", .0015)
    box(group, "Yellow paper stack", (0, -.003, .0067), (.133, .180, .008), "Warm ivory", .001)
    box(group, "Glued head binding", (0, .086, .009), (.137, .016, .014), "Fixed tobacco", .002)
    box(group, "Top sheet", (0, -.009, .0112), (.131, .163, .001), "Warm ivory", .0005)
    for i in range(10):
        box(group, "Blue horizontal rule", (0, .058 - i * .014, .0118),
            (.124, .0009, .0003), "Workstation keys")
    for x in (-.046, -.043):
        box(group, "Red margin line", (x, -.009, .0120), (.001, .157, .0003), "Muted red control")
    for i, width in enumerate((.048, .070, .036, .061)):
        box(group, "Pencil note", (-.039 + width / 2, .052 - i * .014, .0121),
            (width, .0015, .00045), "Paper ink")

    profile = ((.053, -.081, .0116), (.058, -.087, .014), (.065, -.091, .020),
               (.065, -.074, .0117))
    drafts.loft(group, "Curl at lifted paper corner", [
        [(x, y, z - .0007) for x, y, z in profile], profile,
    ], "Warm ivory")


def brick_phone_stand(group):
    box = drafts.box
    part = drafts.framed_box
    box(group, "Weighted charging stand", (0, 0, .009), (.096, .112, .018), "Graphite plastic", .006)
    box(group, "Molded handset pocket", (0, .001, .023), (.072, .076, .021), "Graphite plastic", .006)
    box(group, "Charging status window", (.024, -.048, .016), (.010, .003, .004), "LCD olive", .001)
    frame = ((0, .005, .099), -.16)
    part(group, "Thick molded handset", frame, (0, 0, 0), (.053, .043, .160), "Charcoal metal", .005)
    part(group, "Battery block", frame, (0, .024, -.014), (.047, .014, .105), "Graphite detail", .005)
    part(group, "Recessed control panel", frame, (0, -.022, -.013), (.045, .003, .104), "RGB case detail", .002)
    part(group, "Olive LCD", frame, (0, -.024, .028), (.035, .002, .023), "LCD olive", .002)
    part(group, "LCD indicator row", frame, (0, -.0252, .028), (.023, .0006, .0028), "Olive display ink")
    for row in range(4):
        for column in range(3):
            part(group, "Raised dial key", frame, ((column - 1) * .012, -.025, -.051 + row * .012),
                 (.008, .003, .007), "Fixed silver", .0013)
    for z in (.052, .057, .062):
        part(group, "Earpiece slit", frame, (0, -.022, z), (.021, .0014, .0018), "Black rubber")
    part(group, "Antenna collar", frame, (.014, .001, .081), (.014, .015, .013), "Graphite detail", .003)
    part(group, "Rubber aerial", frame, (.014, .001, .109), (.009, .010, .051), "Black rubber", .004)


def pen_pda(group):
    box = drafts.box
    part = drafts.framed_box
    body = ((-.009, 0, .014), .08)
    part(group, "Rounded handheld body", body, (0, 0, 0), (.084, .133, .017), "90s beige", .006)
    part(group, "Inset screen surround", body, (0, .012, .009), (.072, .092, .003), "Graphite plastic", .005)
    part(group, "Recessed monochrome display", body, (0, .011, .0106), (.061, .079, .001), "LCD olive", .003)
    for i, width in enumerate((.042, .031, .047)):
        part(group, "Static display markings", body, (-.024 + width / 2, .037 - i * .014, .0113),
             (width, .0021, .00035), "Olive display ink")
    for x in (-.020, -.007, .007, .020):
        part(group, "Application button", body, (x, -.047, .010), (.008, .011, .003), "Fixed silver", .002)
    for y in (-.034, .029):
        box(group, "Stylus retaining loop", (.039, y, .011), (.021, .011, .016), "90s beige", .003)
    drafts.tube(group, "Removable stylus", [(.046, -.053, .014), (.046, .049, .014)],
                .0039, "Graphite detail", 1)
    drafts.tube(group, "Stylus tip", [(.046, -.059, .014), (.046, -.053, .014)],
                .0018, "Fixed silver", 1)


def stationery_caddy(group):
    box = drafts.box
    shell = "Sage plastic"
    box(group, "Molded caddy base", (0, 0, .006), (.146, .106, .012), shell, .005)
    for x in (-.068, .068):
        box(group, "Side wall", (x, 0, .023), (.010, .100, .033), shell, .004)
    for y in (-.048, .048):
        box(group, "End wall", (0, y, .023), (.128, .010, .033), shell, .004)
    box(group, "Lengthwise divider", (0, .008, .021), (.126, .008, .027), shell, .003)
    box(group, "Small-bin divider", (.021, .028, .021), (.007, .036, .027), shell, .002)
    box(group, "Pen tray liner", (0, -.022, .012), (.125, .043, .002), "Sage shadow", .003)
    for y, color in ((-.030, "Graphite detail"), (-.017, "Muted ochre")):
        drafts.tube(group, "Pen barrel", [(-.055, y, .017), (.052, y, .017)], .0042, color, 1)
        drafts.tube(group, "Pen point", [(-.061, y, .017), (-.054, y, .017)], .0022, "Fixed silver", 1)
    box(group, "Mini binder clip", (-.026, .026, .018), (.023, .014, .015), "Graphite detail", .002)
    for side in (-1, 1):
        y = .026 + .004 * side
        drafts.tube(group, "Binder-clip handle", [(-.036, y, .023), (-.032, y, .031),
                                                 (-.020, y, .031), (-.016, y, .023)],
                    .0013, "Fixed silver")
    for x, y in ((.038, .023), (.050, .031)):
        drafts.tube(group, "Paper clip", [(x, y - .006, .014), (x + .011, y - .006, .014),
                                         (x + .014, y - .002, .014), (x + .011, y + .003, .014),
                                         (x, y + .003, .014), (x - .002, y, .014),
                                         (x + .008, y, .014)], .0010, "Fixed silver")


def planner_with_sticky_notes(group):
    box = drafts.box
    cover = "Navy plastic"
    box(group, "Linen back cover", (-.032, 0, .002), (.120, .149, .004), cover, .003)
    box(group, "Closed page block", (-.029, 0, .010), (.110, .141, .013), "Paper", .003)
    box(group, "Linen front cover", (-.032, 0, .019), (.120, .149, .005), cover, .003)
    box(group, "Rounded bound spine", (-.088, 0, .011), (.010, .144, .022), cover, .004)
    box(group, "Elastic closure band", (.009, 0, .022), (.010, .149, .002), "Graphite detail", .001)
    box(group, "Blank cover label", (-.048, .037, .022), (.049, .020, .0015), "Paper", .002)
    box(group, "Cloth ribbon bookmark", (-.043, -.076, .003), (.008, .020, .002), "Muted red control")
    box(group, "Sticky-note stack", (.062, -.009, .005), (.058, .058, .010), "Muted ochre", .0015)
    box(group, "Top sticky note", (.062, -.009, .0104), (.057, .057, .001), "Ivory dial", .001)
    box(group, "Peeled sticky edge", (.070, -.034, .012), (.037, .009, .0014), "Ivory dial", .001,
        rotation=(-.25, .01, 0))


def candy_bar_phone(group):
    box = drafts.box
    box(group, "Rounded candy-bar handset", (0, -.004, .010), (.049, .111, .020), "Navy plastic", .008)
    box(group, "Molded silver faceplate", (0, -.004, .019), (.042, .100, .007), "Fixed silver", .006)
    box(group, "Recessed screen well", (0, .018, .022), (.035, .026, .002), "Graphite detail", .003)
    box(group, "Monochrome LCD", (0, .018, .0233), (.030, .021, .001), "LCD olive", .002)
    box(group, "LCD markings", (-.002, .017, .024), (.021, .0023, .0004), "Olive display ink")
    box(group, "Earpiece", (0, .037, .0229), (.020, .002, .0014), "Graphite detail", .0007)
    box(group, "Navigation rocker", (0, .001, .0229), (.018, .007, .0026), "Graphite detail", .0025)
    for row in range(4):
        for col in range(3):
            box(group, "Separated dial key", ((col - 1) * .011, -.010 - row * .009, .023),
                (.008, .0055, .0025), "Dark tobacco", .0014)
    box(group, "Antenna collar", (.015, .051, .011), (.012, .013, .012), "Graphite detail", .0035)
    box(group, "Stub antenna", (.015, .062, .011), (.008, .016, .009), "Black rubber", .0034)


def early_tablet_case(group):
    box = drafts.box
    part = drafts.framed_box
    cover = "Bench frame"
    box(group, "Back of folding case", (.039, 0, .0035), (.126, .185, .007), cover, .006)
    box(group, "Open case flap", (-.055, 0, .0033), (.092, .184, .0066), cover, .005)
    box(group, "Soft book hinge", (-.019, 0, .0038), (.009, .175, .007), "Graphite detail", .003)
    for x in (-.075, -.049):
        box(group, "Lining seam", (x, 0, .0070), (.0016, .154, .0012), "Graphite detail")
    box(group, "Flap latch tab", (-.094, -.035, .005), (.024, .029, .010), cover, .003)
    box(group, "Button stud", (-.094, -.035, .0104), (.011, .011, .0024), "Fixed silver", .002)
    frame = ((.039, 0, .0165), .073)
    part(group, "Thick early tablet body", frame, (0, 0, 0), (.118, .176, .021), "90s beige", .008)
    part(group, "Broad screen recess", frame, (0, .008, .0103), (.099, .137, .003), "Graphite detail", .004)
    part(group, "Reflective inset display", frame, (0, .008, .0121), (.090, .126, .002), "Showcase glass", .0035)
    for x in (-.030, -.013, .013, .030):
        part(group, "Raised control key", frame, (x, -.073, .011), (.009, .007, .0025),
             "Fixed silver", .0018)
    part(group, "Central navigation key", frame, (0, -.073, .0109), (.011, .009, .0028),
         "Dark tobacco", .0025)


def smartphone_on_charging_puck(group):
    box = drafts.box
    puck = "Perforated aluminum"
    drafts.disc(group, "Rubber footing", (0, .013, .001), .046, .002, "Black rubber", sides=32)
    drafts.disc(group, "Charging puck shell", (0, .013, .0048), .049, .006, puck, sides=32)
    drafts.disc(group, "Inset charging face", (0, .013, .0081), .046, .0015, puck, sides=32)
    box(group, "Recessed charger port", (0, .061, .0048), (.011, .002, .003), "Graphite detail", .0012)
    box(group, "Slim handset frame", (0, 0, .0135), (.074, .146, .009), "Charcoal metal", .006)
    box(group, "Beveled glass surround", (0, 0, .0182), (.071, .142, .003), "RGB case detail", .005)
    box(group, "Dark glass display", (0, 0, .0198), (.066, .136, .001), "Graphite detail", .004)
    box(group, "Inset front camera", (0, .060, .0204), (.013, .004, .0008),
        "Black rubber", .0016)
    box(group, "Volume rocker", (-.037, .029, .014), (.003, .020, .003), "Fixed silver", .001)
    box(group, "Side button", (.037, .021, .014), (.003, .012, .003), "Fixed silver", .001)
    box(group, "Battery outline", (-.001, -.003, .0205), (.022, .011, .0007), "Fixed silver", .0016)
    box(group, "Battery terminal", (.011, -.003, .0205), (.003, .005, .0007), "Fixed silver", .0006)
    box(group, "Inset battery meter", (-.001, -.003, .0209), (.018, .007, .0005), "Black rubber", .001)
    box(group, "Static charge level", (-.004, -.003, .0212), (.010, .005, .0005), "Sage shadow", .0006)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    drafts.create_palette()
    models = (
        ("Mesh Pen Cup", mesh_pen_cup, (0, 0, .070), (.7, -2, 1.5), .180),
        ("Spiral Notepad", spiral_notepad, (0, 0, .007), (.40, -1.5, 2.2), .235),
        ("Flip Phone Cradle", flip_phone_cradle, (0, 0, .058), (.6, -2, 1.65), .171),
        ("Tablet Folio", tablet_folio, (0, 0, .058), (.84, -2, 1.65), .300),
        ("Ribbed Ceramic Pencil Cup", ceramic_pencil_cup, (0, 0, .070), (.7, -2, 1.5), .180),
        ("Yellow Legal Pad", yellow_legal_pad, (0, 0, .008), (.40, -1.5, 2.2), .242),
        ("Brick Phone Stand", brick_phone_stand, (0, 0, .112), (.75, -2, 1.45), .270),
        ("Pen PDA", pen_pda, (0, 0, .012), (.53, -1.5, 2.2), .190),
        ("Low Stationery Caddy", stationery_caddy, (0, 0, .016), (.65, -1.55, 1.9), .195),
        ("Planner with Sticky Notes", planner_with_sticky_notes, (0, 0, .012), (.43, -1.65, 2.5), .253),
        ("Candy-Bar Phone", candy_bar_phone, (0, .004, .011), (.58, -1.55, 2.2), .174),
        ("Early Tablet in Folding Case", early_tablet_case, (0, 0, .015), (.65, -1.7, 2.2), .298),
        ("Smartphone on Charging Puck", smartphone_on_charging_puck, (0, 0, .011), (.60, -1.55, 1.6), .183),
    )
    with TemporaryDirectory(prefix="siee-desk-clutter-") as directory:
        drafts.EXPORTS = Path(directory)
        for title, model, center, view, width in models:
            filename = title.replace("-", " ").replace(" ", "_")
            scene, group = drafts.create_asset(title, filename, model)
            drafts.export_asset(scene, group, filename)
            mesh = drafts.EXPORTS / (filename + ".obj")
            (PACKAGE / "Models" / mesh.name).write_text(game_obj(mesh), encoding="utf-8")

            drafts.studio(scene, center, view, width, (128, 128))
            scene.render.film_transparent = True
            scene.render.image_settings.color_mode = "RGBA"
            for fixture in scene.collection.children[scene.name + " lighting"].objects:
                if fixture.type == "MESH":
                    fixture.hide_render = True
            icon = filename + ".png"
            scene.render.filepath = str(PACKAGE / "Icons" / icon)
            bpy.ops.render.render(write_still=True, scene=scene.name)
            scene.render.filepath = "//../Furniture/Enterprise Edition Office/Icons/" + icon

        bpy.context.window.scene = bpy.data.scenes["Smartphone on Charging Puck"]
        bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Office Desk Clutter Drafts.blend"))


if __name__ == "__main__":
    build()
