"""Build the office printer and copier models with Blender 4.2."""

from math import atan2, hypot
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy


SOURCE = Path(__file__).resolve().parent
sys.path.insert(0, str(SOURCE))
sys.dont_write_bytecode = True

import build_office_drafts as drafts
from sync_furniture_meshes import PACKAGE, game_obj


def dot_matrix_printer(group):
    box = drafts.box
    for x in (-.139, .139):
        box(group, "Rubber feet", (x, .005, .006), (.061, .221, .012), "Black rubber", .003)
    box(group, "Lower steel pan", (0, .010, .028), (.380, .248, .037), "Tobacco trim", .007)
    box(group, "Molded case", (0, .008, .061), (.388, .257, .068), "Warm ivory", .011)
    box(group, "Sloped ribbon cover", (0, -.028, .093), (.355, .131, .035), "Warm ivory", .006,
        rotation=(-.105, 0, 0))
    box(group, "Paper path", (0, .055, .098), (.337, .077, .026), "Dark tobacco", .004)
    for x in (-.151, .151):
        box(group, "Tractor sprocket cover", (x, .059, .112), (.032, .067, .025), "Tobacco trim", .004)
    box(group, "Back paper guide", (0, .105, .100), (.339, .025, .025), "Warm ivory", .004)
    box(group, "Front control strip", (.102, -.120, .065), (.135, .012, .037), "Tobacco trim", .002)
    for x in (.085, .118, .151):
        box(group, "Feed key", (x, -.127, .063), (.023, .007, .015), "Fixed silver", .002)
    box(group, "Online lamp", (.056, -.127, .073), (.011, .006, .007), "Indicator mint", .001)
    box(group, "Nameplate", (-.117, -.122, .064), (.068, .005, .013), "Tobacco trim", .0015)
    for x in (-.159, .159):
        for y in (.091, .105, .119):
            box(group, "Case vent", (x, y, .095), (.038, .005, .003), "Dark tobacco")

    # The web runs up from the tractor feed and folds away at its free edge.
    paper_segments = ((.044, .101, .086, .213), (.086, .213, .133, .230))
    for y0, z0, y1, z1 in paper_segments:
        angle = atan2(y0 - y1, z1 - z0)
        rotation = (angle, 0, 0)
        box(group, "Continuous feed paper", (0, (y0 + y1) / 2, (z0 + z1) / 2),
            (.282, .003, hypot(y1 - y0, z1 - z0) + .001), "Paper", rotation=rotation)
        for i in range(6 if z1 - z0 > .05 else 3):
            fraction = .11 + i * (.15 if z1 - z0 > .05 else .35)
            y = y0 + (y1 - y0) * fraction
            z = z0 + (z1 - z0) * fraction
            for x in (-.130, .130):
                box(group, "Tractor-feed perforation", (x, y - .0019, z),
                    (.007, .001, .007), "Fixed tobacco", rotation=rotation)


