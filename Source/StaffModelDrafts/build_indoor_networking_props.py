"""Build the indoor networking props and their icons with Blender 4.2."""

from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_station_clutter import PACKAGES, SOURCE, box, drafts, export_prop, tube


def beige_wired_router(group):
    for x in (-.108, .108):
        for y in (-.051, .049):
            box(group, "Raised rubber foot", (x, y, .018), (.028, .029, .036), "Black", .006)
    box(group, "Lower case seam", (0, -.003, .042), (.278, .150, .015), "Trim", .005)
    drafts.loft(group, "Low beige router housing", [
        drafts.ring(.284, -.079, .073, .009, .046),
        drafts.ring(.284, -.079, .073, .009, .085),
        drafts.ring(.263, -.069, .067, .011, .099),
    ], "Body")

    box(group, "Recessed front status strip", (0, -.080, .066), (.242, .006, .031), "Trim", .003)
    for i in range(7):
        x = -.100 + i * .032
        box(group, "Fixed green status light", (x, -.084, .066), (.013, .004, .009),
            "Green" if i in (0, 1, 3, 4, 6) else "Glass", .001)
        box(group, "Port legend mark", (x, -.084, .056), (.008, .003, .003), "Paper", .001)
    for x in (-.131, .131):
        for y in (-.044, -.026, -.008, .010, .028, .046):
            box(group, "Ribbed case vent", (x, y, .089), (.016, .007, .010), "Trim", .002)
    box(group, "Inset top label", (-.058, .012, .100), (.063, .028, .003), "Paper", .002)
    box(group, "Top label stripe", (-.060, .013, .102), (.047, .009, .002), "Ink", .001)

    box(group, "Recessed rear port plate", (0, .073, .065), (.246, .008, .033), "Trim", .003)
    for x in (-.089, -.052, -.015, .022, .059, .096):
        box(group, "Recessed network port", (x, .078, .065), (.024, .005, .017), "Black", .001)
    for x, points, material in (
        (-.089, [(-.089, .085, .067), (-.094, .103, .062), (-.108, .110, .046),
                 (-.133, .107, .022), (-.152, .106, .010)], "Ink"),
        (.022, [(.022, .085, .067), (.028, .101, .054), (.049, .109, .032),
                (.072, .115, .013), (.101, .115, .009)], "Black"),
    ):
        box(group, "Rear cable boot", (x, .085, .067), (.019, .022, .017), material, .002)
        tube(group, "Short rear network cable", points, .005, material, 2)


def dual_antenna_wireless_router(group):
    for x in (-.106, .106):
        for y in (-.055, .049):
            box(group, "Molded rubber foot", (x, y, .018), (.027, .028, .036), "Black", .005)
    drafts.loft(group, "Low charcoal router wedge", [
        drafts.ring(.278, -.082, .072, .024, .034),
        drafts.ring(.286, -.082, .077, .025, .046),
        drafts.ring(.279, -.066, .077, .025, .071),
        drafts.ring(.251, -.057, .068, .021, .084),
    ], "Body")
    box(group, "Recess for front status strip", (0, -.079, .049), (.172, .011, .021), "Black", .004)
    box(group, "Single blue status strip", (0, -.085, .050), (.131, .004, .007), "Trim", .002)
    for x in (-.082, .082):
        for y in (-.024, -.006, .012, .030):
            box(group, "Top vent slit", (x, y, .085), (.041, .005, .003), "Black", .001)

    box(group, "Rear port recess", (0, .074, .058), (.181, .010, .024), "Black", .003)
    for x in (-.065, -.034, -.003, .028, .059):
        box(group, "Metal rear port surround", (x, .080, .058), (.022, .005, .014), "Steel", .002)
        box(group, "Rear port opening", (x, .083, .058), (.015, .003, .008), "Black", .001)
    for side in (-1, 1):
        x = side * .099
        box(group, "Rounded antenna hinge", (x, .066, .079), (.035, .031, .031), "Black", .008)
        tube(group, "Splayed antenna", [(x, .067, .086), (side * .109, .074, .111),
             (side * .129, .087, .191), (side * .149, .103, .272)], .010, "Body", 2)
        tube(group, "Antenna tip", [(side * .146, .101, .259), (side * .150, .104, .276)], .010, "Black", 2)


