"""Build the artist workstation meshes and catalog icons with Blender 4.2."""

from math import cos, pi, sin
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy

SOURCE = Path(__file__).resolve().parent
sys.path.insert(0, str(SOURCE))
sys.dont_write_bytecode = True

import build_office_drafts as drafts
from sync_furniture_meshes import CREATIVE, asset_path, game_obj, relative_icon, resize_texture


def piano_keys(group, white_keys, *, center_x=0, center_y=-.193, pitch=.0226, depth=.291, first_note=0):
    for index in range(white_keys):
        x = center_x + (index - (white_keys - 1) / 2) * pitch
        drafts.box(group, "Ivory key", (x, center_y, .041), (pitch - .0013, depth, .016),
                   "Frosted ivory", .002)
        if index < white_keys - 1 and (index + first_note) % 7 in (0, 1, 3, 4, 5):
            drafts.box(group, "Raised black key", (x + pitch / 2, center_y + .076 * depth / .291, .052),
                       (.0124, .146 * depth / .291, .018), "Black rubber", .002)


def compact_synth(group):
    box = drafts.box
    box(group, "Low charcoal chassis", (0, -.137, .017), (.811, .456, .034), "RGB case", .010)
    box(group, "Recessed keybed", (0, -.194, .033), (.674, .329, .012), "Black rubber", .003)
    box(group, "Rear control panel", (0, .029, .038), (.805, .126, .041),
        "RGB trim", .008, rotation=(.12, 0, 0))
    for x in (-.364, .364):
        box(group, "Rolled case end", (x, -.198, .032), (.072, .335, .047), "RGB case", .008)
    box(group, "Front key rail", (0, -.352, .024), (.679, .027, .029), "RGB case", .004)

    piano_keys(group, 29)

    for x in (-.380, -.350):
        box(group, "Wheel recess", (x, -.180, .057), (.025, .072, .004), "Black rubber", .003)
        wheel = drafts.disc(group, "Pitch or modulation wheel", (x, -.180, .052),
                           .025, .016, "Fixed silver", sides=14)
        wheel.rotation_euler.y = pi / 2
    box(group, "Display bezel", (-.093, .028, .064), (.144, .066, .011), "Black rubber", .004)
    box(group, "Olive patch display", (-.093, .029, .070), (.123, .046, .004), "LCD olive", .002)
    for x, width in ((-.131, .027), (-.095, .031), (-.054, .031)):
        box(group, "Patch display glyphs", (x, .029, .073), (width, .007, .0015), "Olive display ink")
    for x in (-.282, -.230, -.178):
        drafts.disc(group, "Rotary control", (x, .031, .066), .015, .020, "Graphite detail")
        box(group, "Knob index", (x, .026, .077), (.003, .009, .002), "Light silver")
    for row in range(2):
        for index in range(6):
            color = "Muted red control" if index == 0 else "Fixed silver"
            box(group, "Patch button", (.055 + index * .045, .010 + row * .039, .065 + row * .004),
                (.031, .022, .009), color, .002)

    box(group, "CRT rubber feet", (0, .227, .009), (.259, .209, .018), "Black rubber", .006)
    box(group, "CRT low plinth", (0, .228, .028), (.277, .222, .029), "Fixed tobacco", .008)
    drafts.loft(group, "Tapered beige CRT cabinet", [
        drafts.ring(.322, .128, .356, .017, .041),
        drafts.ring(.351, .121, .374, .019, .060),
        drafts.ring(.349, .121, .370, .019, .273),
        drafts.ring(.320, .130, .351, .020, .300),
    ], "Ivory dial")
    box(group, "CRT frame", (0, .120, .174), (.344, .034, .225), "Ivory dial", .012)
    box(group, "Recessed CRT bezel", (0, .104, .181), (.300, .012, .187), "Dark tobacco", .007)
    drafts.curved_crt(group, ((0, .142, .178), 0), .280, .164, "CRT phosphor", (.30, .24),
                      face_bulge=.006)
    box(group, "CRT power switch", (.122, .101, .074), (.020, .008, .009), "Fixed tobacco", .002)
    for x in (-.075, -.052, -.029, -.006, .017):
        box(group, "CRT top vent", (x, .267, .300), (.010, .073, .003), "Fixed tobacco", .002)


def starter_drafting_kit(group):
    box = drafts.box
    x = -.515
    box(group, "Narrow oak tool tray", (x, -.026, .011), (.096, .501, .022), "Oak face", .006)
    box(group, "Inset tool liner", (x, -.026, .022), (.081, .477, .008), "Dull bronze", .004)
    for side in (-1, 1):
        box(group, "Raised tray rim", (x + side * .043, -.026, .025), (.007, .477, .013), "Oak edge", .002)
    drafts.disc(group, "Pencil tin", (x, .148, .064), .036, .079, "Fixed silver", sides=16)
    drafts.disc(group, "Dark tin opening", (x, .148, .104), .029, .004, "Black rubber", sides=16)
    for dx, dy, length, color in ((-.012, .009, .061, "Muted ochre"),
                                  (.011, -.011, .077, "Ivory dial"),
                                  (.010, .010, .055, "Muted red control")):
        box(group, "Upright pencil", (x + dx, .148 + dy, .103 + length / 2),
            (.009, .009, length), color, .001, rotation=(dy * 4, dx * 4, 0))
    box(group, "Squared ink bottle", (x, .036, .047), (.057, .060, .043), "Dark tobacco", .007)
    drafts.disc(group, "Ink bottle cap", (x, .036, .077), .021, .021, "Black rubber", sides=12)
    box(group, "Rubber eraser", (x, -.048, .035), (.043, .044, .017), "Muted red control", .005)
    box(group, "Spare pencil", (x + .012, -.158, .033), (.010, .143, .010), "Muted ochre", .002)
    box(group, "Graphite point", (x + .012, -.237, .033), (.006, .015, .006), "Paper ink", .001)
    box(group, "Spare brush handle", (x - .015, -.153, .033), (.009, .116, .010), "Ivory dial", .002)
    box(group, "Spare brush tip", (x - .015, -.222, .034), (.013, .025, .011), "Fixed tobacco", .002)


