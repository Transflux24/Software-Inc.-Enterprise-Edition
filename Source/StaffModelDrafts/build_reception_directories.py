"""Build the two wall directory styles and their picker icons with Blender 4.2."""

from math import cos, pi, sin
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_station_clutter import PACKAGES, SOURCE, box, drafts, export_prop


def panel(group, name, front, front_y, back_y, material, back=None):
    back = front if back is None else back
    count = len(front)
    vertices = [(x, front_y, z) for x, z in front] + [(x, back_y, z) for x, z in back]
    faces = [tuple(range(count)), tuple(reversed(range(count, 2 * count)))]
    for i in range(count):
        next_i = (i + 1) % count
        faces.append((next_i, i, i + count, next_i + count))
    drafts.mesh_object(group, name, vertices, faces, material)


def rounded_outline(half_width, half_height, radius):
    return [
        (x + radius * cos(angle), z + radius * sin(angle))
        for x, z, start in (
            (half_width - radius, half_height - radius, 0),
            (-half_width + radius, half_height - radius, pi / 2),
            (-half_width + radius, -half_height + radius, pi),
            (half_width - radius, -half_height + radius, 3 * pi / 2),
        )
        for angle in (start, start + pi / 8, start + pi / 4, start + 3 * pi / 8, start + pi / 2)
    ]


def arrow(group, x, z, depth, material):
    outline = ((-.041, -.010), (.002, -.010), (.002, -.029), (.039, 0),
               (.002, .029), (.002, .010), (-.041, .010))
    panel(group, "Raised directional arrow", [(x + dx, z + dz) for dx, dz in outline],
          depth, depth + .003, material)


def listing_marks(group, x, z, depth, material):
    # Use a few legible blocks of invented lettering for the listings.
    for offset, width in ((0, .041), (.051, .020), (.081, .063), (.154, .032), (.196, .047)):
        box(group, "Listing glyph block", (x + offset + width / 2, depth, z),
            (width, .002, .012), material, .001)


def walnut_letterboard(group):
    panel(group, "Rounded walnut frame", rounded_outline(.453, .232, .052), -.116, -.078, "Body")
    panel(group, "Brass inset surround", rounded_outline(.412, .193, .027), -.123, -.115, "Trim")
    panel(group, "Charcoal letterboard", rounded_outline(.398, .180, .020), -.127, -.122, "Black")
    for z in (-.145, -.082, -.019, .044, .107, .149):
        box(group, "Letterboard groove", (0, -.128, z), (.748, .003, .005), "Glass")
    box(group, "Brass directory heading", (-.224, -.133, .127), (.237, .007, .029), "Trim", .003)
    listing_marks(group, -.338, .127, -.138, "Black")
    for index, z in enumerate((.054, -.015, -.084)):
        box(group, "Ivory listing strip", (-.076, -.134, z), (.537, .009, .044), "Paper", .004)
        box(group, "Floor marker", (-.311, -.140, z), (.022 + index * .006, .004, .019), "Black", .002)
        listing_marks(group, -.246, z, -.140, "Black")
    arrow(group, .286, -.015, -.145, "Trim")


def folded_directory_panel(group):
    front = ((-.407, -.192), (.343, -.192), (.431, -.118), (.431, .173),
             (.388, .223), (-.355, .223), (-.431, .147), (-.431, -.155))
    back = ((-.429, -.232), (.351, -.232), (.453, -.135), (.453, .181),
            (.409, .232), (-.392, .232), (-.453, .156), (-.453, -.175))
    panel(group, "Folded white shell", front, -.117, -.078, "Body", back)
    fascia = ((-.378, -.158), (.327, -.158), (.392, -.107), (.392, .145),
              (.364, .177), (-.336, .177), (-.395, .119), (-.395, -.130))
    panel(group, "Inset slate fascia", fascia, -.120, -.116, "Trim")
    box(group, "White directory heading", (-.193, -.123, .119), (.299, .005, .030), "Paper", .002)
    listing_marks(group, -.328, .119, -.127, "Black")
    for z in (.045, -.028, -.101):
        box(group, "Recessed listing channel", (-.059, -.123, z), (.577, .005, .053), "Black", .004)
        box(group, "Slate listing insert", (-.064, -.126, z), (.554, .004, .038), "Trim", .003)
        box(group, "Floor marker", (-.306, -.129, z), (.017, .003, .021), "Paper", .002)
        listing_marks(group, -.246, z, -.129, "Paper")
    marker = ((.249, -.105), (.367, -.070), (.367, .083), (.249, .083))
    panel(group, "Blue-gray wayfinding badge", marker, -.136, -.119, "Ink")
    arrow(group, .307, -.007, -.141, "Paper")


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    styles = (
        ("Walnut Letterboard", walnut_letterboard, "765039", "A5926B"),
        ("Folded Directory Panel", folded_directory_panel, "E8E6DB", "4E5B68"),
    )
    with TemporaryDirectory(prefix="siee-reception-directories-") as scratch:
        drafts.EXPORTS = Path(scratch)
        for title, model, frame, trim in styles:
            _, vertices = export_prop(PACKAGES["Staff"], title, model, frame, trim, 1.13,
                                      (.46, -2.7, .65), (0, -.105, 0), bottom_height=-.232)
            assert all(abs(x) <= .455 and abs(y) <= .235 and .076 <= z <= .147
                       for x, y, z in vertices), title
    bpy.context.window.scene = bpy.data.scenes[styles[0][0]]
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Reception Directory Drafts.blend"))


if __name__ == "__main__":
    build()
