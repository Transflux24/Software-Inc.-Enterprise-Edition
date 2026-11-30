"""Build the service-room props and their picker icons with Blender 4.2."""

from math import pi
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_station_clutter import PACKAGES, SOURCE, box, disc, drafts, export_prop, tube


CART_BOUNDS = (.410, 1.22, .220)
RACK_BOUNDS = (.415, 1.45, .203)


def tubular_mop_cart(group):
    for x in (-.301, .301):
        for y in (-.161, .161):
            disc(group, "Rubber caster", (x, y, .042), .042, .035, "Black", angle=pi / 2, sides=20)
            disc(group, "Steel caster hub", (x, y - .020, .042), .018, .009,
                 "Steel", angle=pi / 2, sides=16)
            box(group, "Caster fork", (x, y, .089), (.042, .048, .049), "Trim", .005)
    for y in (-.159, .159):
        tube(group, "Low cart side frame", [(-.316, y, .102), (-.279, y, .128),
             (.273, y, .128), (.315, y, .106)], .018, "Trim", 1)
    for x in (-.284, .276):
        tube(group, "Chassis crossbar", [(x, -.158, .116), (x, .158, .116)], .015, "Trim", 1)
    tube(group, "Loop push handle", [(-.290, -.153, .125), (-.326, -.153, .647),
         (-.345, -.123, .709), (-.345, .123, .709), (-.326, .153, .647),
         (-.290, .153, .125)], .017, "Trim", 2)
    tube(group, "Black push grip", [(-.346, -.091, .710), (-.346, .091, .710)], .022, "Black", 1)

    bucket_rings = [drafts.ring(width, front, back, corner, height) for width, front, back, corner, height in (
        (.456, -.120, .120, .033, .135), (.546, -.148, .148, .039, .414),
        (.566, -.157, .157, .039, .435), (.507, -.126, .126, .032, .435),
        (.414, -.096, .096, .026, .159),
    )]
    drafts.loft(group, "Open blue mop bucket", bucket_rings, "Body")
    box(group, "Wringer housing", (.128, -.007, .434), (.246, .260, .143), "Body", .013)
    box(group, "Wringer opening", (.128, -.007, .510), (.196, .201, .012), "Glass", .010)
    for y in (-.085, -.045, -.005, .035, .075):
        box(group, "Wringer press rib", (.128, y, .518), (.174, .016, .018), "Trim", .003)
    for x in (.052, .102, .152, .202):
        box(group, "Wringer front slot", (x, -.139, .460), (.016, .004, .044), "Glass", .002)
    tube(group, "Wringer lever", [(.218, -.099, .473), (.249, -.106, .589),
         (.209, -.107, .688), (.145, -.107, .706)], .012, "Trim", 2)
    tube(group, "Wringer lever grip", [(.205, -.106, .694), (.133, -.107, .707)], .018, "Black", 1)

    tube(group, "Upright mop shaft", [(.273, .151, .199), (.300, .159, 1.168)], .014, "Amber", 1)
    tube(group, "Mop end grip", [(.298, .157, 1.059), (.301, .159, 1.182)], .017, "Black", 1)
    tube(group, "Frame-mounted mop clip", [(.238, .119, .418), (.266, .159, .427),
         (.303, .162, .427), (.315, .136, .427)], .009, "Trim", 1)
    box(group, "Mop ferrule", (.273, .150, .223), (.052, .045, .067), "Steel", .008)
    for i in range(5):
        x = .234 + .017 * i
        tube(group, "Cotton mop yarn bundle", [(.273, .151, .211), (x, .151, .176),
             (x - .008, .167, .138 + .007 * (i % 2))], .010, "Paper", 1)

    box(group, "Folded rag over the push handle", (-.345, -.047, .727), (.092, .121, .019), "Paper", .006)
    box(group, "Hanging rag edge", (-.386, -.047, .681), (.018, .116, .091), "Paper", .005, (0, -.18, 0))
    box(group, "Rag hem", (-.390, -.047, .644), (.015, .110, .009), "Ink", .002)


def gallon_jug(group, x, y, floor, material, cap):
    rings = [[(px + x, py + y, z) for px, py, z in drafts.ring(width, -depth, depth, bevel, floor + height)]
             for width, depth, bevel, height in (
                 (.135, .052, .012, 0), (.146, .057, .013, .022),
                 (.146, .056, .013, .142), (.092, .042, .013, .182),
             )]
    drafts.loft(group, "Molded gallon jug", rings, material)
    disc(group, "Gallon jug screw cap", (x - .017, y, floor + .191), .023, .019, cap, sides=16)
    tube(group, "Molded gallon jug handle", [(x + .023, y, floor + .180),
         (x + .058, y, floor + .183), (x + .073, y, floor + .152),
         (x + .063, y, floor + .124)], .011, material, 1)
    box(group, "Gallon jug label", (x, y - .057, floor + .095), (.096, .005, .055), "Paper", .004)
    box(group, "Gallon jug label stripe", (x, y - .060, floor + .103), (.068, .004, .013), cap, .002)