def spiral_sketchbook(group):
    box = drafts.box
    for side in (-1, 1):
        box(group, "Clothbound cover", (0, side * .047, .0025), (.088, .090, .005),
            "Navy plastic", .003)
        box(group, "Cut paper edges", (0, side * .047, .0075), (.082, .085, .006),
            "Tan keys", .002)
        box(group, "Blank drawing page", (0, side * .046, .0115), (.082, .084, .002),
            "Paper", .002)
    turns, steps = 7, 70
    wire = [(-.036 + .072 * i / steps,
             .007 * cos(2 * pi * turns * i / steps),
             .011 + .007 * sin(2 * pi * turns * i / steps)) for i in range(steps + 1)]
    drafts.tube(group, "Continuous dark wire binding", wire, .0015, "Graphite detail", 1)
    drafts.tube(group, "Drawing pencil", [(-.028, -.061, .0155), (.025, -.016, .0155)],
                .0031, "Muted ochre", 1)
    drafts.tube(group, "Sharpened pencil tip", [(.025, -.016, .0155), (.030, -.012, .0155)],
                .0015, "Dark tobacco", 1)
    box(group, "Lifted page corner", (.032, .075, .013), (.014, .018, .0015), "Frosted ivory", .001,
        rotation=(.085, -.064, 0))


def drafting_board(group):
    angle = .245
    center_y, center_z = -.032, .083

    def point(x, y, z):
        return x, center_y + y * cos(angle) - z * sin(angle), center_z + y * sin(angle) + z * cos(angle)

    def on_board(name, position, dimensions, material, bevel=0):
        return drafts.box(group, name, point(*position), dimensions, material, bevel, rotation=(angle, 0, 0))

    for x in (-.385, .385):
        drafts.box(group, "Hinge foot", (x, -.193, .008), (.062, .198, .016), "Dull bronze", .005)
        drafts.beam(group, "Rear angle brace", (x, .081, .012), (x, .190, .133),
                    (.034, .030), "Dull bronze")
        hinge = drafts.disc(group, "Angle adjustment knob", (x * 1.15, -.206, .044),
                           .029, .018, "Fixed silver", sides=12)
        hinge.rotation_euler.y = pi / 2
    on_board("Tilting oak worktop", (0, 0, 0), (.880, .593, .021), "Oak face", .008)
    on_board("Inset drafting mat", (-.026, -.007, .011), (.752, .549, .008), "Sage shadow", .004)
    on_board("Stack of blank drawing sheets", (-.023, -.016, .017), (.591, .525, .005), "Paper", .002)
    for x in (-.274, .219):
        on_board("Masking tape corner", (x, .237, .022), (.071, .025, .003), "Sand plastic", .001)
    for x in (-.12, .08):
        on_board("Paper clip", (x, .232, .028), (.089, .036, .013), "Fixed silver", .003)
    on_board("T-square rule", (.289, -.017, .022), (.023, .491, .009), "Warm ivory", .002)
    on_board("T-square stock", (.343, -.239, .028), (.117, .033, .015), "Fixed tobacco", .003)
    on_board("Pencil ledge", (0, -.301, .006), (.873, .023, .016), "Oak edge", .004)
    on_board("Pencil shaft", (-.258, -.275, .022), (.112, .009, .009), "Muted ochre", .0015)
    on_board("Pencil tip", (-.195, -.275, .022), (.015, .006, .006), "Paper ink", .001)
    on_board("Eraser", (.220, -.275, .026), (.043, .022, .016), "Muted red control", .003)


def drafting_stand(group):
    box = drafts.box
    for x in (-.480, .480):
        box(group, "Steel floor runner", (x, 0, .021), (.083, .680, .042), "Bench frame", .008)
        box(group, "Height-adjustable leg", (x, .065, .321), (.073, .076, .577), "Bench frame", .006)
        box(group, "Leg telescoping sleeve", (x, .065, .493), (.091, .094, .185), "Dull bronze", .006)
        box(group, "Worktop support arm", (x, -.018, .580), (.082, .641, .047), "Bench frame", .006)
    box(group, "Rear crossmember", (0, .205, .414), (.994, .053, .063), "Bench frame", .005)
    drafts.beam(group, "Rear diagonal brace", (-.469, .176, .180), (.469, .176, .406),
                (.033, .028), "Dull bronze")
    box(group, "Oak support shelf", (0, 0, .617), (1.147, .719, .046), "Oak face", .009)
    box(group, "Side drawing-supply tray", (.513, -.135, .652), (.103, .260, .024), "Oak laminate", .006)
    for y in (-.257, -.013):
        box(group, "Tray edge", (.513, y, .672), (.104, .015, .029), "Oak edge", .004)


def studio_music_workstation(group):
    box = drafts.box
    drafts.loft(group, "Wide graphite chassis", [
        drafts.ring(1.040, -.367, .234, .025, .000),
        drafts.ring(1.104, -.369, .238, .032, .018),
        drafts.ring(1.104, -.366, .238, .032, .040),
        drafts.ring(1.066, -.355, .231, .032, .056),
    ], "Charcoal metal", cap_end=False)
    box(group, "Recessed keybed", (0, -.203, .032), (.832, .310, .011), "Black rubber", .003)
    box(group, "Bottom chassis cover", (0, -.065, .018), (1.048, .557, .020), "Charcoal metal", .008)
    box(group, "Front key rail", (0, -.351, .025), (.849, .022, .029), "Graphite plastic", .004)
    for x in (-.481, .481):
        box(group, "Tapered side cheek", (x, -.185, .045), (.112, .335, .050), "Fixed silver", .011)
        box(group, "Dark cheek inset", (x, -.175, .071), (.075, .235, .009), "Graphite detail", .005)
    piano_keys(group, 36)
    box(group, "Pitch lever well", (-.480, -.229, .077), (.058, .087, .007), "Black rubber", .003)
    drafts.beam(group, "Pitch lever", (-.480, -.227, .077), (-.480, -.201, .100),
                (.009, .009), "Fixed silver")
    box(group, "Pitch lever cap", (-.480, -.202, .102), (.031, .022, .010), "Muted red control", .004)

    incline = .278

    def panel(name, position, dimensions, material, bevel=0):
        x, y, z = position
        return box(group, name, (x, .098 + y * cos(incline) - z * sin(incline),
                                 .087 + y * sin(incline) + z * cos(incline)),
                   dimensions, material, bevel, rotation=(incline, 0, 0))

    panel("Sloped mixing console", (0, 0, 0), (1.063, .249, .064), "Graphite plastic", .013)
    panel("Screen surround", (-.028, .035, .035), (.279, .126, .014), "Black rubber", .005)
    panel("Olive sequence display", (-.028, .037, .043), (.247, .103, .004), "LCD olive", .002)
    for index, length in enumerate((.060, .115, .084, .093)):
        panel("Sequence track", (-.112 + length / 2, .005 + index * .019, .0455),
              (length, .009, .0015), "Olive display ink")
    for x in (-.099, -.051, -.003, .045):
        panel("Soft key", (x, -.059, .037), (.034, .021, .009), "Fixed silver", .002)

    for index in range(6):
        x = -.466 + index * .048
        panel("Recessed fader track", (x, .010, .033), (.009, .147, .004), "Black rubber", .002)
        panel("Fader cap", (x, -.031 + (index * 5 % 7) * .012, .040),
              (.033, .022, .015), "Light silver", .003)
    for row in range(2):
        for index in range(4):
            color = "Muted red control" if (row, index) in ((0, 0), (1, 2)) else "Workstation keys"
            panel("Performance pad", (.215 + index * .072, -.032 + row * .073, .041),
                  (.056, .056, .013), color, .005)
    for x in (-.494, .494):
        panel("End cap badge", (x, .103, .030), (.052, .014, .005), "Fixed silver", .001)

    box(group, "CRT swivel base", (0, .313, .017), (.317, .134, .034), "90s dark detail", .013)
    box(group, "CRT pedestal", (0, .298, .105), (.174, .086, .167), "90s dark detail", .011)
    drafts.loft(group, "Rounded CRT cabinet", [
        drafts.ring(.357, .183, .359, .022, .178),
        drafts.ring(.397, .166, .379, .028, .197),
        drafts.ring(.397, .166, .373, .029, .407),
        drafts.ring(.360, .177, .352, .025, .445),
    ], "90s keys")
    box(group, "CRT face frame", (0, .166, .313), (.388, .033, .260), "90s keys", .014)
    box(group, "CRT inset surround", (0, .156, .325), (.343, .013, .245), "90s dark detail", .009)
    drafts.curved_crt(group, ((0, .193, .322), 0), .317, .224, "Studio sequencer display",
                      (.27, .20), face_bulge=.008)
    box(group, "CRT power switch", (.137, .148, .198), (.031, .009, .012), "Fixed silver", .004)
    for x in (-.090, -.065, -.040, -.015, .010, .035, .060, .085):
        box(group, "Top cooling vent", (x, .266, .445), (.008, .058, .002), "90s dark detail", .002)