def analog_pedestal_copier(group):
    box = drafts.box
    for x in (-.266, .219):
        box(group, "Pedestal skid", (x, .028, .023), (.133, .534, .046), "Bench frame", .013)
    box(group, "Pedestal base", (-.025, .033, .080), (.678, .577, .090), "Off-white laminate", .013)
    box(group, "Recessed standing cabinet", (-.065, .052, .407), (.539, .439, .620), "Off-white laminate", .017)
    box(group, "Pedestal door seam", (-.060, -.172, .369), (.459, .016, .488), "Bench frame", .010)
    box(group, "Pedestal cabinet door", (-.060, -.183, .369), (.433, .013, .462), "Off-white laminate", .009)
    box(group, "Door finger pull", (.092, -.195, .529), (.099, .018, .028), "Bench frame", .004)
    box(group, "Setback mounting neck", (-.042, .093, .750), (.440, .339, .142), "Bench frame", .010)

    box(group, "Wide lower copier housing", (-.041, .011, .867), (.894, .527, .200), "Off-white laminate", .019)
    box(group, "Upper scanner body", (-.060, .006, 1.005), (.926, .568, .124), "Off-white laminate", .016)
    box(group, "Seam between housing halves", (-.059, -.277, .950), (.879, .018, .036), "Bench frame", .004)
    box(group, "Front paper drawer", (-.098, -.262, .848), (.684, .029, .101), "Off-white laminate", .005)
    box(group, "Paper drawer pull", (-.108, -.280, .852), (.205, .014, .035), "Bench frame", .005)
    box(group, "Raised scanner rim", (-.102, .046, 1.075), (.764, .440, .032), "Bench frame", .007)
    box(group, "Dark flatbed lid", (-.101, .052, 1.110), (.728, .408, .066), "Graphite detail", .012)
    box(group, "Lid lift lip", (-.102, -.157, 1.087), (.314, .032, .021), "Bench frame", .007)
    for x in (-.345, .166):
        box(group, "Scanner hinge", (x, .257, 1.083), (.090, .064, .046), "Bench frame", .006)

    box(group, "Angled control console", (.071, -.266, 1.056), (.418, .116, .044), "Bench frame", .009,
        rotation=(.24, 0, 0))
    box(group, "Copy counter", (-.071, -.268, 1.080), (.084, .034, .006), "Dark tobacco", .002)
    for x in (.026, .075, .124):
        box(group, "Copy selector button", (x, -.271, 1.081), (.026, .023, .010), "Fixed silver", .003)
    box(group, "Start button", (.201, -.273, 1.082), (.053, .028, .012), "Indicator mint", .005)

    box(group, "Paper exit slot", (.413, .011, .932), (.020, .331, .070), "Dark tobacco", .007)
    box(group, "Projecting catch tray", (.505, .013, .902), (.245, .349, .035), "Bench frame", .009,
        rotation=(0, -.105, 0))
    for y in (-.149, .173):
        box(group, "Catch tray rim", (.526, y, .924), (.196, .018, .020), "Bench frame", .003)
    box(group, "Sheet in catch tray", (.518, .009, .926), (.149, .224, .002), "Paper", .001,
        rotation=(0, -.105, 0))
    for x in (-.168, -.132, -.096, -.060, -.024, .012):
        box(group, "Rear ventilation slot", (x, .290, .866), (.013, .009, .099), "Bench frame", .0015)


def compact_inkjet(group):
    box, ring = drafts.box, drafts.ring
    for x in (-.120, .120):
        box(group, "Rubber foot", (x, .016, .005), (.049, .160, .010), "Black rubber", .002)
    drafts.loft(group, "Low sloped shell", [
        ring(.314, -.102, .123, .012, .010),
        ring(.348, -.108, .130, .016, .032),
        ring(.344, -.070, .130, .015, .074),
        ring(.311, -.012, .114, .013, .103),
    ], "Off-white laminate")
    box(group, "Inset paper bay", (-.009, -.093, .054), (.252, .049, .034), "Black rubber", .005)
    box(group, "Fold-out output tray", (-.009, -.137, .027), (.253, .081, .016), "Bench frame", .005,
        rotation=(.07, 0, 0))
    for x in (-.125, .107):
        box(group, "Output tray side guide", (x, -.141, .035), (.010, .065, .011), "Bench frame", .002)
    box(group, "Outer tray lip", (-.009, -.175, .033), (.222, .009, .013), "Bench frame", .002)
    box(group, "Top ink access panel", (-.006, .019, .101), (.269, .063, .012), "Off-white laminate", .004)
    box(group, "Access panel finger pull", (-.006, -.015, .103), (.106, .009, .006), "Bench frame", .001)
    box(group, "Rear sheet feed", (0, .094, .112), (.281, .046, .024), "Bench frame", .004)
    box(group, "Angled paper support", (0, .129, .140), (.259, .011, .096), "Bench frame", .004,
        rotation=(-.56, 0, 0))
    for x in (-.112, .112):
        box(group, "Adjustable paper guide", (x, .103, .119), (.017, .045, .029), "Fixed silver", .003)
    box(group, "Single sheet in the feed", (0, .123, .156), (.222, .003, .107), "Paper",
        rotation=(-.55, 0, 0))
    box(group, "Control strip", (.143, -.052, .084), (.039, .080, .009), "Bench frame", .003,
        rotation=(.36, 0, 0))
    box(group, "Feed button", (.143, -.064, .086), (.020, .015, .009), "Fixed silver", .003)
    box(group, "Ready light", (.143, -.042, .096), (.012, .007, .006), "Indicator mint", .001)