def slotted_steel_stock_rack(group):
    for x in (-.383, .383):
        for y in (-.163, .163):
            box(group, "Slotted steel upright", (x, y, .720), (.042, .042, 1.408), "Body", .003)
            box(group, "Rack foot", (x, y, .012), (.051, .050, .024), "Black", .004)
            if y < 0:
                for z in (.347, .462, .577, .867, .982, 1.097, 1.355):
                    box(group, "Upright slot", (x, -.185, z), (.013, .004, .033), "Glass", .002)
    for z in (.217, .714, 1.160):
        box(group, "Pressed steel shelf", (0, 0, z), (.771, .324, .040), "Trim", .005)
        box(group, "Folded front shelf lip", (0, -.161, z - .018), (.771, .022, .054), "Body", .003)
        box(group, "Shelf rear upstand", (0, .150, z + .035), (.756, .023, .072), "Trim", .003)
    for z in (.370, .980):
        tube(group, "Diagonal rear brace", [(-.366, .161, z), (.366, .161, z + .249)], .008, "Trim", 1)

    for x, width, height, label in ((-.190, .286, .217, "Ink"), (.135, .269, .183, "Amber")):
        box(group, "Paper towel carton", (x, .012, 1.180 + height / 2), (width, .254, height), "Paper", .009)
        box(group, "Carton packing tape", (x, .012, 1.182 + height), (.038, .224, .006), "Amber", .001)
        box(group, "Carton stenciled label", (x, -.117, 1.251), (.151, .006, .061), label, .003)
        box(group, "Carton label wordmark", (x, -.121, 1.254), (.105, .004, .011), "Paper", .001)
    for x, layers, tone in ((-.197, 4, "Paper"), (.089, 3, "Board")):
        for i in range(layers):
            box(group, "Folded cleaning cloth", (x + .007 * (i % 2), .016, .748 + .033 * i),
                (.212, .183, .035), tone, .009, (0, 0, .055 * (i % 2)))
            box(group, "Visible cloth fold", (x, -.076, .746 + .033 * i),
                (.165, .006, .009), "Steel" if tone == "Paper" else "Glass", .002)
    gallon_jug(group, -.234, -.012, .237, "Paper", "Ink")
    gallon_jug(group, -.022, .033, .237, "Steel", "Glass")
    gallon_jug(group, .202, -.012, .237, "Paper", "Amber")


def spray_bottle(group, x, y, floor, body, trigger):
    profile = ((.072, .037, 0), (.088, .044, .024), (.079, .038, .103), (.042, .029, .145))
    rings = [[(x + px, y + py, z) for px, py, z in
              drafts.ring(width, -depth, depth, .012, floor + height)]
             for width, depth, height in profile]
    drafts.loft(group, "Molded spray bottle", rings, body)
    disc(group, "Spray bottle neck", (x, y, floor + .151), .023, .023, "Steel", sides=12)
    box(group, "Trigger housing and nozzle", (x, y - .017, floor + .178),
        (.053, .080, .031), trigger, .005)
    box(group, "Angled sprayer trigger", (x, y - .036, floor + .153),
        (.023, .015, .030), trigger, .003, (-.35, 0, 0))
    box(group, "Spray bottle label", (x, y - .043, floor + .072), (.050, .005, .047), "Paper", .003)


def molded_housekeeping_cart(group):
    for x in (-.301, .301):
        for y in (-.155, .155):
            disc(group, "Quiet rubber caster", (x, y, .049), .049, .038, "Black", angle=pi / 2, sides=20)
            disc(group, "Recessed caster hub", (x, y - .021, .049), .024, .009,
                 "Trim", angle=pi / 2, sides=16)
            box(group, "Molded caster skirt", (x, y, .093), (.104, .064, .039), "Body", .010)
    box(group, "Rounded polymer chassis", (0, 0, .128), (.734, .373, .081), "Body", .024)
    box(group, "Low chassis bumper", (0, 0, .102), (.761, .393, .029), "Trim", .014)
    for x in (-.079, .292):
        for y in (-.151, .151):
            box(group, "Molded support column", (x, y, .453), (.053, .052, .624), "Body", .010)
    box(group, "Mid-level utility tray", (.105, 0, .369), (.414, .348, .051), "Body", .013)
    box(group, "Raised mid-tray lip", (.105, -.166, .399), (.405, .024, .050), "Trim", .007)
    for i in range(3):
        box(group, "Stacked cleaning pad", (.158, .034, .413 + .027 * i),
            (.188, .173, .028), "Paper", .006)
    box(group, "Deep molded caddy", (.109, 0, .753), (.455, .363, .069), "Body", .018)
    for y in (-.169, .169):
        box(group, "Raised caddy edge", (.109, y, .795), (.452, .030, .079), "Trim", .008)
    for x in (-.107, .326):
        box(group, "Caddy end lip", (x, 0, .790), (.029, .326, .067), "Trim", .008)
    tube(group, "Raised push handle", [(.315, -.151, .792), (.353, -.133, .900),
         (.367, -.102, .935), (.367, .102, .935), (.353, .133, .900), (.315, .151, .792)],
         .019, "Body", 2)
    tube(group, "Rubber handle grip", [(.368, -.076, .936), (.368, .076, .936)], .022, "Black", 1)
    spray_bottle(group, .017, -.038, .788, "Ink", "Black")
    spray_bottle(group, .170, .025, .788, "Paper", "Amber")

    bag_shape = ((.186, .112, .212), (.233, .133, .248), (.251, .154, .519),
                 (.255, .151, .671), (.274, .163, .698), (.231, .133, .698), (.216, .122, .250))
    bag_rings = [[(x - .229, y, z) for x, y, z in drafts.ring(width, -depth, depth, .030, height)]
                 for width, depth, height in bag_shape]
    drafts.loft(group, "Hanging ochre housekeeping bag", bag_rings, "Amber")
    box(group, "Dark bag lining", (-.229, 0, .253), (.193, .205, .014), "Black", .005)
    for x in (-.347, -.108):
        box(group, "Bag support bracket", (x, 0, .701), (.025, .339, .029), "Body", .007)
    for y in (-.155, .155):
        box(group, "Bag support side rail", (-.224, y, .704), (.263, .023, .031), "Body", .005)
        box(group, "Caddy attachment for bag frame", (-.099, y, .727), (.060, .033, .064), "Body", .008)
    for x in (-.306, -.178):
        tube(group, "Bag seam", [(x, -.156, .674), (x + .007, -.157, .502),
             (x + .015, -.132, .263)], .004, "Paper", 1)