def create_studio_sequencer(path):
    blocks = [
        (0, 0, 256, 12, "384968"), (8, 4, 88, 3, "B5BFCE"),
        (0, 12, 256, 13, "B1ADA5"), (0, 25, 256, 15, "777B83"),
        (0, 40, 256, 13, "A5A4A0"), (0, 53, 256, 1, "4D535E"),
        (0, 54, 59, 112, "898B8C"), (58, 54, 2, 112, "494E5A"),
        (0, 166, 256, 26, "A5A4A0"), (0, 166, 256, 2, "5B616C"),
        (160, 28, 42, 9, "2F343F"), (165, 31, 30, 3, "A3C8B7"),
    ]
    for left, width in ((6, 15), (28, 18), (53, 19), (79, 13), (100, 15)):
        blocks.append((left, 17, width, 2, "545460"))
    for index in range(6):
        left = 8 + index * 17
        blocks.extend(((left, 28, 13, 9, "AEB1B3"), (left + 3, 31, 7, 3, "454B57")))
    for left in range(65, 256, 29):
        blocks.extend(((left, 48, 1, 118, "485567"), (left + 2, 44, 7, 2, "5C6068")))

    tracks = (
        ("668C8A", ((66, 55), (124, 55), (182, 55))),
        ("788FB0", ((66, 27), (95, 27), (124, 56), (182, 27), (211, 27))),
        ("9A8298", ((95, 55), (152, 27), (182, 55))),
        ("A18D6C", ((66, 55), (124, 27), (152, 27))),
        ("749493", ((66, 26), (139, 41), (196, 42))),
        ("808FB1", ((109, 40), (182, 55))),
    )
    for index, (color, clips) in enumerate(tracks):
        top = 55 + index * 18
        blocks.extend(((0, top + 16, 256, 1, "505965"), (6, top + 4, 5, 5, color),
                       (16, top + 4, 27 - index % 3 * 4, 2, "C1BDB5"),
                       (16, top + 8, 18, 2, "5A616A"), (47, top + 5, 6, 5, "626872")))
        for left, width in clips:
            blocks.append((left, top + 2, width, 12, color))
            for mark in range(4, width - 4, 5):
                blocks.append((left + mark, top + 5 + (mark + index) % 5, 2, 2, "424E62"))
    blocks.extend(((152, 51, 1, 115, "C9B480"), (10, 178, 89, 2, "666971"),
                   (182, 175, 62, 9, "555E66"), (184, 177, 41, 2, "83A395"),
                   (184, 181, 49, 2, "83A395")))
    drafts.create_screen_material(path, "Studio sequencer display", "303949", blocks, width=256, height=192)


def nearfield_monitor_speaker(group):
    box = drafts.box
    drafts.loft(group, "Beveled charcoal cabinet", [
        drafts.ring(.132, -.061, .061, .009, .005),
        drafts.ring(.153, -.063, .064, .012, .014),
        drafts.ring(.153, -.063, .064, .012, .213),
        drafts.ring(.137, -.055, .059, .010, .232),
    ], "Charcoal metal")
    box(group, "Inset front baffle", (0, -.062, .121), (.134, .011, .199), "Graphite plastic", .009)
    for name, height, radius, depth, y, material in (
        ("Woofer mounting ring", .086, .056, .006, -.068, "Graphite detail"),
        ("Woofer rubber surround", .086, .047, .007, -.071, "Black rubber"),
        ("Gray woofer cone", .086, .039, .003, -.074, "Workstation keys"),
        ("Woofer dust cap", .086, .017, .005, -.077, "Graphite detail"),
        ("Tweeter mount", .169, .025, .005, -.068, "Graphite detail"),
        ("Tweeter flange", .169, .019, .006, -.071, "Workstation keys"),
        ("Black tweeter dome", .169, .010, .006, -.073, "Black rubber"),
    ):
        drafts.disc(group, name, (0, y, height), radius, depth, material, angle=pi / 2, sides=20)
    box(group, "Bass port", (0, -.068, .203), (.040, .003, .009), "Black rubber", .003)
    box(group, "Small status indicator", (.053, -.069, .033), (.007, .004, .004), "Olive display ink", .001)
    for x in (-.045, .045):
        box(group, "Rubber foot", (x, 0, .004), (.027, .090, .008), "Black rubber", .004)