def side_sorter_copier(group):
    box = drafts.box
    for x in (-.331, .182):
        for y in (-.190, .191):
            box(group, "Cabinet foot", (x, y, .021), (.091, .088, .042), "Black rubber", .010)
    box(group, "Full-height cabinet", (-.076, .024, .504), (.798, .579, .933), "Off-white laminate", .015)
    box(group, "Recessed toe kick", (-.078, -.259, .111), (.709, .015, .080), "Bench frame", .004)
    for z in (.262, .500):
        box(group, "Paper drawer recess", (-.079, -.269, z), (.724, .025, .226), "Bench frame", .007)
        box(group, "Paper drawer front", (-.079, -.283, z), (.699, .018, .201), "Off-white laminate", .008)
        box(group, "Drawer pull", (-.074, -.294, z + .039), (.213, .020, .029), "Bench frame", .004)
    box(group, "Front service panel", (-.078, -.273, .732), (.702, .032, .217), "Bench frame", .006)
    box(group, "Front service door", (-.078, -.293, .732), (.675, .017, .191), "Off-white laminate", .006)
    box(group, "Service door pull", (.173, -.300, .775), (.070, .018, .024), "Bench frame", .003)
    box(group, "Scanner deck", (-.072, .013, 1.003), (.871, .614, .111), "Off-white laminate", .013)
    box(group, "Scanner deck seam", (-.074, -.294, .964), (.835, .012, .023), "Bench frame", .003)
    box(group, "Raised document feeder", (-.092, .066, 1.098), (.703, .477, .114), "Bench frame", .010)
    box(group, "Feeder lid", (-.110, .084, 1.164), (.643, .415, .044), "Off-white laminate", .008)
    box(group, "Raised feed ramp", (-.141, .141, 1.199), (.446, .238, .028), "Bench frame", .006,
        rotation=(.19, 0, 0))
    box(group, "Sheet in the feeder", (-.151, .151, 1.217), (.352, .151, .003), "Paper",
        rotation=(.19, 0, 0))
    box(group, "Front console", (.081, -.256, 1.060), (.472, .119, .040), "Bench frame", .006,
        rotation=(.25, 0, 0))
    box(group, "Copy counter window", (-.038, -.237, 1.085), (.137, .032, .008), "LCD olive", .002)
    for x in (.066, .111, .157):
        box(group, "Copy control key", (x, -.270, 1.080), (.024, .024, .010), "Fixed silver", .002)
    box(group, "Start key", (.229, -.267, 1.083), (.055, .031, .011), "Indicator mint", .004)
    box(group, "Vertical sorter housing", (.387, .069, .875), (.139, .447, .621), "Off-white laminate", .012)
    box(group, "Sorter feed spine", (.450, .045, .862), (.052, .349, .534), "Bench frame", .004)
    for index in range(5):
        z = .642 + index * .100
        box(group, "Open sorting tray", (.571, .053, z), (.303, .349, .027), "Bench frame", .004,
            rotation=(0, -.065, 0))
        box(group, "Outer tray lip", (.711, .053, z + .019), (.020, .306, .030), "Bench frame", .003)
        box(group, "Rear tray guide", (.557, .216, z + .019), (.262, .020, .027), "Bench frame", .003)
        if index in (1, 4):
            box(group, "Sorted paper", (.566, .041, z + .018), (.199, .235, .004), "Paper", .001,
                rotation=(0, -.065, 0))
    box(group, "Sorter cap", (.460, .061, 1.175), (.275, .422, .046), "Off-white laminate", .007)


def boxy_office_laser(group):
    box = drafts.box
    for x in (-.138, .138):
        box(group, "Rubber runner", (x, .004, .006), (.063, .253, .012), "Black rubber", .003)
    box(group, "Boxy lower case", (0, .004, .116), (.384, .328, .211), "Warm ivory", .009)
    box(group, "Upper case belt", (0, .005, .215), (.388, .324, .034), "Warm ivory", .005)
    box(group, "Front drawer seam", (0, -.164, .074), (.340, .013, .096), "Dark tobacco", .003)
    box(group, "Broad paper drawer", (0, -.171, .075), (.327, .012, .082), "Warm ivory", .004)
    box(group, "Recessed drawer pull", (0, -.179, .086), (.134, .006, .021), "Tobacco trim", .003)
    box(group, "Drawer label", (.121, -.179, .060), (.035, .004, .010), "Fixed silver", .001)
    box(group, "Front access panel", (0, -.161, .162), (.326, .014, .062), "Warm ivory", .004)
    box(group, "Access panel pull", (0, -.169, .163), (.112, .006, .014), "Tobacco trim", .002)
    box(group, "Control panel strip", (.086, -.118, .265), (.137, .073, .012), "Tobacco trim", .004)
    box(group, "Control display", (.052, -.118, .273), (.043, .030, .008), "LCD olive", .002)
    for x in (.091, .116, .139):
        box(group, "Control key", (x, -.119, .272), (.014, .019, .007), "Fixed silver", .0015)

    # Side rails and the front lip leave the top output well physically recessed.
    for x in (-.161, .161):
        box(group, "Output well side rail", (x, .014, .250), (.065, .286, .082), "Warm ivory", .004)
    box(group, "Front top lip", (0, -.118, .246), (.336, .082, .046), "Warm ivory", .005)
    box(group, "Rear fuser cover", (0, .134, .249), (.332, .052, .080), "Warm ivory", .005)
    box(group, "Dark output well floor", (0, .020, .222), (.260, .203, .020), "Graphite detail", .004,
        rotation=(-.115, 0, 0))
    box(group, "Rear paper exit", (0, .107, .247), (.247, .022, .033), "Black rubber", .003)
    box(group, "Single sheet in output well", (-.014, .009, .240), (.181, .142, .003), "Paper", .001,
        rotation=(-.115, 0, 0))
    for x in (-.192, .192):
        for y in (.030, .050, .070, .090, .110):
            box(group, "Side intake notch", (x, y, .149), (.005, .009, .051), "Tobacco trim", .001)
    box(group, "Rear power inset", (-.093, .169, .051), (.100, .009, .049), "Graphite detail", .003)