def desktop_modem_bank(group):
    for x in (-.128, .128):
        for y in (-.058, .054):
            box(group, "Cradle rubber foot", (x, y, .018), (.032, .031, .036), "Black", .006)
    box(group, "Shallow metal cradle floor", (0, 0, .049), (.320, .170, .028), "Trim", .006)
    for x in (-.150, .150):
        box(group, "Stack cradle side", (x, .001, .131), (.025, .163, .172), "Trim", .004)
        box(group, "Top cradle lip", (x, .001, .218), (.036, .172, .015), "Trim", .003)
    for level in range(3):
        center = .088 + .055 * level
        box(group, "Putty modem housing", (0, -.010, center), (.274, .149, .049), "Body", .006)
        box(group, "Modem front status panel", (-.015, -.085, center -.001), (.221, .007, .027), "Black", .003)
        for i in range(5):
            x = -.091 + .034 * i
            box(group, "Amber modem indicator", (x, -.089, center + .002), (.014, .004, .010),
                "Amber" if (i + level) % 4 != 3 else "Glass", .001)
        box(group, "Modem row label", (.081, -.088, center), (.029, .005, .010), "Paper", .001)
        for x in (-.085, -.041, .003, .047):
            box(group, "Right-angle rear cable plug", (x, .066, center), (.025, .012, .016), "Black", .002)

    for cable in range(3):
        height = .086 + cable * .055
        x = .040 + cable * .017
        color = "Ink" if cable == 1 else "Black"
        tube(group, "Bundled modem lead", [(x, .072, height), (x + .031, .098, height - .003),
             (.141, .113 + .005 * cable, height - .019), (.168, .118, .092),
             (.174, .109 - cable * .006, .042), (.169, .082 - cable * .006, .012)], .006, color, 2)
    box(group, "Cable bundle tie", (.166, .106, .083), (.022, .030, .012), "Paper", .003)


def wall_mounted_patch_panel(group):
    for x in (-.249, .249):
        box(group, "Wall-mounted steel upright", (x, -.096, 0), (.042, .036, .330), "Body", .004)
        for z in (-.142, .142):
            box(group, "Mounting bolt and washer", (x, -.117, z), (.015, .008, .013), "Steel", .002)
    for z in (-.137, .141):
        box(group, "Wall frame cross rail", (0, -.090, z), (.473, .024, .031), "Body", .004)

    sockets = (-.190, -.114, -.038, .038, .114, .190)
    for z in (-.065, .079):
        box(group, "Patch socket rail", (0, -.114, z), (.469, .048, .071), "Trim", .006)
        box(group, "Light socket legend strip", (0, -.140, z + .023), (.437, .004, .010), "Paper", .001)
        for x in sockets:
            box(group, "Recessed patch socket", (x, -.141, z - .004), (.043, .010, .027), "Black", .002)
            box(group, "Socket keyway", (x, -.147, z - .012), (.018, .004, .007), "Glass", .001)
            box(group, "Pair indicator mark", (x, -.143, z + .023), (.018, .003, .005), "Ink", .001)

    for high, low, bow, material in (
        (-.190, -.114, -.190, "Ink"), (-.038, .038, -.211, "Amber"), (.114, .190, -.181, "Paper"),
    ):
        box(group, "Upper patch plug", (high, -.153, .075), (.029, .027, .020), material, .003)
        box(group, "Lower patch plug", (low, -.153, -.069), (.029, .027, .020), material, .003)
        tube(group, "Patch cord loop", [(high, -.163, .075), (high, bow, .054),
             ((high + low) / 2, bow - .004, -.007), (low, bow, -.051), (low, -.163, -.069)],
             .007, material, 2)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    with TemporaryDirectory(prefix="siee-indoor-networking-") as scratch:
        drafts.EXPORTS = Path(scratch)
        _, router = export_prop(PACKAGES["Staff"], "Beige Wired Router", beige_wired_router,
                                "D8CEB6", "39535A", .415, (.51, -2.90, 1.58), (0, .010, .046))
        assert all(-.160 <= x <= .160 and 0 <= y <= .116 and -.125 <= z <= .088 for x, y, z in router)
        _, wireless = export_prop(PACKAGES["Staff"], "Dual-Antenna Wireless Router", dual_antenna_wireless_router,
                                  "42494D", "6AA5D1", .440, (.44, -2.85, 1.21), (0, .012, .133))
        assert all(abs(x) <= .160 and 0 <= y <= .286 and -.125 <= z <= .088 for x, y, z in wireless)
        _, modems = export_prop(PACKAGES["Staff"], "Desktop Modem Bank", desktop_modem_bank,
                                "C5BB9F", "606D73", .455, (.71, -2.85, 1.39), (0, .010, .103))
        assert all(abs(x) <= .184 and 0 <= y <= .237 and -.132 <= z <= .095 for x, y, z in modems)
        _, panel = export_prop(PACKAGES["Staff"], "Wall-Mounted Patch Panel", wall_mounted_patch_panel,
                               "81898B", "424C51", .66, (.63, -2.90, 1.00), (0, -.145, 0), bottom_height=-.165)
        assert all(abs(x) <= .273 and abs(y) <= .168 and .076 <= z <= .227 for x, y, z in panel)
    bpy.context.window.scene = bpy.data.scenes["Beige Wired Router"]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Indoor Networking Props Drafts.blend"))


if __name__ == "__main__":
    build()