def desktop_patch_bay(group):
    box = drafts.box
    drafts.loft(group, "Sloped steel patch bay case", [
        drafts.ring(.203, -.058, .057, .009, .005),
        drafts.ring(.218, -.061, .062, .010, .017),
        drafts.ring(.218, -.061, .062, .010, .070),
        drafts.ring(.207, .015, .059, .009, .135),
    ], "Charcoal metal")
    for x in (-.071, .071):
        box(group, "Rubber isolation foot", (x, 0, .004), (.037, .084, .008), "Black rubber", .004)

    angle = .70
    face = ((0, -.014, .106), angle)
    drafts.framed_box(group, "Angled jack panel", face, (0, 0, .002),
                      (.203, .102, .010), "Graphite plastic", .005)
    drafts.framed_box(group, "Channel marking strip", face, (0, .036, .008),
                      (.173, .008, .002), "Fixed silver", .0015)

    def panel_point(x, y, z):
        return (x, -.014 + y * cos(angle) - z * sin(angle), .106 + y * sin(angle) + z * cos(angle))

    for i in range(8):
        x = (i - 3.5) * .023
        drafts.framed_box(group, "Channel index mark", face, (x, .036, .0095),
                          (.006, .004, .001), "Graphite detail")
        for y in (-.020, .013):
            drafts.disc(group, "Jack rim", panel_point(x, y, .009), .0070, .003,
                        "Light silver", angle=angle, sides=12)
            drafts.disc(group, "Recessed jack", panel_point(x, y, .011), .0046, .002,
                        "Black rubber", angle=angle, sides=12)

    for left, right, row, peak, material in (
        (-.0805, -.0115, -.020, .044, "Muted red control"),
        (.0115, .0805, .013, .049, "CRT inner shield"),
    ):
        for x in (left, right):
            drafts.disc(group, "Plug Barrel", panel_point(x, row, .017), .0059, .013,
                        material, angle=angle, sides=12)
        points = [panel_point(left + (right - left) * (1 - cos(pi * step / 12)) * .5,
                              row + .010 * sin(pi * step / 12),
                              .020 + (peak - .020) * sin(pi * step / 12)) for step in range(13)]
        drafts.tube(group, "Patch lead", points, .0032, material, 1)


def reference_card_stand(group):
    box = drafts.box
    box(group, "Weighted stand base", (0, 0, .007), (.087, .136, .014), "Charcoal metal", .006)
    angle = 1.15
    face = ((0, .007, .076), angle)
    drafts.framed_box(group, "Inclined card support", face, (0, 0, 0), (.086, .132, .009),
                      "Graphite plastic", .004)
    for x in (-.027, .027):
        drafts.beam(group, "Rear support strut", (x, .048, .012), (x, .036, .100),
                    (.014, .014), "Graphite detail")
    drafts.framed_box(group, "Rear blank card", face, (-.004, .016, .007), (.074, .105, .0025), "Frosted ivory", .003)
    drafts.framed_box(group, "Front blank card", face, (.005, -.009, .010), (.070, .102, .0025), "Paper", .003)
    drafts.framed_box(group, "Card retaining lip", face, (0, -.062, .015), (.086, .009, .024),
                      "Graphite detail", .003)
    drafts.framed_box(group, "Spring clip", face, (0, .051, .014), (.041, .016, .008),
                      "Fixed silver", .003)


def cel_animation_supply_kit(group):
    box = drafts.box
    x = -.517
    box(group, "Narrow molded organizer", (x, -.011, .013), (.104, .512, .026), "Sage plastic", .009)
    box(group, "Inset charcoal liner", (x, -.011, .025), (.087, .485, .009), "Graphite plastic", .005)
    for side in (-1, 1):
        box(group, "Molded tray lip", (x + side * .045, -.011, .033), (.009, .481, .015), "Sage shadow", .003)

    for y, color in ((.173, "Muted red control"), (.096, "Muted ochre"), (.019, "CRT inner shield")):
        drafts.disc(group, "Cel paint pot", (x, y, .055), .032, .052, "Frosted ivory", sides=16)
        drafts.disc(group, "Colored paint pot lid", (x, y, .085), .034, .015, color, sides=16)
    for index in range(3):
        box(group, "Blank exposure sheet", (x + .002 * index, -.171, .034 + index * .003),
            (.068, .136, .003), "Paper", .002, rotation=(0, 0, -.022 * index))
    box(group, "Exposure sheet clip", (x, -.110, .044), (.051, .020, .011), "Fixed silver", .003)
    box(group, "Brush handle", (x + .018, -.178, .047), (.009, .080, .008), "Muted red control", .002)
    box(group, "Brush ferrule", (x + .018, -.224, .047), (.010, .015, .009), "Fixed silver", .002)
    box(group, "Brush bristles", (x + .018, -.239, .047), (.012, .018, .007), "Fixed tobacco", .002)


def cel_animation_desk(group):
    box = drafts.box
    drafts.loft(group, "Low light table cabinet", [
        drafts.ring(.853, -.344, .299, .020, 0),
        drafts.ring(.914, -.356, .313, .031, .019),
        drafts.ring(.914, -.355, .313, .031, .034),
        drafts.ring(.882, -.347, .301, .025, .043),
    ], "Sage plastic")
    box(group, "Recessed platen gasket", (-.074, -.087, .039), (.731, .535, .014), "Dull bronze", .006)
    box(group, "Frosted pane frame", (-.074, -.087, .044), (.714, .517, .008), "Fixed silver", .004)
    pane = box(group, "Frosted blank cel on the lightbox", (-.074, -.086, .049),
               (.690, .500, .003), "Frosted ivory", .001)
    pane["export_part"] = "pane"
    for x, y, width, depth in (
        (-.074, -.332, .684, .002), (-.074, .160, .684, .002),
        (-.415, -.086, .002, .490), (.267, -.086, .002, .490),
    ):
        box(group, "Blank cel edge", (x, y, .051), (width, depth, .001), "Light silver")

    box(group, "Registration strip", (-.083, .181, .055), (.487, .045, .013), "Fixed silver", .004)
    drafts.disc(group, "Round center registration peg", (-.083, .177, .068),
                .010, .015, "Light silver", sides=12)
    for x in (-.235, .069):
        box(group, "Flat registration peg", (x, .177, .068), (.034, .012, .014), "Light silver", .002)
    for index in range(3):
        box(group, "Spare cel stack", (.366 + .003 * index, -.047, .055 + index * .005),
            (.128, .265, .005), "Paper" if index == 2 else "Frosted ivory", .002,
            rotation=(0, 0, -.055 + .030 * index))

    box(group, "Rear pencil tray bed", (.333, .224, .048), (.207, .085, .010), "Sage shadow", .003)
    for y in (.179, .266):
        box(group, "Pencil tray rail", (.333, y, .057), (.208, .014, .022), "Sage shadow", .003)
    box(group, "Animation pencil", (.307, .215, .060), (.106, .009, .009), "Muted ochre", .002)
    box(group, "Graphite point", (.366, .215, .060), (.012, .007, .007), "Paper ink", .001)
    box(group, "Pencil cup foot", (.391, .248, .046), (.075, .077, .014), "Sage shadow", .006)
    for x in (.356, .426):
        box(group, "Pencil cup sides", (x, .248, .085), (.009, .073, .073), "Sage shadow", .003)
    for y in (.213, .283):
        box(group, "Pencil cup ends", (.391, y, .085), (.070, .009, .073), "Sage shadow", .003)
    for x, y, height, color in ((.376, .248, .128, "Muted ochre"), (.400, .258, .153, "Muted red control")):
        box(group, "Upright drawing pencil", (x, y, height / 2 + .044), (.009, .009, height), color, .002)