def digital_multifunction_tower(group):
    box = drafts.box
    for x in (-.288, .288):
        for y in (-.210, .213):
            box(group, "Cabinet caster", (x, y, .023), (.088, .091, .046), "Black rubber", .007)
    box(group, "Lower cabinet", (0, .015, .315), (.783, .647, .565), "Off-white laminate", .019)
    box(group, "Pedestal toe kick", (0, -.304, .108), (.710, .017, .089), "Bench frame", .006)
    for z in (.263, .448):
        box(group, "Paper drawer outline", (0, -.314, z), (.705, .019, .161), "Bench frame", .005)
        box(group, "Paper drawer face", (0, -.325, z), (.684, .014, .145), "Off-white laminate", .007)
        box(group, "Offset drawer handle", (.113, -.335, z + .017), (.191, .017, .029), "Bench frame", .003)
    box(group, "Right support column", (.319, .018, .776), (.165, .652, .433), "Off-white laminate", .016)
    box(group, "Left support column", (-.343, .016, .774), (.113, .655, .431), "Off-white laminate", .013)
    box(group, "Back of output bay", (-.019, .220, .765), (.578, .221, .348), "Graphite detail", .007)
    box(group, "Recessed output platform", (-.013, -.051, .608), (.574, .399, .051), "Bench frame", .008,
        rotation=(-.095, 0, 0))
    box(group, "Output slot lip", (-.020, .144, .696), (.498, .034, .037), "Black rubber", .004)
    box(group, "Output sheet", (-.049, -.054, .638), (.357, .234, .003), "Paper", .001,
        rotation=(-.095, 0, 0))

    box(group, "Overhanging scanner deck", (0, .008, .995), (.833, .683, .124), "Off-white laminate", .018)
    box(group, "Scanner deck trim", (0, -.332, .959), (.775, .026, .029), "Bench frame", .005)
    box(group, "Document feeder body", (-.064, .048, 1.116), (.650, .488, .125), "Off-white laminate", .013)
    box(group, "Feeder slot", (-.109, -.198, 1.112), (.438, .016, .045), "Graphite detail", .003)
    box(group, "Raised feeder ramp", (-.105, .156, 1.183), (.474, .246, .028), "Bench frame", .006,
        rotation=(.23, 0, 0))
    box(group, "Feeder sheet", (-.102, .155, 1.204), (.364, .189, .003), "Paper", rotation=(.23, 0, 0))
    box(group, "Angled control panel", (.102, -.315, 1.063), (.497, .151, .048), "Bench frame", .010,
        rotation=(.30, 0, 0))
    box(group, "Panel LCD surround", (-.013, -.311, 1.088), (.167, .084, .012), "Graphite detail", .005,
        rotation=(.30, 0, 0))
    box(group, "Panel LCD", (-.013, -.313, 1.097), (.138, .059, .005), "LCD olive", .003,
        rotation=(.30, 0, 0))
    for i in range(3):
        for j in range(3):
            y = -.278 - .024 * j
            box(group, "Numeric keypad", (.118 + i * .027, y, 1.097 - j * .0074),
                (.017, .016, .009), "Fixed silver", .002, rotation=(.30, 0, 0))
    box(group, "Start button", (.246, -.307, 1.089), (.044, .032, .010), "Indicator mint", .003,
        rotation=(.30, 0, 0))
    for x in (-.135, -.087, -.039, .009, .057, .105):
        box(group, "Rear cabinet vent", (x, .339, .783), (.016, .009, .098), "Bench frame", .001)


