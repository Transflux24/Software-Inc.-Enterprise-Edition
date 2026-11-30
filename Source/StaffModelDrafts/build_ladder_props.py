"""Build the exterior and leaning ladder styles with Blender 4.2."""

from math import atan2, cos, hypot, pi, sin
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_station_clutter import PACKAGES, SOURCE, box, disc, drafts, export_prop, tube


SECTION_BOTTOM = .153
SECTION_TOP = 2.152


def galvanized_service_ladder(group, section=False):
    for x in (-.221, .221):
        if section:
            tube(group, "Straight galvanized rail",
                 [(x, -.239, SECTION_BOTTOM), (x, -.239, SECTION_TOP)], .023, "Body", 2)
        else:
            tube(group, "Continuous galvanized rail and roof grab handle", [
                (x, -.239, .153), (x, -.239, 1.885), (x, -.239, 2.312),
                (x, -.223, 2.409), (x, -.184, 2.462), (x, -.112, 2.480), (x, -.036, 2.480),
            ], .023, "Body", 2)
            tube(group, "Grab handle end cap", [(x, -.057, 2.480), (x, -.029, 2.480)], .023, "Trim", 2)
        for z in (.337, 1.054, 1.766):
            box(group, "Galvanized wall plate", (x, -.090, z), (.099, .028, .120), "Trim", .004)
            for dz in (-.038, .038):
                disc(group, "Wall plate anchor", (x, -.108, z + dz), .014, .012,
                     "Steel", angle=pi / 2, sides=8)
            tube(group, "Cantilever wall standoff", [(x, -.101, z), (x, -.239, z)], .022, "Body", 1)
            tube(group, "Diagonal bracket gusset", [(x, -.101, z - .038), (x, -.216, z - .008)], .012, "Trim", 1)

    spacing = .25 if section else .24
    for z in (.244 + index * spacing for index in range(8)):
        tube(group, "Round galvanized rung", [(-.224, -.239, z), (.224, -.239, z)], .016, "Body", 2)
        for x in (-.143, -.095, -.047, 0, .047, .095, .143):
            box(group, "Pressed rung tread", (x, -.241, z + .014), (.016, .022, .006), "Trim", .002)


def caged_maintenance_ladder(group, cage_start=None):
    section = cage_start is not None
    for x in (-.218, .218):
        if section:
            box(group, "Painted steel upright", (x, -.246, (SECTION_BOTTOM + SECTION_TOP) / 2),
                (.049, .052, SECTION_TOP - SECTION_BOTTOM), "Body", .006)
        else:
            box(group, "Painted steel upright", (x, -.246, 1.1165), (.049, .052, 1.927), "Body", .006)
            tube(group, "Rounded roof grab rail", [
                (x, -.246, 1.98), (x, -.246, 2.302), (x, -.231, 2.403),
                (x, -.182, 2.465), (x, -.111, 2.484), (x, -.032, 2.484),
            ], .024, "Body", 2)
        for z in (.337, 1.020, 1.713):
            box(group, "Bolted mount plate", (x, -.090, z), (.106, .028, .124), "Trim", .005)
            box(group, "Square standoff", (x, -.170, z), (.051, .151, .043), "Body", .004)
            for dz in (-.041, .041):
                disc(group, "Wall plate bolt", (x, -.108, z + dz), .013, .009,
                     "Steel", angle=pi / 2, sides=6)

    spacing = .25 if section else .24
    for z in (.241 + index * spacing for index in range(8)):
        box(group, "Serrated steel rung", (0, -.246, z), (.428, .056, .026), "Steel", .005)
        for x in (-.158, -.105, -.052, 0, .052, .105, .158):
            box(group, "Raised rung grip", (x, -.250, z + .015), (.017, .026, .007), "Trim", .002)

    if not section:
        ladder_cage(group, (.938, 1.330, 1.722), .928, 1.732)
    else:
        # Keep the hoop pitch consistent when one section meets the next.
        hoops = (.350, .750, 1.150, 1.550, 1.950)
        ladder_cage(group, tuple(z for z in hoops if z >= cage_start), cage_start, SECTION_TOP)