def parallel_rule_drafting_board(group):
    box = drafts.box
    x = -.163
    chassis = drafts.loft(group, "Desk-mounted drafting table", [
        drafts.ring(.620, -.350, .166, .021, 0),
        drafts.ring(.645, -.357, .174, .025, .013),
        drafts.ring(.645, -.357, .174, .025, .033),
        drafts.ring(.630, -.349, .170, .020, .043),
    ], "Silver plastic")
    chassis.location.x = x
    box(group, "Inset olive drawing mat", (x, -.095, .044), (.592, .503, .010), "Sage plastic", .006)
    box(group, "Blank drawing sheet", (x + .031, -.104, .0485), (.502, .480, .003), "Paper", .001)
    for side in (x - .302, x + .302):
        box(group, "Full-length aluminum rule rail", (side, -.083, .046),
            (.029, .491, .019), "Fixed silver", .004)
        box(group, "Dark center rail groove", (side, -.083, .056), (.008, .477, .002), "Graphite detail")
        box(group, "Straightedge carriage", (side, .078, .060), (.041, .058, .025), "Graphite detail", .004)
    box(group, "Sliding parallel straightedge", (x, .079, .058), (.602, .033, .013), "Light silver", .003)
    box(group, "Straightedge alignment strip", (x, .065, .065), (.532, .004, .001), "Olive display ink")
    for index in range(17):
        tick_height = .008 if index % 4 == 0 else .004
        box(group, "Rule graduation", (x - .235 + index * .025, .073, .065), (.0018, tick_height, .001),
            "Graphite detail")
    for side in (x - .302, x + .302):
        drafts.disc(group, "Straightedge lock knob", (side, .077, .077),
                    .015, .017, "Fixed tobacco", sides=10)
    box(group, "Rear pencil trough", (x, .145, .047), (.388, .030, .008), "Sage shadow", .004)
    box(group, "Pencil tucked in trough", (x + .080, .149, .054), (.138, .009, .009), "Muted ochre", .001)
    box(group, "Graphite point", (x + .154, .149, .054), (.014, .005, .006), "Paper ink", .001)
    box(group, "Eraser in trough", (x - .091, .149, .058), (.043, .022, .015), "Muted red control", .002)


def compact_midi_keyboard(group):
    box = drafts.box
    shell = drafts.loft(group, "Compact silver MIDI housing", [
        drafts.ring(.576, -.363, -.055, .022, 0),
        drafts.ring(.604, -.369, -.049, .026, .013),
        drafts.ring(.604, -.367, -.049, .026, .032),
        drafts.ring(.582, -.357, -.055, .021, .039),
    ], "Silver plastic")
    shell.location.x = -.186
    box(group, "Dark front key well", (-.115, -.274, .035), (.462, .173, .009), "Black rubber", .003)
    piano_keys(group, 22, center_x=-.115, center_y=-.272, pitch=.0208, depth=.162)
    box(group, "Dark pad and knob panel", (-.186, -.119, .045), (.582, .123, .017),
        "Graphite plastic", .006)
    box(group, "Transport button recess", (-.099, -.119, .054), (.152, .063, .008), "Black rubber", .003)
    for x, color in ((-.147, "Pointing stick red"), (-.099, "Fixed silver"), (-.051, "Fixed silver")):
        box(group, "Transport button", (x, -.119, .062), (.030, .032, .012), color, .003)

    for row in range(2):
        for column in range(4):
            color = "Muted ochre" if column == 0 else "Workstation keys"
            box(group, "Square drum pad", (-.437 + column * .056, -.147 + row * .052, .067),
                (.046, .041, .020), color, .004)
    for x in (.004, .046, .088):
        drafts.disc(group, "Assignable encoder", (x, -.096, .068), .014, .025, "Fixed silver", sides=12)
        box(group, "Encoder position mark", (x, -.101, .082), (.0035, .009, .002), "Black rubber")
    box(group, "Octave select recess", (.050, -.153, .055), (.093, .040, .008), "Black rubber", .003)
    for x in (.028, .072):
        box(group, "Octave select key", (x, -.153, .064), (.026, .020, .012), "Fixed silver", .002)
    box(group, "Pitch and modulation recess", (-.406, -.269, .042), (.082, .133, .010), "Black rubber", .004)
    for y in (-.301, -.239):
        wheel = drafts.disc(group, "Short performance wheel", (-.406, y, .050),
                            .025, .042, "Graphite detail", sides=12)
        wheel.rotation_euler.x = pi / 2
    # The normal keyboard snap is in front of the shared workstation origin.
    for part in group.objects:
        part.location.x += .114
        part.location.y += .181


def drafting_supply_kit(group):
    box = drafts.box
    x = .331
    tray = drafts.loft(group, "Brushed aluminum supply tray", [
        drafts.ring(.265, -.134, .165, .016, 0),
        drafts.ring(.285, -.141, .174, .022, .009),
        drafts.ring(.285, -.139, .172, .022, .026),
        drafts.ring(.276, -.132, .163, .019, .030),
    ], "Brushed aluminum")
    tray.location.x = x
    box(group, "Rubber tray liner", (x, .015, .030), (.246, .269, .010), "Graphite plastic", .005)
    for side in (x - .112, x + .112):
        box(group, "Raised edge", (side, .018, .044), (.022, .267, .027), "Brushed aluminum", .005)

    cup = (x + .056, .090)
    drafts.disc(group, "Pencil tin base", (*cup, .044), .044, .018, "Fixed silver", sides=14)
    drafts.disc(group, "Pencil tin sides", (*cup, .077), .043, .067, "Charcoal metal", sides=14)
    drafts.disc(group, "Recessed tin opening", (*cup, .110), .035, .005, "Black rubber", sides=14)
    for dx, dy, lean, height, material in (
        (-.015, .006, -.011, .208, "Muted ochre"),
        (.011, -.008, .010, .185, "Graphite detail"),
        (.008, .015, .017, .218, "Fixed silver"),
        (-.010, -.009, -.012, .166, "Muted red control"),
    ):
        base = (cup[0] + dx, cup[1] + dy, .100)
        tip = (base[0] + lean, base[1] + .007, height)
        drafts.beam(group, "Pencil or technical pen", base, tip, (.009, .009), material)
        drafts.beam(group, "Exposed pencil tip", tip, (tip[0] + lean * .06, tip[1], tip[2] + .010),
                    (.004, .004), "Graphite detail")

    for z in (.040, .047, .054):
        box(group, "Small stack of blank drafting notes", (x - .046, .039, z),
            (.119, .134, .006), "Paper", .002, rotation=(0, 0, -.10))
    box(group, "Mechanical pencil lead case", (x - .041, -.051, .044),
        (.040, .084, .016), "Graphite detail", .004, rotation=(0, 0, -.20))
    box(group, "Lead case cap", (x - .048, -.094, .044), (.041, .015, .017), "Fixed silver", .003)
    box(group, "Rubber eraser", (x + .057, -.066, .050), (.060, .035, .026), "Muted red control", .004)
    drafts.disc(group, "Tape roll", (x + .045, -.019, .051), .030, .034, "Warm ivory", sides=14)
    drafts.disc(group, "Tape roll core", (x + .045, -.019, .069), .017, .004, "Fixed tobacco", sides=14)