def desktop_all_in_one(group):
    box = drafts.box
    for x in (-.143, .143):
        box(group, "Rubber foot", (x, .018, .006), (.055, .246, .012), "Black rubber", .003)
    box(group, "Lower printer deck", (0, .006, .041), (.389, .319, .062), "Off-white laminate", .009)
    for x in (-.151, .151):
        box(group, "Upper corner support", (x, .011, .092), (.088, .307, .075), "Off-white laminate", .008)
    box(group, "Back of recessed output bay", (0, .092, .097), (.240, .110, .071), "Graphite detail", .005)
    box(group, "Output bay floor", (0, -.045, .075), (.230, .194, .021), "Bench frame", .004)
    box(group, "Dark output slot", (0, .044, .104), (.224, .019, .027), "Black rubber", .003)
    box(group, "Partially delivered sheet", (-.017, -.037, .087), (.170, .124, .002), "Paper", .001)
    box(group, "Paper drawer", (0, -.151, .039), (.275, .021, .039), "Bench frame", .005)
    box(group, "Drawer grip", (0, -.164, .046), (.121, .009, .010), "Fixed silver", .002)

    box(group, "Full-width scanner deck", (0, .003, .128), (.394, .332, .038), "Off-white laminate", .008)
    box(group, "Closed flatbed lid", (0, .042, .153), (.361, .252, .027), "Bench frame", .008)
    box(group, "Molded flatbed top", (0, .051, .168), (.334, .215, .010), "Off-white laminate", .004)
    box(group, "Wide flatbed lid pull", (0, -.086, .153), (.136, .025, .015), "Bench frame", .004)
    box(group, "Control strip", (0, -.130, .151), (.354, .053, .018), "Bench frame", .003,
        rotation=(.20, 0, 0))
    box(group, "Status display", (-.104, -.127, .162), (.076, .026, .006), "LCD olive", .002,
        rotation=(.20, 0, 0))
    for x in (-.031, .001, .033, .065):
        box(group, "Physical copy button", (x, -.130, .161), (.019, .018, .008), "Fixed silver", .002)
    box(group, "Start button", (.133, -.128, .161), (.044, .022, .009), "Indicator mint", .003)
    for x in (-.121, .121):
        box(group, "Flatbed hinge", (x, .163, .149), (.062, .021, .025), "Bench frame", .003)


def department_copier_with_finisher(group):
    box = drafts.box
    for x in (-.303, .274, .523, .982):
        for y in (-.211, .217):
            box(group, "Floor glide", (x, y, .023), (.088, .094, .046), "Black rubber", .008)
    box(group, "Main cabinet", (-.010, .012, .374), (.758, .657, .683), "Off-white laminate", .019)
    box(group, "Main toe kick", (-.013, -.323, .114), (.687, .022, .076), "Bench frame", .005)
    for z in (.261, .465):
        box(group, "Paper drawer seam", (-.055, -.323, z), (.599, .025, .179), "Bench frame", .007)
        box(group, "Broad paper drawer", (-.056, -.340, z), (.574, .019, .153), "Off-white laminate", .008)
        box(group, "Recessed drawer pull", (-.058, -.353, z + .028), (.182, .012, .024), "Bench frame", .004)
    box(group, "Toner access panel", (-.043, -.321, .639), (.592, .023, .109), "Bench frame", .006)
    box(group, "Toner cover", (-.043, -.336, .639), (.564, .016, .084), "Off-white laminate", .004)
    box(group, "Toner door pull", (-.179, -.346, .646), (.134, .010, .021), "Bench frame", .004)

    box(group, "Upper engine housing", (-.015, .021, .884), (.777, .633, .350), "Off-white laminate", .017)
    box(group, "Recess below the operator console", (-.139, -.303, .904), (.455, .032, .178), "Graphite detail", .007)
    box(group, "Horizontal front service strip", (-.009, -.316, .791), (.710, .025, .036), "Bench frame", .005)
    box(group, "Scanner bed", (-.019, .032, 1.080), (.790, .650, .092), "Off-white laminate", .018)
    box(group, "Automatic document feeder", (-.063, .069, 1.164), (.621, .452, .101), "Off-white laminate", .012)
    box(group, "Feeder opening", (-.103, -.157, 1.158), (.416, .019, .042), "Graphite detail", .004)
    box(group, "Document feed ramp", (-.132, .139, 1.223), (.459, .231, .034), "Bench frame", .007,
        rotation=(.20, 0, 0))
    box(group, "Sheet in document feeder", (-.137, .145, 1.242), (.332, .165, .003), "Paper",
        rotation=(.20, 0, 0))

    box(group, "Angled walk-up console", (-.154, -.327, 1.086), (.435, .156, .043), "Bench frame", .009,
        rotation=(.28, 0, 0))
    box(group, "Touch panel surround", (-.178, -.326, 1.113), (.272, .108, .010), "Graphite detail", .005,
        rotation=(.28, 0, 0))
    box(group, "Low-contrast touch panel", (-.201, -.328, 1.120), (.197, .078, .005), "LCD olive", .003,
        rotation=(.28, 0, 0))
    for y in (-.302, -.335):
        box(group, "Panel key", (.009, y, 1.114 + (y + .335) * .28), (.027, .019, .009),
            "Fixed silver", .002, rotation=(.28, 0, 0))
    box(group, "Start button", (.044, -.333, 1.114), (.033, .032, .010), "Indicator mint", .003,
        rotation=(.28, 0, 0))

    # The finisher sits on its own base. A narrow transfer throat joins it to the printer.
    box(group, "Transfer throat", (.406, .032, .818), (.134, .438, .135), "Graphite detail", .008)
    box(group, "Standing finisher cabinet", (.731, .019, .421), (.578, .607, .780), "Off-white laminate", .016)
    box(group, "Finisher toe kick", (.734, -.290, .103), (.495, .024, .081), "Bench frame", .005)
    box(group, "Staple service seam", (.733, -.289, .434), (.486, .020, .501), "Bench frame", .008)
    box(group, "Staple service door", (.731, -.302, .434), (.446, .015, .466), "Off-white laminate", .007)
    box(group, "Staple service handle", (.834, -.315, .630), (.127, .022, .026), "Bench frame", .004)
    box(group, "Angled finishing head", (.717, .110, .864), (.575, .388, .149), "Off-white laminate", .014)
    box(group, "Finisher output slot", (.734, -.094, .852), (.463, .032, .076), "Graphite detail", .004)
    box(group, "Offset stacker tray", (.761, -.179, .819), (.491, .264, .035), "Bench frame", .007,
        rotation=(.08, 0, 0))
    for x in (.542, .985):
        box(group, "Stacker edge guide", (x, -.188, .840), (.027, .209, .029), "Bench frame", .004)
    box(group, "Stack of finished pages", (.751, -.166, .847), (.347, .167, .018), "Paper", .002,
        rotation=(.08, 0, 0))