def supply_bin(group, x, y, base, width, height, material, handle):
    profile = ((width - .034, .094, base), (width, .120, base + height),
               (width - .025, .103, base + height), (width - .061, .082, base + .016))
    rings = [[(x + px, y + py, z) for px, py, z in drafts.ring(w, -depth, depth, .019, h)]
             for w, depth, h in profile]
    drafts.loft(group, "Open removable supply bin", rings, material)
    box(group, "Molded bin pull", (x, y - .124, base + height - .025),
        (width * .48, .019, .031), handle, .005)
    box(group, "Recess under bin pull", (x, y - .134, base + height - .026),
        (width * .32, .004, .011), "Black", .001)


def molded_utility_rack(group):
    for x in (-.365, .365):
        for y in (-.157, .157):
            box(group, "Thick molded corner post", (x, y, .699), (.073, .072, 1.376), "Body", .010)
            box(group, "Rubber foot sleeve", (x, y, .018), (.086, .080, .036), "Black", .008)
            box(group, "Corner post cap", (x, y, 1.396), (.074, .073, .037), "Trim", .009)
    for height in (.192, .645, 1.090):
        box(group, "Molded utility shelf", (0, 0, height), (.742, .349, .064), "Trim", .012)
        box(group, "Ribbed front apron", (0, -.163, height - .012), (.746, .042, .078), "Body", .007)
        for x in (-.282, -.211, -.141, -.071, 0, .071, .141, .211, .282):
            box(group, "Shelf apron strengthening rib", (x, -.186, height - .012),
                (.023, .013, .048), "Trim", .003)
        for y in (-.117, -.057, .003, .063, .123):
            box(group, "Raised shelf deck rib", (0, y, height + .036), (.673, .016, .009), "Trim", .003)
        box(group, "Rear shelf stop", (0, .150, height + .060), (.714, .026, .048), "Body", .004)

    supply_bin(group, -.192, .004, 1.130, .270, .167, "Paper", "Amber")
    supply_bin(group, .136, .006, 1.130, .284, .139, "Ink", "Green")
    supply_bin(group, -.178, .002, .685, .259, .130, "Paper", "Green")
    for height in (.707, .738):
        box(group, "Folded replacement mop pad", (-.177, .017, height), (.181, .119, .033), "Paper", .007)
    supply_bin(group, -.134, .012, .232, .365, .208, "Ink", "Amber")
    gallon_jug(group, .208, .007, .232, "Paper", "Glass")


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    props = (
        ("Tubular Mop Cart", tubular_mop_cart, "3B708D", "819293", 1.39, (0, 0, .57), CART_BOUNDS),
        ("Slotted Steel Stock Rack", slotted_steel_stock_rack, "B6AE9A", "788589", 1.65, (0, 0, .70), RACK_BOUNDS),
        ("Molded Housekeeping Cart", molded_housekeeping_cart, "424B50", "81939B", 1.29, (0, 0, .48), CART_BOUNDS),
        ("Molded Utility Rack", molded_utility_rack, "4E5C65", "7E8D92", 1.65, (0, 0, .70), RACK_BOUNDS),
    )
    with TemporaryDirectory(prefix="siee-service-room-props-") as scratch:
        drafts.EXPORTS = Path(scratch)
        for title, model, body, trim, width, target, bounds in props:
            _, vertices = export_prop(PACKAGES["Staff"], title, model, body, trim, width,
                                      (.78, -2.80, 1.52), target)
            half_width, height, half_depth = bounds
            assert all(abs(x) <= half_width and 0 <= y <= height and abs(z) <= half_depth
                       for x, y, z in vertices), title
    bpy.context.window.scene = bpy.data.scenes[props[0][0]]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Service Room Props Drafts.blend"))


if __name__ == "__main__":
    build()