def weighted_key_scoring_console(group):
    box = drafts.box
    shell = drafts.loft(group, "Long shallow scoring console", [
        drafts.ring(1.183, -.369, -.170, .022, 0),
        drafts.ring(1.206, -.378, -.164, .028, .014),
        drafts.ring(1.206, -.377, -.164, .028, .034),
        drafts.ring(1.181, -.369, -.169, .026, .040),
    ], "Charcoal metal")
    shell.location.x = -.077
    box(group, "Weighted key well", (-.077, -.286, .035), (1.113, .164, .009), "Black rubber", .003)
    piano_keys(group, 52, center_x=-.077, center_y=-.285, pitch=.0205, depth=.147, first_note=5)
    for x in (-.647, .493):
        box(group, "Walnut end cheek", (x, -.280, .036), (.042, .177, .038), "Fixed tobacco", .006)
        box(group, "Front cheek seam", (x, -.354, .058), (.037, .010, .004), "Dark tobacco", .002)
    box(group, "Slim dark rear rail", (-.077, -.195, .042), (1.098, .042, .014), "Graphite plastic", .004)
    box(group, "Raised control strip", (-.261, -.193, .055), (.384, .052, .023), "Graphite plastic", .004)
    box(group, "Inset scoring display", (-.221, -.194, .069), (.172, .031, .008), "Black rubber", .002)
    box(group, "Amber scoring display inset", (-.221, -.194, .074), (.155, .023, .004), "Muted ochre", .002)
    for x, width in ((-.259, .054), (-.181, .041)):
        box(group, "Score display glyphs", (x, -.194, .077), (width, .005, .001), "Dark tobacco")
    for x in (-.412, -.367):
        drafts.disc(group, "Low assignable control", (x, -.193, .073),
                    .015, .016, "Fixed silver", sides=12)
    for x, color in ((-.127, "Pointing stick red"), (-.101, "Fixed silver")):
        box(group, "Transport key", (x, -.194, .074), (.016, .018, .009), color, .002)
    for x in (.013, .086, .159):
        box(group, "Programmable strip key", (x, -.195, .052),
            (.046, .022, .011), "Workstation keys", .002)
    # Match the standard keyboard snap while keeping the keybed under the seated pose.
    for part in group.objects:
        part.location.x += .114
        part.location.y += .182


