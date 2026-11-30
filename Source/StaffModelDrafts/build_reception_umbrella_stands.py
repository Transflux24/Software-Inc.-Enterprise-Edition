"""Build the two umbrella stands and their picker icons with Blender 4.2."""

from math import cos, pi, sin
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_station_clutter import PACKAGES, SOURCE, box, disc, drafts, export_prop, tube


def round_ring(radius, height, sides=28):
    return [(radius * cos(2 * pi * i / sides), radius * sin(2 * pi * i / sides), height)
            for i in range(sides)]


def band(group, name, rings, material):
    drafts.loft(group, name, [*rings, rings[0]], material, cap_start=False, cap_end=False)


def folded_umbrella(group, x, y, height, fabric, handle, curved=False):
    profile = ((.011, .056), (.024, .14), (.034, height - .30),
               (.031, height - .19), (.014, height - .16))
    rings = [[(x + dx, y + dy, z) for dx, dy, z in round_ring(radius, z, sides=8)]
             for radius, z in profile]
    drafts.loft(group, "Folded umbrella canopy", rings, fabric)
    disc(group, "Fastening strap", (x, y, height - .225), .035, .018, "Black", sides=10)
    disc(group, "Exposed umbrella shaft", (x, y, height - .115), .007, .102, "Steel", sides=10)
    if curved:
        tube(group, "Curved umbrella handle", [(x, y, height - .076), (x, y, height - .018),
             (x + .016, y, height), (x + .043, y, height + .003), (x + .061, y, height - .010),
             (x + .062, y, height - .032)], .014, handle, 2)
    else:
        disc(group, "Straight umbrella handle", (x, y, height - .035), .017, .072, handle, sides=12)


def slatted_walnut_umbrella_stand(group):
    disc(group, "Rubber sole", (0, 0, .008), .148, .016, "Black", sides=28)
    disc(group, "Walnut base", (0, 0, .025), .160, .029, "Body", sides=28)
    disc(group, "Recessed dark drip tray", (0, 0, .048), .139, .022, "Black", sides=28)
    band(group, "Drip tray lip", (round_ring(.148, .039), round_ring(.148, .083),
         round_ring(.134, .083), round_ring(.134, .039)), "Black")
    for i in range(14):
        angle = 2 * pi * i / 14
        box(group, "Vertical walnut basket slat", (.145 * cos(angle), .145 * sin(angle), .222),
            (.029, .045, .362), "Body", .004, (0, 0, angle))
    band(group, "Brass collar", (round_ring(.164, .388), round_ring(.164, .420),
         round_ring(.135, .420), round_ring(.135, .388)), "Trim")
    folded_umbrella(group, -.032, -.014, .738, "Glass", "Black", curved=True)


def folded_shell_umbrella_stand(group):
    def opening(width, depth, bevel, height, slope=0):
        return [(x, y, height + slope * x) for x, y, _ in
                drafts.ring(width, -depth / 2, depth / 2, bevel, 0)]

    box(group, "Rubber sole", (0, 0, .008), (.313, .265, .016), "Black", .005)
    box(group, "Recessed slate drip tray", (0, 0, .049), (.285, .236, .026), "Trim", .009)
    for x in (-.078, 0, .078):
        box(group, "Drip tray groove", (x, 0, .063), (.014, .170, .003), "Black", .001)
    band(group, "Folded chalk shell", (
        opening(.309, .263, .023, .015), opening(.346, .292, .025, .405, .35),
        opening(.294, .240, .020, .405, .35), opening(.264, .221, .020, .030),
    ), "Body")
    band(group, "Angled slate rim", (
        opening(.346, .292, .025, .399, .35), opening(.351, .297, .025, .423, .35),
        opening(.291, .235, .020, .423, .35), opening(.291, .235, .020, .399, .35),
    ), "Trim")
    folded_umbrella(group, -.060, -.044, .691, "Ink", "Black")
    folded_umbrella(group, .051, .045, .805, "Glass", "Black")


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    styles = (
        ("Slatted Walnut Umbrella Stand", slatted_walnut_umbrella_stand, "765039", "A5926B"),
        ("Folded-Shell Umbrella Stand", folded_shell_umbrella_stand, "E8E6DB", "4E5B68"),
    )
    with TemporaryDirectory(prefix="siee-reception-umbrella-stands-") as scratch:
        drafts.EXPORTS = Path(scratch)
        for title, model, body, trim in styles:
            _, vertices = export_prop(PACKAGES["Staff"], title, model, body, trim, .93,
                                      (.64, -2.7, 1.44), (0, 0, .40))
            assert all(abs(x) <= .185 and 0 <= y <= .82 and abs(z) <= .185
                       for x, y, z in vertices), title
    bpy.context.window.scene = bpy.data.scenes[styles[0][0]]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Reception Umbrella Stand Drafts.blend"))


if __name__ == "__main__":
    build()