def ink_tank_printer(group):
    box, ring = drafts.box, drafts.ring
    for x in (-.145, .144):
        box(group, "Rubber runner", (x, .008, .005), (.052, .218, .010), "Black rubber", .002)
    drafts.loft(group, "Rounded lower shell", [
        ring(.367, -.145, .149, .026, .010),
        ring(.394, -.156, .158, .027, .028),
        ring(.394, -.156, .158, .027, .068),
    ], "RGB case")
    box(group, "Output bay back", (-.055, .069, .089), (.215, .166, .050), "Graphite detail", .004)
    box(group, "Recessed paper exit", (-.051, -.006, .093), (.195, .018, .026), "Black rubber", .003)
    box(group, "Output cradle", (-.055, -.071, .066), (.213, .152, .016), "RGB trim", .004)
    box(group, "Printed sheet", (-.066, -.082, .076), (.157, .132, .002), "Paper", .001)
    box(group, "Paper cassette face", (-.051, -.149, .046), (.212, .020, .031), "RGB trim", .004)
    box(group, "Cassette finger pull", (-.052, -.160, .052), (.096, .006, .009), "Graphite detail", .0015)
    box(group, "Left bay stile", (-.173, -.007, .095), (.043, .270, .059), "RGB case", .006)
    drafts.loft(group, "Rounded upper shell", [
        ring(.386, -.146, .155, .031, .106),
        ring(.391, -.149, .155, .030, .132),
        ring(.373, -.141, .146, .035, .156),
    ], "RGB case")
    box(group, "Top access lid", (-.036, .025, .155), (.266, .189, .011), "RGB trim", .004)
    box(group, "Paper-feed seam", (-.037, .118, .160), (.223, .012, .004), "Graphite detail", .001)
    box(group, "Control panel", (-.072, -.126, .154), (.161, .034, .010), "RGB trim", .003)
    for x in (-.119, -.091, -.063):
        box(group, "Panel key", (x, -.126, .160), (.016, .018, .005), "Fixed silver", .002)
    box(group, "Ready indicator", (-.018, -.127, .160), (.018, .012, .004), "Indicator mint", .0015)

    box(group, "Offset refill compartment", (.129, -.048, .089), (.121, .217, .125), "RGB trim", .010)
    box(group, "Ink-level window surround", (.127, -.158, .088), (.108, .012, .077), "Black rubber", .003)
    for x, level, color in ((.089, .042, "Graphite detail"), (.114, .035, "RGB cyan"),
                            (.139, .028, "RGB violet"), (.164, .037, "Muted ochre")):
        box(group, "Frosted sight window", (x, -.165, .088), (.015, .004, .057), "Fixed silver", .0015)
        box(group, "Visible ink fill level", (x, -.168, .061 + level / 2),
            (.0115, .003, level), color, .001)
    box(group, "Refill lid seam", (.131, -.027, .156), (.106, .128, .008), "RGB trim", .004)
    box(group, "Refill lid pull", (.128, -.084, .160), (.046, .009, .006), "Graphite detail", .0015)