def storyboard_supply_kit(group):
    box = drafts.box
    x = .334
    tray = drafts.loft(group, "Graphite storyboard organizer", [
        drafts.ring(.281, -.133, .163, .018, 0),
        drafts.ring(.304, -.143, .171, .024, .010),
        drafts.ring(.304, -.141, .169, .024, .028),
        drafts.ring(.290, -.134, .162, .022, .034),
    ], "Dark keyboard shell")
    tray.location.x = x
    box(group, "Inset paper well", (x, -.066, .035), (.253, .105, .008), "Graphite plastic", .006)
    for index in range(3):
        box(group, "Blank storyboard card stack", (x + .004 * index, -.070, .041 + index * .005),
            (.161, .093, .005), "Paper" if index == 2 else "Frosted ivory", .002,
            rotation=(0, 0, -.070 + .035 * index))
    box(group, "Clip box", (x + .101, -.069, .046), (.043, .078, .026), "Bench frame", .005)
    for y in (-.089, -.054):
        box(group, "Spare clip", (x + .101, y, .061), (.023, .021, .008), "Fixed silver", .002)

    box(group, "Marker caddy", (x + .064, .075, .056), (.105, .117, .052), "Bench frame", .007)
    box(group, "Marker caddy recess", (x + .064, .075, .083), (.081, .093, .005), "Black rubber", .004)
    for index, color in enumerate(("Muted ochre", "Muted red control", "Sage plastic", "Workstation keys")):
        px = x + .045 + (index % 2) * .041
        py = .055 + (index // 2) * .041
        height = .107 + (index % 3) * .022
        drafts.disc(group, "Upright marker", (px, py, .082 + height / 2), .0105, height,
                    "Graphite detail", sides=10)
        drafts.disc(group, "Color-coded marker cap", (px, py, .092 + height), .0115, .024, color, sides=10)

    box(group, "Grease pencil channel", (x - .061, .072, .047), (.088, .135, .020), "Graphite plastic", .004)
    for px, color in ((x - .087, "Dark tobacco"), (x - .058, "Fixed silver"), (x - .033, "Muted ochre")):
        box(group, "Spare drawing pencil", (px, .065, .060), (.009, .093, .008), color, .001)
        box(group, "Spare pencil tip", (px, .116, .060), (.006, .009, .006), "Paper ink", .001)
    box(group, "Front tray accent", (x, -.140, .023), (.185, .005, .010), "Fixed silver", .002)


def storyboard_desk(group):
    box = drafts.box
    x = -.174
    shell = drafts.loft(group, "Low cream storyboard housing", [
        drafts.ring(.599, -.347, .174, .020, 0),
        drafts.ring(.646, -.361, .189, .027, .014),
        drafts.ring(.646, -.359, .185, .027, .032),
        drafts.ring(.624, -.351, .174, .025, .041),
    ], "Off-white laminate")
    shell.location.x = x
    box(group, "Inset drawing mat", (-.146, -.149, .042), (.565, .397, .012), "Sage shadow", .006)
    box(group, "Blank drawing sheet", (-.138, -.153, .0485), (.511, .382, .003), "Paper", .0015)
    box(group, "Narrow side pencil rest", (-.465, -.182, .044), (.047, .267, .012), "Bench frame", .004)
    box(group, "Grease pencil", (-.463, -.183, .053), (.010, .145, .008), "Muted ochre", .001)
    box(group, "Grease pencil tip", (-.463, -.260, .053), (.007, .014, .006), "Paper ink", .001)
    box(group, "Rubber eraser", (-.464, -.093, .056), (.028, .038, .017), "Muted red control", .003)

    for side in (x - .235, x + .235):
        box(group, "Reference rail foot", (side, .106, .045), (.052, .104, .014), "Bench frame", .004)
        drafts.beam(group, "Angled reference rail support", (side, .143, .048),
                    (side, .087, .174), (.030, .031), "Bench frame")

    tilt = 1.12

    def card_rail(name, position, dimensions, material, bevel=0):
        px, y, z = position
        return box(group, name, (px, .103 + y * cos(tilt) - z * sin(tilt),
                                 .136 + y * sin(tilt) + z * cos(tilt)),
                   dimensions, material, bevel, rotation=(tilt, 0, 0))

    card_rail("Rounded dark reference rail", (x, 0, 0), (.598, .221, .029), "Bench frame", .012)
    card_rail("Lower card ledge", (x, -.097, .025), (.582, .022, .027), "Fixed silver", .004)
    for side in (x - .190, x, x + .190):
        card_rail("Blank storyboard card", (side, .003, .017), (.163, .146, .004), "Frosted ivory", .002)
        card_rail("Small spring clip", (side, .078, .025), (.067, .029, .015), "Graphite detail", .004)


def slim_aluminum_keyboard(group):
    box = drafts.box
    shell = drafts.loft(group, "Brushed aluminum unibody", [
        drafts.ring(.579, -.363, -.052, .026, 0),
        drafts.ring(.606, -.372, -.047, .025, .011),
        drafts.ring(.606, -.367, -.047, .025, .024),
        drafts.ring(.585, -.355, -.051, .023, .034),
    ], "Brushed aluminum")
    shell.location.x = -.191
    box(group, "Continuous recessed keybed", (-.151, -.267, .032), (.530, .192, .011), "Black rubber", .005)
    piano_keys(group, 36, center_x=-.151, center_y=-.269, pitch=.0144, depth=.173)
    box(group, "Continuous flush control strip", (-.193, -.112, .037), (.562, .100, .010),
        "Graphite plastic", .006)
    box(group, "Inset touch surface", (-.195, -.112, .043), (.528, .071, .003), "Graphite detail", .003)
    for x in (-.378, -.332, -.286, -.240, -.052, -.006, .040, .086):
        box(group, "Low-contrast touch marker", (x, -.114, .045), (.024, .012, .0015), "Fixed silver", .001)
    box(group, "Centered level indicator track", (-.146, -.113, .045), (.139, .014, .0015),
        "Black rubber", .002)
    box(group, "Mint level indicator", (-.162, -.113, .046), (.091, .007, .0012), "Indicator mint", .001)
    box(group, "Flush pitch surface", (-.461, -.255, .035), (.027, .130, .006), "Graphite detail", .003)
    box(group, "Pitch center mark", (-.461, -.255, .039), (.017, .004, .0012), "Fixed silver")
    for x in (-.364, .022):
        box(group, "Recessed rear cable socket", (x, -.047, .017), (.036, .004, .012), "Black rubber", .001)
    for part in group.objects:
        part.location.x += .114
        part.location.y += .182


def edge_lit_drafting_station(group):
    box = drafts.box
    shell = drafts.loft(group, "Low brushed aluminum chassis", [
        drafts.ring(.609, -.349, .178, .024, 0),
        drafts.ring(.644, -.359, .191, .030, .012),
        drafts.ring(.644, -.356, .189, .030, .029),
        drafts.ring(.623, -.349, .180, .024, .037),
    ], "Brushed aluminum")
    shell.location.x = -.170
    box(group, "Dark platen recess", (-.137, -.124, .038), (.570, .457, .012), "Graphite plastic", .005)
    box(group, "Blank drawing sheet", (-.137, -.124, .047), (.514, .442, .006), "Paper", .002)

    for x, y, width, depth in ((-.404, -.123, .008, .443), (.130, -.123, .008, .443),
                               (-.137, .103, .537, .008)):
        diffuser = box(group, "Frosted edge diffuser", (x, y, .045), (width, depth, .005),
                       "Frosted ivory", .001)
        diffuser["export_part"] = "diffuser"

    box(group, "Slim stylus trough", (-.445, -.182, .039), (.055, .256, .010), "Graphite detail", .003)
    box(group, "Stylus barrel", (-.443, -.173, .048), (.010, .146, .009), "Light silver", .002)
    box(group, "Stylus point", (-.443, -.252, .048), (.006, .013, .006), "Black rubber", .002)
    box(group, "Flush dimmer recess", (-.447, -.049, .040), (.053, .050, .009), "Graphite detail", .003)
    box(group, "Dimmer touch key", (-.447, -.049, .045), (.027, .025, .004), "Fixed silver", .002)

    arm_base = (-.422, .140, .086)
    elbow = (-.386, .151, .261)
    wrist = (-.294, .148, .341)
    box(group, "Reinforced rear arm mount", (-.422, .140, .048), (.094, .083, .024), "Graphite plastic", .006)
    for offset in (-.016, .016):
        drafts.beam(group, "Lower articulated arm link",
                    (arm_base[0] + offset, *arm_base[1:]), (elbow[0] + offset, *elbow[1:]),
                    (.018, .029), "Brushed aluminum")
    drafts.beam(group, "Upper articulated arm link", elbow, wrist, (.026, .033), "Brushed aluminum")
    for label, position, radius in (("Base", arm_base, .024), ("Elbow", elbow, .022), ("Wrist", wrist, .016)):
        pivot = drafts.disc(group, label + " pivot", position, radius, .051 if label == "Elbow" else .039,
                            "Graphite detail", sides=12)
        pivot.rotation_euler.y = pi / 2

    tilt = 1.36

    def reference_panel(name, position, dimensions, material, bevel):
        x, y, z = position
        return box(group, name, (x, .122 + y * cos(tilt) - z * sin(tilt),
                                 .331 + y * sin(tilt) + z * cos(tilt)),
                   dimensions, material, bevel, rotation=(tilt, 0, 0))

    reference_panel("Reference card holder", (-.290, 0, 0), (.243, .145, .022), "Graphite plastic", .006)
    reference_panel("Blank reference card", (-.290, -.002, .013), (.217, .121, .003), "Frosted ivory", .002)
    reference_panel("Reference card clip", (-.290, .053, .019), (.066, .022, .011), "Fixed silver", .003)
    box(group, "Rear hinge plate", (-.294, .137, .341), (.068, .018, .046), "Graphite detail", .003)


def precision_drafting_kit(group):
    box = drafts.box
    x = .335
    tray = drafts.loft(group, "Low brushed aluminum organizer", [
        drafts.ring(.265, -.124, .159, .020, 0),
        drafts.ring(.298, -.135, .169, .024, .013),
        drafts.ring(.298, -.130, .166, .024, .027),
        drafts.ring(.278, -.121, .157, .020, .036),
    ], "Brushed aluminum")
    tray.location.x = x
    box(group, "Recessed graphite tool bed", (x, .017, .033), (.254, .256, .014), "Graphite plastic", .007)
    box(group, "Raised stylus cradles", (x + .047, .068, .049), (.133, .138, .026), "Graphite detail", .004)
    for px, material, length in ((x + .007, "Fixed silver", .143), (x + .047, "Frosted ivory", .168),
                                 (x + .087, "Dark tobacco", .130)):
        box(group, "Mechanical pencil or precision stylus", (px, .066, .066), (.013, length, .012), material, .004,
            rotation=(.09, 0, 0))
        box(group, "Precision stylus point", (px, .066 - length / 2 - .005, .059),
            (.007, .013, .007), "Black rubber", .001)
    box(group, "Slim drafting ruler", (x - .082, .061, .047), (.031, .147, .005), "Fixed silver", .002)
    for index in range(5):
        box(group, "Ruler division", (x - .082, .009 + index * .025, .050), (.016, .002, .001), "Graphite detail")
    for index in range(3):
        box(group, "Stacked blank reference slip", (x - .035 + .003 * index, -.052, .043 + index * .004),
            (.110, .099, .004), "Paper", .0015, rotation=(0, 0, -.05 + index * .025))
    for px in (x + .038, x + .089):
        box(group, "Spare spring clip", (px, -.061, .054), (.037, .041, .025), "Bench frame", .005)
        box(group, "Clip handle", (px, -.063, .069), (.024, .021, .006), "Fixed silver", .002)


def build(only=()):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    drafts.create_palette()
    models = (
        ("Compact_Synth", "Compact Synth Workstation", compact_synth, (0, 0, .106), 1.03, ("screen",)),
        ("Starter_Drafting_Supply_Kit", "Starter Drafting Supply Kit", starter_drafting_kit,
         (-.515, -.025, .065), .50, ()),
        ("Spiral_Sketchbook", "Spiral-bound Sketchbook", spiral_sketchbook, (0, 0, .012), .21, ()),
        ("Tilting_Drafting_Board", "Tilting Drafting Board", drafting_board, (0, -.04, .08), 1.02, ()),
        ("Drafting_Stand", "Drafting Stand", drafting_stand, (0, 0, .32), 1.43, ()),
        ("Studio_Music_Workstation", "Studio Music Workstation", studio_music_workstation,
         (0, -.015, .174), 1.28, ("screen",)),
        ("Nearfield_Monitor_Speaker", "Nearfield Monitor Speaker", nearfield_monitor_speaker,
         (0, -.011, .107), .28, ()),
        ("Desktop_Patch_Bay", "Desktop Patch Bay", desktop_patch_bay, (0, -.003, .073), .26, ()),
        ("Reference_Card_Stand", "Reference-Card Stand", reference_card_stand, (0, 0, .071), .195, ()),
        ("Cel_Animation_Supply_Kit", "Cel Animation Supply Kit", cel_animation_supply_kit,
         (-.517, -.011, .039), .50, ()),
        ("Cel_Animation_Desk", "Cel Animation Desk", cel_animation_desk,
         (0, -.018, .08), 1.09, ("pane",)),
        ("Parallel_Rule_Drafting_Board", "Parallel-Rule Drafting Board", parallel_rule_drafting_board,
         (-.163, -.09, .043), .82, ()),
        ("Compact_MIDI_Keyboard", "Compact MIDI Keyboard", compact_midi_keyboard,
         (-.072, -.022, .042), .78, ()),
        ("Drafting_Supply_Kit_2000", "2000 Drafting Supply Kit", drafting_supply_kit,
         (.331, .014, .093), .44, ()),
        ("Weighted_Key_Scoring_Console", "Weighted-Key Scoring Console", weighted_key_scoring_console,
         (.037, -.091, .036), 1.39, ()),
        ("Storyboard_Desk", "Storyboard Desk", storyboard_desk, (-.174, -.076, .092), .82, ()),
        ("Storyboard_Supply_Kit_2015", "2015 Storyboard Supply Kit", storyboard_supply_kit,
         (.334, .012, .100), .45, ()),
        ("Slim_Aluminum_Keyboard", "Slim Aluminum Keyboard", slim_aluminum_keyboard,
         (-.077, -.028, .033), .77, ()),
        ("Edge_Lit_Drafting_Station", "Edge-Lit Drafting Station", edge_lit_drafting_station,
         (-.170, -.064, .137), .87, ("diffuser",)),
        ("Precision_Drafting_Kit_2030", "2030 Precision Drafting Kit", precision_drafting_kit,
         (.335, .017, .040), .41, ()),
    )
    if set(only) - {model[0] for model in models}:
        raise ValueError("Unknown artist workstation export name")
    with TemporaryDirectory(prefix="siee-artist-workstations-") as directory:
        drafts.EXPORTS = Path(directory)
        sequencer_path = CREATIVE / "Textures" / "StudioSequencer90s.png"
        sequencer = drafts.EXPORTS / sequencer_path.name
        create_studio_sequencer(sequencer)
        if not only or "Studio_Music_Workstation" in only:
            resize_texture(sequencer, sequencer_path, 256, 256)
        for filename, title, make, center, width, parts in models:
            scene, group = drafts.create_asset(title, filename, make)
            if not only or filename in only:
                for part in (None, *parts):
                    name = filename if part is None else f"{filename}_{part.title()}"
                    drafts.export_asset(scene, group, name, part=part)
                    obj = drafts.EXPORTS / (name + ".obj")
                    asset_path("Models", obj.name).write_text(game_obj(obj, palette=part != "screen"), encoding="utf-8")

            drafts.studio(scene, center, (1.4, -2.7, 2.3), width, (128, 128))
            scene.render.film_transparent = True
            scene.render.image_settings.color_mode = "RGBA"
            for fixture in scene.collection.children[scene.name + " lighting"].objects:
                if fixture.type == "MESH":
                    fixture.hide_render = True
            if not only or filename in only:
                scene.render.filepath = str(asset_path("Icons", filename + ".png"))
                bpy.ops.render.render(write_still=True, scene=scene.name)
            scene.render.filepath = relative_icon(filename + ".png")

    bpy.context.window.scene = bpy.data.scenes[models[0][1] if not only else next(
        model[1] for model in models if model[0] == only[-1])]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Artist Workstation Drafts.blend"))


if __name__ == "__main__":
    build(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ())