def ladder_cage(group, hoops, bottom, top):
    def cage_point(angle, height):
        return (.329 * cos(angle), -.244 - .330 * sin(angle), height)

    for z in hoops:
        arch = [cage_point(index * pi / 16, z) for index in range(17)]
        tube(group, "Rolled cage hoop", [(.216, -.244, z), *arch, (-.216, -.244, z)], .016, "Trim", 2)
        for x in (-.264, .264):
            box(group, "Cage mount lug", (x, -.244, z), (.119, .048, .063), "Body", .004)

    for angle in (pi / 6, pi / 3, pi / 2, 2 * pi / 3, 5 * pi / 6):
        x, y, z = cage_point(angle, (bottom + top) / 2)
        box(group, "Vertical cage strap", (x, y, z), (.031, .023, top - bottom), "Trim", .004,
            (0, 0, pi / 2 - angle))


def timber_household_ladder(group):
    lower_y, lower_z = -.070, .051
    upper_y, upper_z = .365, 1.749
    slope = -atan2(upper_y - lower_y, upper_z - lower_z)
    rail_length = hypot(upper_y - lower_y, upper_z - lower_z)
    for x in (-.220, .220):
        box(group, "Warm timber side rail", (x, (lower_y + upper_y) / 2, (lower_z + upper_z) / 2),
            (.067, .050, rail_length), "Body", .007, (slope, 0, 0))
        box(group, "Molded rubber floor foot", (x, -.073, .023), (.083, .076, .046), "Black", .006)
        box(group, "Sole tread", (x, -.073, .004), (.079, .072, .008), "Trim", .002)
        box(group, "Padded wall contact", (x, .3622, 1.741), (.081, .065, .063), "Black", .006, (slope, 0, 0))
        box(group, "Rail wear line", (x, .037, .489), (.009, .006, .225), "Trim", .001, (slope, 0, 0))

    for z in (.259, .506, .753, 1.000, 1.247, 1.494):
        y = lower_y + (upper_y - lower_y) * (z - lower_z) / (upper_z - lower_z)
        box(group, "Broad flat wooden rung", (0, y - .007, z), (.430, .079, .043), "Body", .006)
        box(group, "Worn dark front edge", (0, y - .046, z + .003), (.371, .008, .018), "Trim", .002)
        for x in (-.165, .165):
            disc(group, "Recessed rung screw", (x, y - .047, z + .003), .007, .007,
                 "Steel", angle=pi / 2, sides=10)