def compact_walk_up_copier(group):
    box, ring = drafts.box, drafts.ring
    for x in (-.215, .213):
        box(group, "Hidden floor glide", (x, .014, .018), (.100, .455, .036), "Black rubber", .008)
    drafts.loft(group, "Rounded slim cabinet", [
        ring(.562, -.249, .258, .060, .031),
        ring(.614, -.270, .280, .065, .071),
        ring(.618, -.270, .280, .065, .580),
        ring(.625, -.269, .280, .065, .608),
    ], "Off-white laminate")
    box(group, "Flush front paper door seam", (-.016, -.267, .335), (.469, .015, .414), "Bench frame", .007)
    box(group, "Flush front paper door", (-.018, -.276, .335), (.449, .011, .393), "Off-white laminate", .007)
    box(group, "Recessed paper door pull", (-.081, -.284, .493), (.175, .010, .023), "Bench frame", .003)
    box(group, "Concealed plinth band", (0, -.255, .078), (.446, .027, .042), "Bench frame", .005)
    for x in (-.253, .251):
        box(group, "Output bay side", (x, .008, .748), (.113, .506, .379), "Off-white laminate", .013)
    box(group, "Dark output bay back", (-.006, .182, .763), (.406, .170, .326), "Graphite detail", .008)
    box(group, "Recessed paper tray", (-.011, -.018, .625), (.397, .350, .042), "Bench frame", .006,
        rotation=(-.09, 0, 0))
    box(group, "Paper exit", (-.014, .110, .710), (.313, .034, .028), "Black rubber", .003)
    box(group, "Sheet in tray", (-.041, -.024, .650), (.249, .208, .003), "Paper", .001,
        rotation=(-.09, 0, 0))
    drafts.loft(group, "Continuous rounded scanner deck", [
        ring(.596, -.259, .270, .061, .914),
        ring(.643, -.279, .285, .070, .949),
        ring(.643, -.279, .285, .070, 1.012),
        ring(.622, -.266, .275, .068, 1.030),
    ], "Off-white laminate")
    box(group, "Scanner lid rim", (-.025, .025, 1.039), (.520, .405, .022), "Bench frame", .009)
    box(group, "Flush scanner lid", (-.027, .031, 1.055), (.488, .382, .023), "Off-white laminate", .009)
    box(group, "Inlaid scanner grip", (-.027, -.150, 1.057), (.180, .023, .009), "Bench frame", .003)

    # Two short links carry the tilted panel out in front of the outer corner.
    box(group, "Control arm collar", (.296, -.146, .907), (.073, .076, .109), "Bench frame", .008)
    box(group, "Rising control arm", (.320, -.175, .987), (.050, .052, .190), "Bench frame", .005,
        rotation=(.22, -.14, 0))
    box(group, "Forward control arm link", (.303, -.225, 1.071), (.060, .124, .038), "Bench frame", .006)
    box(group, "Tilting control panel", (.238, -.299, 1.115), (.210, .141, .030), "Graphite detail", .008,
        rotation=(.31, 0, 0))
    box(group, "Control display surface", (.226, -.298, 1.132), (.153, .100, .005), "RGB trim detail", .003,
        rotation=(.31, 0, 0))
    box(group, "On-screen status bar", (.225, -.273, 1.143), (.117, .011, .003), "Fixed silver", .001,
        rotation=(.31, 0, 0))
    for x in (.196, .242):
        box(group, "On-screen control", (x, -.318, 1.130), (.030, .025, .003),
            "Indicator mint", .002, rotation=(.31, 0, 0))
    box(group, "Small power key", (.319, -.309, 1.131), (.012, .018, .006), "Fixed silver", .0015)