def aluminum_extension_ladder(group):
    lean = .244
    slope = -atan2(lean, 1)

    # The narrower fly section overlaps the main rails, with both sets of
    # rungs still visible where the sections meet.
    for width, low, high, offset, rungs in (
        (.233, .046, 1.215, 0, (.219, .461, .703, .945, 1.187)),
        (.172, .736, 1.819, .036, (1.035, 1.267, 1.499, 1.731)),
    ):
        middle = (low + high) / 2
        midpoint_y = -.099 + (middle - .044) * lean + offset
        length = hypot(high - low, (high - low) * lean)
        for x in (-width, width):
            box(group, "Extruded aluminum I-rail", (x, midpoint_y, middle), (.026, .060, length), "Body",
                .004, (slope, 0, 0))
            for side in (-1, 1):
                box(group, "Aluminum rail flange", (x, midpoint_y + side * .023, middle), (.052, .014, length),
                    "Body", .003, (slope, 0, 0))
        for z in rungs:
            y = -.099 + (z - .044) * lean + offset
            box(group, "Fluted aluminum rung", (0, y - .009, z), (2 * width, .057, .031), "Body", .005)
            for depth in (-.023, -.009, .005):
                box(group, "Extruded tread ridge", (0, y + depth, z + .016), (2 * width - .044, .005, .005),
                    "Steel", .001)

    for side in (-1, 1):
        x = side * .233
        box(group, "Pivoting rubber shoe", (x, -.102, .025), (.091, .084, .050), "Black", .007)
        box(group, "Safety orange shoe bracket", (x, -.094, .057), (.084, .061, .045), "Trim", .004)
        box(group, "Orange slide guide", (side * .209, .182, 1.168), (.105, .078, .086),
            "Trim", .006, (slope, 0, 0))
        box(group, "Rung lock housing", (side * .204, .113, .941), (.092, .082, .086),
            "Trim", .005, (slope, 0, 0))
        box(group, "Rung lock pawl", (side * .183, .073, .912), (.032, .048, .052),
            "Black", .004, (slope - .28, 0, 0))
        box(group, "Molded wall bumper", (side * .172, .368, 1.803), (.073, .064, .064), "Black", .005)
        box(group, "Bumper color band", (side * .172, .359, 1.776), (.076, .052, .018), "Trim", .003)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    with TemporaryDirectory(prefix="siee-ladders-") as scratch:
        drafts.EXPORTS = Path(scratch)
        _, service = export_prop(PACKAGES["Staff"], "Galvanized Service Ladder", galvanized_service_ladder,
                                 "A9B5BC", "667981", 2.68, (.70, -3.15, 1.03), (0, -.156, 1.275),
                                 bottom_height=.153)
        _, caged = export_prop(PACKAGES["Staff"], "Caged Maintenance Ladder", caged_maintenance_ladder,
                               "899DA7", "536671", 2.68, (1.15, -3.15, 1.03), (0, -.307, 1.275),
                               bottom_height=.153)
        assert all(abs(x) <= .366 and .14 <= y <= 2.52 and .004 <= z <= .608 for x, y, z in service + caged)
        _, timber = export_prop(PACKAGES["Staff"], "Timber Household Ladder", timber_household_ladder,
                                "AB7B4B", "73533D", 1.99, (.95, -2.70, 1.15), (0, .136, .895))
        _, extension = export_prop(PACKAGES["Staff"], "Aluminum Extension Ladder", aluminum_extension_ladder,
                                   "B3C4CE", "B8642C", 1.99, (1.15, -2.70, 1.15), (0, .129, .918))
        assert all(abs(x) <= .290 and 0 <= y <= 1.86 and -.401 <= z <= .152 for x, y, z in timber + extension)
        _, straight = export_prop(PACKAGES["Staff"], "Galvanized Ladder Section",
                                  lambda group: galvanized_service_ladder(group, section=True),
                                  "A9B5BC", "667981", 2.33, (.70, -3.15, .83), (0, -.156, 1.153),
                                  bottom_height=SECTION_BOTTOM)
        _, base = export_prop(PACKAGES["Staff"], "Caged Ladder Base",
                              lambda group: caged_maintenance_ladder(group, cage_start=1.54),
                              "899DA7", "536671", 2.33, (1.15, -3.15, .83), (0, -.270, 1.153),
                              bottom_height=SECTION_BOTTOM)
        _, middle = export_prop(PACKAGES["Staff"], "Caged Ladder Middle",
                                lambda group: caged_maintenance_ladder(group, cage_start=SECTION_BOTTOM),
                                "899DA7", "536671", 2.33, (1.15, -3.15, .83), (0, -.307, 1.153),
                                bottom_height=SECTION_BOTTOM)
        for vertices, half_width, depth in ((straight, .28, .27), (base, .366, .608), (middle, .366, .608)):
            assert all(abs(x) <= half_width and .1529 <= y <= 2.1521 and .004 <= z <= depth
                       for x, y, z in vertices)
            assert abs(max(y for _, y, _ in vertices) - SECTION_TOP) < .0001
    bpy.context.window.scene = bpy.data.scenes["Galvanized Service Ladder"]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Ladder Props Drafts.blend"))


if __name__ == "__main__":
    build()