def low_profile_office_printer(group):
    box, ring = drafts.box, drafts.ring
    for x in (-.144, .144):
        box(group, "Concealed rubber foot", (x, .006, .004), (.048, .230, .008), "Black rubber", .003)
    drafts.loft(group, "Inset lower chassis", [
        ring(.358, -.146, .148, .013, .008),
        ring(.378, -.155, .154, .015, .019),
        ring(.378, -.155, .154, .015, .052),
    ], "Graphite detail")
    drafts.loft(group, "Thin matte shell", [
        ring(.378, -.143, .154, .015, .039),
        ring(.394, -.143, .160, .017, .053),
        ring(.394, -.143, .160, .017, .078),
        ring(.380, -.145, .152, .014, .092),
    ], "Off-white laminate")
    box(group, "Front fascia overhang", (0, -.151, .083), (.360, .023, .015), "Off-white laminate", .003)
    for x in (-.170, .156):
        box(group, "Paper slot end cap", (x, -.151, .064), (.024, .023, .025), "Off-white laminate", .003)
    box(group, "Recessed paper slot backing", (-.007, -.144, .064), (.307, .009, .022), "Black rubber", .002)
    box(group, "Inset lower edge of output slot", (-.007, -.163, .056), (.284, .008, .006),
        "Bench frame", .0015)
    box(group, "Flush drawer face", (-.008, -.155, .032), (.309, .010, .031), "Off-white laminate", .003)
    box(group, "Shallow drawer finger recess", (-.008, -.162, .030), (.086, .006, .010),
        "Bench frame", .0015)
    box(group, "Case panel seam", (0, .104, .0925), (.284, .005, .0016), "Fixed silver", .0005)
    box(group, "Inset control strip", (.126, -.111, .092), (.085, .036, .003), "Bench frame", .002)
    box(group, "Power key", (.148, -.111, .0945), (.021, .017, .003), "Fixed silver", .001)
    box(group, "Status slit", (.106, -.111, .0945), (.021, .005, .002), "Indicator mint", .0005)
    for x in (-.118, -.085, -.052, -.019, .014, .047, .080, .113):
        box(group, "Rear exhaust slit", (x, .160, .063), (.018, .003, .009), "Graphite detail")


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    drafts.create_palette()
    models = (
        ("Dot_Matrix_Printer", "Dot-Matrix Printer", dot_matrix_printer, (0, 0, .108), (.88, -2.6, 1.32), .54),
        ("Analog_Pedestal_Copier", "Analog Pedestal Copier", analog_pedestal_copier, (0, 0, .55), (1.8, -3.6, 1.5), 1.48),
        ("Compact_Inkjet_Printer", "Compact Inkjet Printer", compact_inkjet, (0, 0, .102), (1.15, -2.5, 1.48), .51),
        ("Side_Sorter_Copier", "Side-Sorter Copier", side_sorter_copier, (0, 0, .61), (1.76, -3.5, 1.6), 1.60),
        ("Boxy_Office_Laser", "Boxy Office Laser", boxy_office_laser, (0, 0, .145), (1.1, -2.65, 1.9), .57),
        ("Digital_Multifunction_Tower", "Digital Multifunction Tower", digital_multifunction_tower,
         (0, 0, .61), (1.71, -3.5, 1.6), 1.48),
        ("Desktop_All_In_One", "Desktop All-in-One", desktop_all_in_one, (0, 0, .085), (1.08, -2.6, 1.64), .52),
        ("Department_Copier_With_Finisher", "Department Copier with Finisher", department_copier_with_finisher,
         (.30, 0, .62), (1.4, -3.9, 1.75), 1.86),
        ("Ink_Tank_Printer", "Ink-Tank Printer", ink_tank_printer,
         (0, 0, .082), (1.03, -2.8, 1.42), .54),
        ("Compact_Walk_Up_Copier", "Compact Walk-Up Copier", compact_walk_up_copier,
         (.025, 0, .55), (1.42, -3.6, 1.58), 1.42),
        ("Low_Profile_Office_Printer", "Low-Profile Office Printer", low_profile_office_printer,
         (0, 0, .047), (.94, -2.8, 1.46), .53),
    )
    with TemporaryDirectory(prefix="siee-printing-") as directory:
        drafts.EXPORTS = Path(directory)
        for filename, title, model, center, view, width in models:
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
            scene.render.filepath = str(PACKAGE / "Icons" / (filename + ".png"))
            bpy.ops.render.render(write_still=True, scene=scene.name)
            scene.render.filepath = "//../Furniture/Enterprise Edition Office/Icons/" + filename + ".png"

    bpy.context.window.scene = bpy.data.scenes["Low-Profile Office Printer"]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Office Printing Drafts.blend"))


if __name__ == "__main__":
    build()
